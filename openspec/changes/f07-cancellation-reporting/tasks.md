# Tasks

## 1. Cancellation transition

- [x] 1.1 Implement owner-authorized published-event cancellation with Event-first transaction and set-based ticket status changes; verify pending→cancelled and confirmed→refunded within 10 seconds.
- [x] 1.2 Reject repeat edit/publish/cancel mutations consistently and remove cancelled events from web/API queries; verify irreversible behavior and zero available seats.
- [x] 1.3 Add concurrent purchase/payment/cancel tests using PostgreSQL and shared lock order; verify no new ticket is accepted after cancellation commits.

## 2. Late payment integration

- [x] 2.1 Guard F05 result handling against terminal ticket/event state; verify slow approval/refusal after cancellation cannot mutate cancelled/refunded tickets.
- [x] 2.2 Verify cancellation route returns only after all ticket states are committed; record elapsed time and assert <=10 seconds.

## 3. Reporting

- [x] 3.1 Implement dashboard aggregate query for exact R12 definitions and cents snapshot revenue; verify fixture for pending/confirmed/checked-in/declined/cancelled/refunded.
- [x] 3.2 Include partner tickets through shared Ticket model and protect dashboard by owner; verify cross-channel totals and foreign organizer denial.
- [x] 3.3 Add end-to-end cancellation and panel tests/docs; verify full Fluxo do avaliador and `scripts/gates.sh` on main.

## 4. Evaluation-state protocol

- [x] 4.1 Specify F07-C11 as a pre-verdict audit of F01–F06 followed by a read-only post-commit reconciliation of F01–F07; preserve all acceptance criteria and historical evaluator reports; validate the OpenSpec change.
