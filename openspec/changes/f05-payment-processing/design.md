# Design

## Context

F04 creates pending tickets and reserves capacity in PostgreSQL before returning. The brief requires default delays up to 40 seconds and cancellation results within 10 seconds.

## Goals / Non-Goals

**Goals:** exact simulated behavior, fast purchase response, durable asynchronous work, idempotence and terminal-state protection.

**Non-Goals:** real PSP, card storage/token vault, email, notifications, or changing the fixed partner API contract.

## Decisions

- Use one payment-attempt record/outbox row committed atomically with the pending ticket. A post-commit publisher forwards opaque attempt ID to Celery/Redis; a periodic reconciler republishes undispatched/expired attempts. `transaction.on_commit` alone is insufficient for durable delivery.
- Worker loads attempt and ticket from PostgreSQL, locks the event then ticket in shared order, verifies `ticket.status == pending` and event state is not cancelled before applying result. Use conditional transitions and unique attempt/idempotency key to make duplicate deliveries harmless.
- Simulated card result and delay are deterministic by last four digits: 0001 approve 2–5 s; 0002 decline 2–5 s; 0003 approve 30–40 s; 0004 decline 30–40 s; all other valid cards decline 2–5 s. Production/default profile uses these ranges; only isolated test profile can shorten waits. Final evaluator gates test real standard timing.
- Persist only the selected simulated result/delay or safe card final/attempt token, not the full PAN. Never include card data in Celery payload or logs. Validate 16 digits before the ticket is created.
- Worker transitions are monotonic and guarded by current status. Late outcomes after F07 cancellation are ignored for ticket state; no state transition to confirmed/declined from cancelled/refunded.
- Use Celery/Redis because delayed tasks and retries are required, but keep PostgreSQL authoritative; periodic reconciliation makes the broker a delivery mechanism, not source of truth.

## Risks / Trade-offs

- [10-second cancel SLA conflicts with 30–40-second tasks] -> cancellation bulk transition is its own short transaction; slow task result later sees terminal ticket and exits.
- [Outbox backlog delays fast-card confirmation] -> health metrics/alerts and evaluator assertions measure required 5/10-second outcomes.
- [Retries can replay gateway side effects] -> fake gateway keyed by attempt ID is idempotent; never call external real gateway.
- [Test speed settings leak to default] -> separate explicit test settings and run final timing gate with standard profile.

## Migration Plan

Add payment attempt/outbox after F04 Ticket contract. Deploy worker and reconciliation before enabling purchase dispatch. No real payment integration or card migration exists.
# Shared integration contracts

Consume `docs/architecture/contracts.md` as the canonical source for F01 ticket/payment states, cents, purchase result, and cancellation terminal-state invariants. Implement gateway and dispatch behavior within those boundaries.
