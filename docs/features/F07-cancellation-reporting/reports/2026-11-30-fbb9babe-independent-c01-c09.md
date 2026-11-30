# F07 independent evaluation — C01–C09

- Feature / scope: F07, functional criteria C01 through C09 only.
- Evaluated commit: `fbb9babea5e2b281a638649f5b10daaf25e09641` (`feature/f07-cancellation-reporting`).
- Evaluation time: 2026-11-30 09:55 America/Sao_Paulo (UTC−03:00).
- Evaluator: OpenAI Codex, GPT-6; fresh independent subagent context, not the F07 implementer.
- Host environment: Windows, Docker Desktop Linux context; Docker client 29.2.0, API 1.53; Git available. No application containers or PostgreSQL service were reachable.
- Contract: `docs/features/F07-cancellation-reporting/acceptance-contract.md`, Git blob SHA-1 `1e08570a47ec834a470b5b07a5d53983d9a4606c`.
- Source authority read: `AGENTS.md`, `docs/enunciado.md` (full brief), `docs/PRD.md`, `docs/traceability.md`, `docs/architecture/architecture.md`, and all F07 proposal/design/spec/tasks files.
- Report scope excludes C10–C12 by assignment.

## Environment and execution record

The expected isolated Compose startup was attempted with project `catraca-f07-eval-20261130` and host port 18087:

```text
set WEB_PORT=18087&& docker compose -p catraca-f07-eval-20261130 -f compose.yaml --env-file .env.example up -d --build
```

Actual output:

```text
unable to get image 'redis:8.4.7-alpine': error during connect: Get "http://%2F%2F.%2Fpipe%2FdockerDesktopLinuxEngine/v1.51/images/redis:8.4.7-alpine/json": open //./pipe/dockerDesktopLinuxEngine: Access is denied.
```

`docker version` reported client 29.2.0 / API 1.53 and then `permission denied while trying to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine`. Compose could not reach the engine, so no project containers, volumes, migrations, seed, HTTP routes, or PostgreSQL evidence were produced. Because startup failed before resource creation, no evaluator-owned resources were available to clean up. No source, contract, tasks, or state files were changed. Existing worktree modifications in `docs/project-state.json` and existing reports were preserved.

Inspected the targeted test file `tests/test_cancellation_reporting.py` and implementation files `apps/events/services.py`, `apps/events/views.py`, `apps/reporting/services.py`, `apps/ticketing/services.py`, and `apps/partner_api/views.py`. These are source inspection only; tests were not run and their assertions are not execution evidence. No application behavior below is marked PASS on the basis of source inspection.

## Results by criterion

### F07-C01 — Cancel removes public event and rejects partner purchase

- Expected: owner cancels a published event; event disappears from storefront and partner event list; partner purchase returns HTTP 404 `{"error":"event_not_available"}`.
- Command/action: attempted isolated Compose startup above; no HTTP action could run.
- Actual: **BLOCKED**. No live service or response was available. Static inspection found `cancel_event` in `apps/events/services.py`; `sellable_events()` consumers are used by storefront and partner listing, and `apps/partner_api/views.py` maps `EventNotSellable` to the expected 404 body. `tests/test_cancellation_reporting.py::test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard` contains corresponding assertions, but was not executed.
- Evidence: exact Docker error in Environment and execution record; source locations above.

### F07-C02 — Cancellation is irreversible and foreign owner is denied

- Expected: edit, publish, repeated cancellation, and foreign-owner operation are rejected; event stays cancelled without leaking/altering it.
- Command/action: no authenticated HTTP requests could run because Compose startup was denied.
- Actual: **BLOCKED**. Static inspection shows `cancel_event` requires `PUBLISHED`, `publish_event` requires `DRAFT`, `update_event` rejects `CANCELLED`, and cancellation fetches by both event and owner. The view scopes management mutations with `organizer_owned`. `test_repeat_cancel_publish_edit_and_foreign_owner_are_rejected` provides service-level assertions but was not executed. No runtime HTTP/authorization result established.
- Evidence: `apps/events/services.py`, `apps/events/views.py`, and named test; Docker error above.

### F07-C03 — Pending and confirmed tickets resolve within 10 seconds

- Expected: after cancellation, pending becomes cancelled and confirmed becomes refunded within 10 seconds.
- Command/action: no database-backed scenario could run.
- Actual: **BLOCKED**. Static inspection shows an atomic event-first lock, set-based pending/confirmed updates, and a test asserting elapsed time `<= 10`; this does not establish actual elapsed time or PostgreSQL transaction behavior for the evaluated commit.
- Evidence: `apps/events/services.py::cancel_event`; `tests/test_cancellation_reporting.py::test_cancel_transitions_ticket_states_and_late_gateway_cannot_reverse` (not run); Docker error above.

