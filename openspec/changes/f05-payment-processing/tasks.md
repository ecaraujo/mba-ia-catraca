# Tasks

## 1. Gateway and validation

- [x] 1.1 Implement exact card length validation before Ticket creation and redact sensitive input; verify malformed card creates no ticket and leaves no PAN in logs/DB.
- [x] 1.2 Implement deterministic simulated outcomes and default delay ranges; verify each card final and test-profile-only shortened delays.

## 2. Durable asynchronous processing

- [x] 2.1 Add payment attempt/outbox committed with pending ticket and publish only after commit; verify purchase responds before slow gateway.
- [x] 2.2 Add Celery worker and Redis health/readiness; verify approval confirms and refusal declines/releases seat.
- [x] 2.3 Add reconciliation/retry and idempotency; verify broker interruption recovery and duplicate task delivery do not duplicate transitions.
- [x] 2.4 Guard transitions with event/ticket state and shared lock ordering; verify delayed gateway result cannot alter cancelled/refunded state.

## 3. Verification and operations

- [x] 3.1 Add isolated integration tests with real PostgreSQL/Redis and controlled timing; verify all gateway mappings and transitions.
- [x] 3.2 Add default-mode timing checks to final gates and document worker/outbox health; verify standard-mode 2–5s/30–40s and no full PAN in persistence/logs.
