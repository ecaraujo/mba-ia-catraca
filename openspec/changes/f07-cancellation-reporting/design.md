# Design

## Context

F03 owns event publication, F04 owns ticket inventory/check-in, F05 owns asynchronous gateway results, and F06 exposes partner tickets. This feature is the integration boundary for R11–R12.

## Goals / Non-Goals

**Goals:** terminal cancellation under 10 seconds, no late state reversal, consistent reporting, channel-neutral accounting.

**Non-Goals:** participant-requested refunds/cancellation, payout processing, new notification channels or real-time dashboards.

## Decisions

- Make cancellation a short database transaction that locks the Event first, marks it cancelled, then updates all pending tickets to cancelled and confirmed tickets to refunded with set-based updates before commit. This gives immediate consistency and stays within 10 seconds for the challenge's small events; do not enqueue the state transition and return before it is applied.
- Enforce the same lock order (Event then Ticket rows) in purchase, capacity edit, payment-result and cancellation flows. Payment result uses a conditional update only while ticket is pending and event not cancelled; cancellation wins if it commits first, and payment result cannot overwrite terminal states.
- Treat cancellation as a one-way state transition; repeat requests are idempotent and never republish/edit. All public queries and partner purchase validation consume the cancelled state from F03/F06.
- Compute dashboard aggregates from authoritative Ticket rows: confirmed count includes checked-in confirmed; pending count is pending; check-ins means status confirmed AND checked-in; availability is capacity minus pending/confirmed (zero when cancelled); revenue is `SUM(price_cents)` where status confirmed; refunded count is status refunded. Partner tickets are naturally included because F06 shares the Ticket table/service.
- Keep aggregates simple SQL/database queries for MVP; no cache or materialized view, avoiding stale metrics.

### Evaluation state reconciliation

- C11 has a pre-verdict phase and a post-commit phase. The independent evaluator audits F01–F06 before issuing the F07 report; the current F07 report/result is excluded from prerequisites to avoid self-reference. F07's own behavior and every other C01–C12 item remain fully in scope.
- After the evaluator report is committed, the integrator updates `docs/project-state.json` to point to that immutable report and its actual result, then runs a read-only reconciliation across F01–F07. Final reconciliation requires latest independent PASS reports, tracked report paths, evaluated commits ancestral to the evaluated `main`, consistent state, and a passing report-immutability gate.
- A failed F07 evaluation remains `in_progress`/FAIL and may be corrected and evaluated again with a new report. `completed` is permitted only after a passing post-commit reconciliation and all other brief integration requirements. Reconciliation is process evidence; it must not edit or replace evaluator reports.

## Risks / Trade-offs

- [Large ticket set could exceed 10-second cancellation] -> use set-based updates, index `(event_id,status)`, measure evaluator scenario and fail cancellation atomically if transition cannot commit; scope is small events.
- [Deadlocks between payment/cancel/purchase] -> consistent Event-first locking and concurrent integration tests.
- [Dashboard formula drift] -> one metrics query and golden fixture covering each ticket state/channel.
- [Refunded checked-in ticket no longer counted as check-in] -> follow R12's definition of confirmed tickets checked in; status transition is separate from `checked_in` flag.

## Migration Plan

Add terminal cancelled event semantics and dashboard queries after F03–F06 contracts are integrated. Existing records are test/seed data only. Validate all changes on the main branch with the full evaluator flow.
# Shared integration contracts

Consume `docs/architecture/contracts.md` as the canonical source for F01 event/ticket status transitions, cents, cancellation invariants, and dashboard definitions. Implement the reporting/cancellation behavior without redefining shared fields or terminal states.
