# Design

## Context

F01 freezes the shared Ticket state, IDs and purchase/payment interfaces. F02 supplies participant identity, F03 supplies event lifecycle and capacity. Both web and partner channels must invoke one purchase use case.

## Goals / Non-Goals

**Goals:** PostgreSQL-backed capacity invariant, consistent ticket creation, snapshot pricing, owner-safe participant list, and exact check-in semantics.

**Non-Goals:** gateway implementation, API HTTP routes, event cancellation orchestration, ticket transfer/refund by participant, or multi-ticket orders.

## Decisions

- Use PostgreSQL as the concurrency authority. In `transaction.atomic`, lock the event row with `SELECT ... FOR UPDATE`, re-read lifecycle/capacity, count pending+confirmed tickets and create one ticket only when capacity remains. All channels call this same use case. Event capacity edits take the same event-row lock.
- Treat pending as occupied immediately. Declined, cancelled and refunded are not occupied; confirmed is occupied even after check-in. Cancellation handler in F07 locks the event and ticket rows in a consistent order.
- Add database constraints/indexes for valid status/currency/cents and unique ticket code; keep domain checks in the service as well as constraints where possible.
- Use `TransactionTestCase`/equivalent with real PostgreSQL, independent connections and concurrent HTTP clients. SQLite, mocks and in-process locks cannot prove R07.
- Generate a non-sequential random ticket code with uniqueness enforced at the database; retry collision safely.
- Keep check-in as a boolean/timestamp independent of ticket status. Resolve ticket code and event membership before applying R10 precedence; mutate only the checked-in field for success.
- Persist `price_cents` on each ticket at purchase creation; reporting later sums confirmed tickets' snapshots.
- Define the purchase contract for F05/F06: request contains event ID, buyer email, optional participant identity and validated card token/number reference; result has ticket ID, code and `pending`; card digits never persist in ticket, broker payload, or logs. F05 owns payment input and gateway dispatch details.

## Risks / Trade-offs

- [Hot event row serializes checkout] -> acceptable correctness-first MVP; keep transaction short and never call gateway while locked.
- [Lock ordering deadlock with cancellation/capacity edits] -> always lock Event before Ticket rows, keep one order in F03/F07 and retry only known deadlocks safely.
- [Test client hides true concurrency] -> use separate DB connections/processes and repeat with new event records.
- [Check-in duplicate requests race] -> perform conditional update/row lock so only the first succeeds.

## Migration Plan

Add Ticket schema and constraints after Event migration. No legacy purchases exist. Deploy service and tests before F05/F06 depend on the purchase interface.
# Shared integration contracts

Consume `docs/architecture/contracts.md` as the canonical source for F01 ticket identifiers and states, monetary units, purchase command/result, and inventory semantics. This feature may implement ticket behavior, but must not redefine those shared values.
