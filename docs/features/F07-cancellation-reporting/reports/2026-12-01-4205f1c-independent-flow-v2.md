# F07 - Independent evaluation on 4205f1c

- Feature: F07 - Event Cancellation and Reporting
- Date/time: 2026-12-01 21:35 UTC
- Evaluated commit: `4205f1cf0f11e0c99ef8dcdbd3adb95ffae552a2`
- Branch / PR: clean local clone, detached at `4205f1c`
- Tool/version: Codex (GPT-6), Git Bash, Docker Compose, Playwright Python, urllib, GitHub connector
- Environment: Windows 11 host; Docker Desktop 4.60.1, Linux amd64 engine 29.2.0; Python 3.13.14 container, PostgreSQL 17.12, Redis 8.4.7; Compose project `f07eval4205f1c`, port 18088
- Contract SHA-256: `287514c4b47f82e4bd3d2cde4b3e3d5870f8bee6e251b1f767311cc79d221ba3`
- Evaluator independence: separate context from implementer; no product/spec/state edits

## Summary

The clean clone started and passed the harness gate (`92 passed in 49.13s`). Steps 2-10 of the published flow passed after the form correction. Step 11 could not complete: the expected organizer event list URL `/organizer/events/` returned HTTP 404 because the route is absent. B's direct request to E1 also returned 404 without event data. Following the instruction to stop the published sequence on a product defect, E2 and later sequential steps were not run as continuations of that flow. Independent F07 cancellation, concurrency, auth/error, gate and lifecycle checks were run separately and are recorded below. C10 is FAIL because the required 1-17 flow did not complete in order.

## Contract results

| Contract ID | Observed result | Verdict |
|---|---|---|
| F07-C01 | Owner cancelled published E3. It disappeared from storefront and partner event list; purchase returned 404 `event_not_available`. | PASS |
| F07-C02 | After cancellation, manage page had no edit/check-in inputs. Repeated publish/cancel and direct edit did not restore/change event; foreign organizer direct request returned 404 without data. | PASS |
| F07-C03 | Before cancellation T5 was pending and T6 confirmed. Within 0.14s after cancel, T5 was `cancelled` and T6 `refunded`. | PASS |
| F07-C04 | At about 50s from T5 purchase (45s after cancellation), its API status remained `cancelled`. | PASS |
| F07-C05 | Cancelled E3 was absent from partner list; purchase returned 404; dashboard displayed 0 available seats. | PASS |
| F07-C06 | E1 dashboard after all three confirmed purchases/check-in: `3, 0, 1, 0, R$ 350,00, 0`. E3 after cancellation: `0, 0, 0, 0, R$ 0,00, 1`. E4/E5 each: `5, 0, 0, 0, R$ 50,00, 0`. | PASS |
| F07-C07 | E1 purchases at R$100, R$100, then R$150 produced R$350. Check-in retained the confirmed count/revenue. Refunded E3 ticket was excluded; its revenue was R$0. | PASS |
| F07-C08 | Partner API T5/T6 were included in E3 inventory, cancellation transitions, API status reads and dashboard refunded count. | PASS |
| F07-C09 | B direct E1 request returned 404 with no event name/data; seed participant returned 403; visitor was redirected to login, none displaying E1. | PASS |
| F07-C10 | Full evaluator flow 1-17 did not complete because step 11 organizer list returned 404. Later independent checks do not count as completing the ordered flow. | FAIL |
| F07-C11 | `project-state.json` at the evaluated commit still recorded F07 `in_progress`, `FAIL`, and the older report/commit. It did not point at this evaluation or record PASS. | FAIL |
| F07-C12 | README lists F05 PR #1 and F06 PR #3. GitHub connector confirmed both PRs exist and are closed. Local Git timestamps for their first/last listed commits show overlap (details below). | PASS |

## Published flow evidence, in order until step 11

1. `scripts/up.sh` on the detached clean clone built and started web, worker, beat, PostgreSQL and Redis; all health checks became healthy. Seed organizer A login worked.
2. UI-created draft E1 was absent from storefront and `GET /api/partner/events`.
3. Creating an event dated yesterday stayed on the form and displayed `A data e hora de início precisam estar no futuro.`
4. Publishing E1 made it visible with `priceCents=10000`, `availableSeats=2`.
5. A new participant was registered through the UI. Web purchase showed pending with code `LRNJLUM9`, then after 5s/reload showed confirmed.
6. API purchase with card `4000000000000004` returned HTTP 202: `{"ticketId":"tkt_95d0c2d86e1a","code":"4JC45B6N","status":"pending"}`; event listing showed 0 available seats.
7. Next API purchase returned HTTP 409 `{"error":"sold_out"}`; participant storefront displayed `Ingressos esgotados`.
8. After 45s T2 queried as `declined`. T3 with card `...0001` returned 202 and was confirmed after 5s.
9. Management form loaded `starts_at=2027-01-15T20:00`. Capacity 1 was rejected with `A lotação não pode ficar abaixo das vagas ocupadas.` Capacity 3 / price 150 was accepted with start time preserved. T4 returned 202 and confirmed. Panel was `3, 0, 0, 0, R$ 350,00, 0`.
10. R10 UI messages: C1 -> `Entrada liberada`; repeat C1 -> `Ingresso já utilizado`; C2 -> `Ingresso não confirmado`; `ZZZZZZZZ` -> `Ingresso inválido para este evento`. Panel then showed one check-in: `3, 0, 1, 0, R$ 350,00, 0`.
11. As organizer B, `GET /organizer/events/` returned HTTP 404. Django's URLconf response listed routes and did not include an organizer event list. This route is explicitly required by step 11. B direct `GET /organizer/events/evt_xnthinew6qdl/` returned 404 with no E1 name/data. This blocked completion of the published flow; E2 and sequential steps 12-17 were not continued.

