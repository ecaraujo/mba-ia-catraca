# F07 independent evaluation — C01–C09 (elevated rerun)

- Feature / scope: F07, functional criteria C01–C09 only.
- Evaluated commit: `fbb9babea5e2b281a638649f5b10daaf25e09641`, branch `feature/f07-cancellation-reporting`.
- Evaluation time: 2026-11-30 09:59 America/Sao_Paulo (UTC−03:00).
- Evaluator: OpenAI Codex, GPT-6; independent subagent context, separate from the implementer.
- Environment: Windows host / Docker Desktop Linux containers; Docker client 29.2.0, API 1.53; Python 3.13.14 in app/test containers; Django/PostgreSQL 17.12-alpine. Test settings inherit `DATABASES` with `django.db.backends.postgresql` from `config/settings/base.py`.
- Contract: `docs/features/F07-cancellation-reporting/acceptance-contract.md`, Git blob SHA-1 `1e08570a47ec834a470b5b07a5d53983d9a4606c`.
- The preceding report `2026-11-30-fbb9babe-independent-c01-c09.md` (hash `8d6836b1a1cf9a999f720b61e7ba05ce67b637a1`) was not modified.
- Source authority read in the first evaluation: `AGENTS.md`, full `docs/enunciado.md`, `docs/PRD.md`, `docs/traceability.md`, `docs/architecture/architecture.md`, and the full F07 OpenSpec proposal/design/spec/tasks and acceptance contract.

## Setup, commands, and actual outputs

The first Docker attempt lacked access to the Docker Desktop engine. For this rerun, the user explicitly authorized execution with `sandbox_permissions=require_escalated`; escalation succeeded. All resources used the isolated Compose project `catraca-f07-eval-20261130`; the web port was set to 18087.

Startup command:

```text
set WEB_PORT=18087&& docker compose -p catraca-f07-eval-20261130 -f compose.yaml --env-file .env.example up -d --build
```

Actual result: build succeeded; isolated PostgreSQL and Redis became healthy; web became healthy; worker and beat started. `docker compose ps` reported all five services healthy/up and web mapped `0.0.0.0:18087->8000/tcp`.

Actual HTTP health request:

```text
curl.exe -sS -i http://localhost:18087/health/
```

Actual response was `HTTP/1.1 200 OK` with body `{"status": "ok"}`.

Actual authenticated partner list request (using the documented fake local seed key):

```text
curl.exe -sS -i -H X-Api-Key:catraca-partner-local-key http://127.0.0.1:18087/api/partner/events
```

Actual response was `HTTP/1.1 200 OK`, `Content-Length: 2`, body `[]`. There were no seed events, so this only establishes the live API route and empty-list behavior; it is not event-cancellation evidence.

Targeted F07 functional test command:

```text
docker compose -p catraca-f07-eval-20261130 -f compose.yaml --env-file .env.example --profile test run --rm tests uv run pytest -q tests/test_cancellation_reporting.py
```

Actual result:

```text
.........                                                                [100%]
9 passed in 1.83s
```

This test file uses Django `Client` HTTP requests, real PostgreSQL test databases, persisted model assertions, service assertions, and a cancellation elapsed-time assertion. It is targeted F07 functional evidence; it does not prove every scenario against a browser or a real delayed worker. `config/settings/test.py` sets `CELERY_TASK_ALWAYS_EAGER = True`, so tests execute Celery tasks eagerly. In particular, the C04 test calls `process_payment_attempt.apply(...)` after cancellation rather than waiting 30–40 seconds for a live worker delivery.

Cleanup command:

```text
docker compose -p catraca-f07-eval-20261130 -f compose.yaml --env-file .env.example down --volumes --remove-orphans
```

Actual result: all five containers, both project volumes, and the isolated project network were stopped and removed. No other project was targeted.

## Results by criterion

### F07-C01 — Cancel removes public event and rejects partner purchase — PASS (targeted test evidence)

- Expected: owner cancellation removes the event from storefront and partner list; API purchase returns 404 `{"error":"event_not_available"}`.
- Action/evidence: targeted test `test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard` runs through Django `Client`, cancels as owner, asserts the event is absent from storefront and partner list, then asserts partner purchase returns HTTP 404 with the exact error body. Test command and `9 passed` output are recorded above.
- Actual: all assertions passed. This is Django request-client integration evidence, not a browser session against the live web server. Live API health/list endpoint were additionally reached, but the live list was empty and did not exercise cancellation.

### F07-C02 — Cancellation is irreversible and foreign owner is denied — PASS (service and request-client evidence)

- Expected: repeated cancellation, edit, publish, and foreign-owner operations are denied; event remains cancelled or unchanged as appropriate and foreign dashboard data is not returned.
- Action/evidence: `test_repeat_cancel_publish_edit_and_foreign_owner_are_rejected` asserts repeat cancellation, foreign owner cancellation, republish, and edit rejection. `test_dashboard_and_cancellation_are_scoped_to_owner` issues Django `Client` GET/POST requests as the other organizer, expects HTTP 404, and verifies the event remains published. Both are included in the passing targeted command above.
- Actual: all assertions passed. UI messages for the owner's second edit/publish/cancel were not inspected in a real browser.

