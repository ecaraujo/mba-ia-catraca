# F05 integration and operations contract

F05 extends F04's purchase transaction with a durable `PaymentAttempt` in PostgreSQL. The attempt stores only the ticket relation, an idempotency key, card final four digits, simulated result, due time, dispatch metadata, and terminal processing state. No task arguments contain card data; Celery receives only the opaque attempt ID.

## Purchase handoff

`apps.ticketing.services.create_pending_ticket()` validates the 16-digit card before creating a ticket. In the same outer transaction it creates the pending ticket and payment outbox row. Its on-commit callback sends the ID to `apps.payments.tasks.process_payment_attempt` with an ETA. Broker errors are handled after commit, so the purchase remains successful and the queued outbox row remains eligible for reconciliation.

The default gateway mapping is fixed by the card final: `0001` approves in 2–5 seconds, `0002` declines in 2–5 seconds, `0003` approves in 30–40 seconds, `0004` declines in 30–40 seconds, and all other 16-digit values decline in 2–5 seconds. The selected standard delay is the midpoint of each allowed interval. Only `config.settings.test` enables zero-delay processing.

## Worker state transition

F05 calls F04's `apply_payment_result(ticket_id, approved)` while holding locks in the order Event, Ticket, PaymentAttempt. Only a published event with a pending ticket can transition. Repeated messages return the existing attempt state; a missing, terminal, cancelled, or refunded ticket receives no second transition. Declined tickets release capacity because F04 counts only pending and confirmed tickets.

## Recovery and health

`dispatch_payment_attempt()` publishes only `attempt_id` and records successful publication. A database-backed periodic `reconcile_pending_payments` task republishes undispatched outbox rows and rows whose broker delivery may have expired. Re-publication uses a stable Celery task ID, and the worker transition is idempotent. The worker and beat run as separate Compose services; `scripts/up.sh` waits for healthy PostgreSQL, Redis, web, worker, and beat. `scripts/down.sh` removes those services for the current Compose project.

The broker is transport only. PostgreSQL remains authoritative for both the purchase and its dispatch intent. The integration test uses the real Redis broker, a Celery worker, and PostgreSQL; the standard timing test does not use the shortened test profile.