## Independent post-interruption contract checks

### Cancellation and reporting scenario

Created and published E3 `evt_zdxuannykayl` (capacity 5, R$50). Partner T5 (card ending 0003) returned 202 pending with ticket `tkt_ac3993e12d7e`, code `PGN4TR8L`. Partner T6 (card ending 0001) became confirmed after 5.13s, code `XB9XNDQJ`. Owner cancelled E3; UI cancellation completed in 0.104s. Within 0.14s, API showed T5 `cancelled` and T6 `refunded`. E3 was missing from storefront/API and a further partner purchase returned HTTP 404 `{"error":"event_not_available"}`. The cancelled management page showed no edit or check-in inputs and dashboard `0,0,0,0,R$0,1`. Direct repeat publish, repeat cancel and edit POSTs left event cancelled and named `Independent F07 E3`. About 50s after T5 purchase (45s after cancellation), T5 was still cancelled. This covers C01-C08, including partner sales and refund/revenue reporting.

### Concurrency and API contract

Two new capacity-5 events were tested with 30 concurrent partner API purchases each:

- E4 `evt_o991luf1ipzt`: HTTP counts `{202: 5, 409: 25}`; dashboard reached `5,0,0,0,R$50,0` 3.332s after the burst.
- E5 `evt_j8olgl8e38mk`: HTTP counts `{202: 5, 409: 25}`; dashboard reached `5,0,0,0,R$50,0` 3.164s after the burst.

For each of the three partner routes, both missing and incorrect API keys returned HTTP 401 `{"error":"unauthorized"}`. A purchase with a valid key and `cardNumber=123` returned HTTP 422 `{"error":"invalid_request"}`. An unknown ticket returned HTTP 404 `{"error":"ticket_not_found"}`.

### Harness and seed lifecycle

`bash scripts/gates.sh` (via Git Bash) completed successfully: Ruff `All checks passed!`, 158 files formatted, `92 passed in 49.13s`.

`scripts/down.sh` removed all project containers/network. `docker ps --filter name=f07eval4205f1c` listed no containers; `curl http://localhost:18088/health/` returned connection refused / HTTP 000. `scripts/up.sh` then succeeded again. After re-up, Playwright login succeeded with all three seed accounts: organizer A, organizer B and seed participant.

Final cleanup ran `docker compose down -v --remove-orphans`; no project containers remained, port 18088 refused connections, and only the evaluation clone and its named volumes/network were removed.

## C11 state and C12 PR evidence

C11 is FAIL in this snapshot: `docs/project-state.json` still says F07 is `in_progress`, latest result `FAIL`, and points to the prior report evaluated at `11b239b...`. A new report cannot be its own already-committed referenced report at the evaluated commit; no state edits were made.

C12: README links F05 PR #1 and F06 PR #3. GitHub connector found both closed PRs (F05 closed 2026-11-30T21:17:53Z; F06 closed 2026-11-30T21:15:10Z). Git commit timestamps from the clone (local -03:00; UTC shown here) were:

- F05 / PR #1: first `2bf3de3`, 2026-11-28T00:18:31Z; last `c0d2b31`, 2026-11-30T21:16:48Z.
- F06 / PR #3: first `3bbfbc4`, 2026-11-30T20:09:43Z; last `7899023`, 2026-11-30T21:14:50Z.

Each first commit precedes the other PR's last commit. PR links: https://github.com/ecaraujo/mba-ia-catraca/pull/1 and https://github.com/ecaraujo/mba-ia-catraca/pull/3.

## Final verdict

- Result: **FAIL**
- Blocking failure: step 11 requires an organizer event list, but `/organizer/events/` returned HTTP 404 because no such route is registered. The direct foreign-owner management URL was correctly denied without data.
- F07-C10: FAIL because the public evaluator flow stopped at step 11 and was not completed in exact order.
- F07-C11: FAIL because project state still records F07 FAIL and the older evaluation.
- Other independently exercised F07 cancellation, reporting, concurrency, auth/errors and harness checks passed as detailed above.