### F07-C03 — Pending and confirmed tickets resolve within 10 seconds — PASS (database-backed functional test)

- Expected: cancellation transitions pending→cancelled and confirmed→refunded within 10 seconds.
- Action/evidence: `test_cancel_transitions_ticket_states_and_late_gateway_cannot_reverse` measures `monotonic()` around `cancel_event`, asserts elapsed `<= 10`, reloads persisted records, and asserts pending=`cancelled`, confirmed=`refunded`, declined unchanged, and cancelled availability zero. The test passed in the targeted PostgreSQL-backed run above. The exact measured duration is asserted by the test but not printed by pytest.
- Actual: all assertions passed; the test's measured duration was below 10 seconds.

### F07-C04 — Late gateway result does not reverse cancellation — PARTIAL

- Expected: a final-0003 payment is left pending at cancellation, its real 30–40 second gateway approval arrives later, and the ticket remains cancelled; an already-confirmed ticket remains refunded.
- Action/evidence: parameterized test `test_real_payment_task_result_after_cancellation_is_ignored` creates simulated final-0003 and final-0004 attempts, cancels the event, invokes the actual task function via `.apply`, checks result `IGNORED`, and verifies the ticket remains cancelled. It passed as part of the targeted run. The project test settings make Celery eager; the test does not wait for the configured delayed delivery or observe the live worker after 30–45 seconds.
- Actual: terminal-state guard after task invocation passed. The acceptance contract's real delayed-worker timing scenario remains **unverified**; no PASS is claimed for that portion.

### F07-C05 — Cancelled event has zero availability and rejects purchases — PASS (targeted request/service evidence)

- Expected: availability is zero and purchase attempts are unavailable after cancellation.
- Action/evidence: `test_cancel_transitions_ticket_states_and_late_gateway_cannot_reverse` asserts cancelled event availability is zero. `test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard` asserts zero dashboard availability and API purchase 404 `event_not_available` after cancellation. Both passed in the targeted run.
- Actual: all assertions passed. Storefront removal and partner listing emptiness are also asserted in the latter test.

### F07-C06 — Dashboard totals match persisted web and partner sales — PASS (database-backed integration evidence)

- Expected: all six panel numbers match persisted tickets across channels.
- Action/evidence: `test_dashboard_uses_ticket_states_snapshots_and_both_channels` creates confirmed, pending, checked-in, declined, cancelled, and refunded rows, then asserts exact metrics: confirmed 2, pending 2, check-ins 1, refunded 1, revenue 30075 cents / display 300.75, available seats 4. `test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard` asserts partner ticket inclusion before and after cancellation. `test_owner_management_page_renders_dashboard_metrics` confirms the management page renders the panel and formatted revenue. The targeted command passed.
- Actual: all listed assertions passed against PostgreSQL-backed test data. The full six-value panel HTML was not separately captured as a screenshot.

### F07-C07 — Snapshot revenue and check-in/refund semantics — PASS (database-backed functional test)

- Expected: confirmed revenue uses ticket purchase snapshots; pending/refunded are excluded; only confirmed checked-in tickets count as check-ins; check-in does not change status.
- Action/evidence: `test_dashboard_uses_ticket_states_snapshots_and_both_channels` changes event price after creating snapshot rows and asserts exact revenue `30075` cents, two confirmed, two pending, one check-in, and one refunded. The partner end-to-end test checks a confirmed partner ticket in, then cancels and verifies status refunded, `checkedIn=true`, zero confirmed/check-ins/revenue, and refunded 1. Both passed in the targeted run.
- Actual: all assertions passed.

### F07-C08 — Partner ticket shares cancellation/check-in/dashboard behavior — PASS (Django request-client integration evidence)

- Expected: partner-created ticket shares inventory, API lookup, check-in, cancellation transitions, and dashboard totals.
- Action/evidence: `test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard` posts a partner purchase (expects 202), checks shared availability, exercises organizer check-in, cancels through the organizer route, reads ticket status through partner GET, and verifies panel totals and zero availability. It passed in the targeted run.
- Actual: all assertions passed. This uses Django `Client` requests and persisted PostgreSQL test state; it is not a browser-driven session.

### F07-C09 — Foreign organizer cannot see management/dashboard data — PASS (request-client integration evidence)

- Expected: direct management URL for another organizer returns no event name, metrics, ticket data, or mutation access.
- Action/evidence: `test_dashboard_and_cancellation_are_scoped_to_owner` logs in the second organizer using Django `Client`, GETs the management URL, asserts HTTP 404, POSTs cancellation, asserts HTTP 404, and confirms event status unchanged. It passed in the targeted run.
- Actual: all assertions passed. The test asserts denial status and unchanged state; it does not inspect rendered response bytes for each sensitive field because the expected response is 404.

## Verdict

**C01, C02, C03, C05, C06, C07, C08, C09: PASS on the stated targeted PostgreSQL/Django request-client evidence. C04: PARTIAL; terminal guard passed, real 30–40 second worker timing remains unverified.** The live web health endpoint and live partner list endpoint also responded, and the evaluator-owned Compose project was fully cleaned up. This is not a full browser/18-step evaluator run. No code, contract, tasks, or project-state files were changed; no commit was created.
