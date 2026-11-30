# F07 independent evaluation — C04 real worker rerun

- Feature / scope: F07-C04 only; follow-up to the elevated C01–C09 evaluation.
- Evaluated commit: `fbb9babea5e2b281a638649f5b10daaf25e09641`, branch `feature/f07-cancellation-reporting`.
- Evaluation time: 2026-11-30 10:07 America/Sao_Paulo (UTC−03:00).
- Evaluator: OpenAI Codex, GPT-6; independent subagent context, separate from the implementer.
- Environment: Windows host / Docker Desktop Linux containers; Docker client 29.2.0, API 1.53; app/test runtime Python 3.13.14; PostgreSQL 17.12-alpine. Normal Compose services use `config.settings.dev`; the worker ran as a separate live Celery service, not the eager test runner.
- Contract: `docs/features/F07-cancellation-reporting/acceptance-contract.md`, Git blob SHA-1 `1e08570a47ec834a470b5b07a5d53983d9a4606c`.
- This report supplements the existing reports. No previous report was edited.

## Isolated runtime and evidence

Started a fresh isolated project `catraca-f07-c04-worker-20261130` on host port 18088 using the normal Compose app/worker services and the local-only seed environment. PostgreSQL, Redis, web, worker, and beat became healthy. No test profile or eager Celery setting was used.

Relevant command:

```text
set WEB_PORT=18088&& docker compose -p catraca-f07-c04-worker-20261130 -f compose.yaml --env-file .env.example up -d --build
```

Created and published a capacity-5 event through the organizer's web UI. Created the control ticket and the slow ticket through the partner purchase HTTP route. The API-key header below was supplied from the local fake seed key; the value is intentionally redacted in this report per repository security instructions.

Control ticket, card final 0001:

```text
curl.exe -sS -i -H X-Api-Key:$KEY -H Content-Type:application/json --data-binary @.eval-c04-confirmed.json http://127.0.0.1:18088/api/partner/events/evt_k3db4al148cr/purchases
HTTP/1.1 202 Accepted
Date: Mon, 30 Nov 2026 13:05:12 GMT
{"ticketId": "tkt_c7dd66ce676c", "code": "5WMLC722", "status": "pending"}
```

The subsequent partner ticket lookup at 13:05:20 UTC returned HTTP 200 and:

```json
{"ticketId":"tkt_c7dd66ce676c","code":"5WMLC722","eventId":"evt_k3db4al148cr","status":"confirmed","checkedIn":false}
```

Slow ticket, card final 0003:

```text
curl.exe -sS -i -H X-Api-Key:$KEY -H Content-Type:application/json --data-binary @.eval-c04-slow.json http://127.0.0.1:18088/api/partner/events/evt_k3db4al148cr/purchases
HTTP/1.1 202 Accepted
Date: Mon, 30 Nov 2026 13:05:28 GMT
{"ticketId": "tkt_d3f1030cbc10", "code": "CX6SEVKG", "status": "pending"}
```

The owner then cancelled via the authenticated organizer route at 13:05:37 UTC, nine seconds after the slow purchase and before its 30–40 second due time:

```text
curl.exe -sS -i -b .eval-c04.cookies -c .eval-c04.cookies -H X-CSRFToken:$CSRF -H Referer:http://127.0.0.1:18088/organizer/events/evt_k3db4al148cr/ -d csrfmiddlewaretoken=$CSRF http://127.0.0.1:18088/organizer/events/evt_k3db4al148cr/cancel/
HTTP/1.1 302 Found
Date: Mon, 30 Nov 2026 13:05:37 GMT
Location: /organizer/events/evt_k3db4al148cr/
```

The actual CSRF value is omitted. Immediate API queries at 13:05:44 and 13:05:46 UTC returned HTTP 200 and showed the slow ticket `cancelled` and the control ticket `refunded` respectively.

Worker log evidence (`docker compose ... logs --since 2m worker`; container timestamps are America/Sao_Paulo, UTC−03:00):

```text
worker-1 | [2026-11-30 10:05:28,935: INFO/MainProcess] Task apps.payments.tasks.process_payment_attempt[ca59c685-6f47-4933-a2eb-27b2fd369605] received
worker-1 | [2026-11-30 10:06:03,941: INFO/ForkPoolWorker-7] Task apps.payments.tasks.process_payment_attempt[ca59c685-6f47-4933-a2eb-27b2fd369605] succeeded in <duration omitted>: 'ignored'
```

The worker task ID was `ca59c685-6f47-4933-a2eb-27b2fd369605`. The first line is at 10:05:28.935 local time; the successful result line is at 10:06:03.941 local time, about 35 seconds after the slow purchase. The worker returned `'ignored'` after the delayed gateway due time, not the eager `.apply()` path used by the earlier test.

After more than 45 seconds from the slow purchase, partner ticket lookup at 13:06:30 UTC returned HTTP 200:

```json
{"ticketId":"tkt_d3f1030cbc10","code":"CX6SEVKG","eventId":"evt_k3db4al148cr","status":"cancelled","checkedIn":false}
```

Thus the delayed worker executed against the isolated database after cancellation; the status remained persisted as `cancelled`. The control ticket had already been observed refunded after the same cancellation.

Cleanup command:

```text
docker compose -p catraca-f07-c04-worker-20261130 -f compose.yaml --env-file .env.example down --volumes --remove-orphans
```

Actual output confirmed all five isolated containers, both volumes, and the project network were removed. Temporary local cookie/JSON request files were deleted. No application files or project state were changed.

## F07-C04 verdict

**PASS for this evaluated scenario.** The final-0003 partner ticket was pending, cancellation occurred nine seconds after purchase, a separate ticket had been confirmed before cancellation, the real worker completed the delayed attempt about 35 seconds after purchase with result `ignored`, and API reads showed the slow ticket remained `cancelled` while the confirmed control ticket became `refunded`. No status reversal was observed after the delayed worker result.