### F07-C04 — Late gateway approval does not reverse cancellation

- Expected: final 0003 payment is pending when cancellation runs; after the slow approval arrives, ticket remains cancelled, confirmed event ticket remains refunded, and no terminal state is reversed.
- Command/action: the requested real delayed-worker scenario could not be started; no wait/HTTP/DB query was performed.
- Actual: **BLOCKED**. Static inspection shows `apply_payment_result` returns false if the event is no longer published and transitions only pending tickets. The test file has `test_real_payment_task_result_after_cancellation_is_ignored` parameterized for slow approval and refusal, but was not executed. No 30–45 second runtime result is available.
- Evidence: `apps/ticketing/services.py::apply_payment_result`; `tests/test_cancellation_reporting.py::test_real_payment_task_result_after_cancellation_is_ignored` (not run); Docker error above.

### F07-C05 — Cancelled event has zero availability and cannot be purchased

- Expected: cancelled availability is zero and purchase attempts are rejected in all purchase channels.
- Command/action: no HTTP/API or database query could run.
- Actual: **BLOCKED**. Static inspection shows `available_seats` returns zero for cancelled events, and the common purchase service rejects any event not `PUBLISHED`. This is not a runtime observation.
- Evidence: `apps/ticketing/services.py::available_seats` and `create_pending_ticket`; Docker error above.

### F07-C06 — Dashboard totals match web and partner ticket state

- Expected: Confirmados, Pendentes, Check-ins, Vagas disponíveis, Receita, and Estornados exactly match persisted tickets across both sales channels.
- Command/action: no seeded/test dataset, panel request, or SQL query could run.
- Actual: **BLOCKED**. Static inspection shows dashboard aggregation over shared `Ticket` rows, including status filters and `available_seats`. `test_dashboard_uses_ticket_states_snapshots_and_both_channels` and `test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard` contain assertions, but neither was executed against PostgreSQL.
- Evidence: `apps/reporting/services.py::event_dashboard`; named tests (not run); Docker error above.

### F07-C07 — Snapshot revenue, pending/refunded exclusion, and check-in semantics

- Expected: revenue sums only purchase-time price for confirmed tickets; pending/refunded are excluded; check-in is counted only for confirmed checked-in tickets and does not itself change status.
- Command/action: no DB fixture or UI panel could be exercised.
- Actual: **BLOCKED**. Static inspection shows `Sum(price_cents, filter=status=CONFIRMED)` and `Count(status=CONFIRMED, checked_in=True)`. The dashboard unit/integration test asserts snapshot amounts and status counts but was not executed; no actual displayed value or persisted state was observed.
- Evidence: `apps/reporting/services.py::event_dashboard`; `tests/test_cancellation_reporting.py::test_dashboard_uses_ticket_states_snapshots_and_both_channels` (not run); Docker error above.

### F07-C08 — Partner ticket participates in cancellation, check-in, and panel

- Expected: partner-created ticket shares inventory, check-in, cancellation transitions, API query state, and dashboard totals with web tickets.
- Command/action: no partner API requests or organizer UI interactions could run.
- Actual: **BLOCKED**. Static inspection shows partner purchase delegates to `create_pending_ticket`, all dashboard/cancel queries use the common Ticket table, and ticket lookup serializes status/checkedIn. A targeted test asserts the end-to-end path but was not executed.
- Evidence: `apps/partner_api/views.py`, `apps/events/services.py`, `apps/reporting/services.py`, and `tests/test_cancellation_reporting.py::test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard` (not run); Docker error above.

### F07-C09 — Foreign organizer cannot see dashboard data

- Expected: direct request to another organizer's management URL returns no event name, metrics, or ticket data.
- Command/action: no authenticated HTTP request could run.
- Actual: **BLOCKED**. Static inspection shows `manage_event` retrieves through `organizer_owned(...)`, before calling/rendering the dashboard. A targeted test expects HTTP 404 and an unchanged event after a foreign cancellation attempt, but was not executed. No response body was inspected at runtime.
- Evidence: `apps/events/views.py::manage_event`; `tests/test_cancellation_reporting.py::test_dashboard_and_cancellation_are_scoped_to_owner` (not run); Docker error above.

## Verdict

**INCONCLUSIVE / BLOCKED for C01–C09.** No criterion has a runtime PASS or FAIL verdict: the required Docker engine was inaccessible, preventing the contract scenarios and automated tests from running. Static code and test inspection is recorded as context only and cannot substitute for HTTP/UI/PostgreSQL evidence. Re-evaluation requires Docker engine access, then execution of the targeted cases and recording actual response bodies, persisted statuses, panel values, and timings. No code repair or state update was performed.
