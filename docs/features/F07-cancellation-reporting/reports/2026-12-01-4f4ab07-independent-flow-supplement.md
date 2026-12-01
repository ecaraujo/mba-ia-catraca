# F07 - Supplemental flow evaluation (partial)

- Feature: F07 - Event Cancellation and Reporting
- Date/time: 2026-12-01 21:20 UTC
- Evaluated commit: `4f4ab0718a6b1e68e163d2361417edd251591551`
- Branch / PR: detached local clone of `main`
- Tool/version: Codex, Git Bash, Docker Compose, Playwright Python, `curl.exe`
- Model: GPT-6
- Environment: Windows 11 host; Docker Desktop 4.60.1 / Linux engine amd64 29.2.0; PostgreSQL 17.12; Redis 8.4.7; isolated Compose project `f07eval4f4ab07`, port 18087
- Contract SHA-256: `287514c4b47f82e4bd3d2cde4b3e3d5870f8bee6e251b1f767311cc79d221ba3`
- Evaluator: separate context from implementer; no product/state changes by evaluator

## Scope and limitations

The detached clone at `4f4ab07` was started with `scripts/up.sh`, using real PostgreSQL and Redis. The run stopped at step 9 after reproducing an edit-form defect: an existing event rendered an empty `starts_at` field. The requested capacity/price change was not persisted and the following purchase returned `sold_out`. Therefore this was not a complete ordered run of evaluator steps 1-17. The implementer was informed; the evaluator did not repair product code.

The host `bash` command targeted WSL without `/bin/bash`; public scripts were run using Git Bash. An initial clone attempt without elevation was denied; a local clone was created after elevation and its `HEAD` was checked. The first gates attempt was contaminated by two temporary helpers in the clone root; those helpers were removed. A later clean gates run produced Ruff PASS and pytest `14 passed, 77 errors in 38.32s` (exit 1). The 77 errors were not diagnosed and are not attributed to a cause here.

## Contract items

| ID | Expected check | Observed result | Verdict |
|---|---|---|---|
| F07-C01 | Cancel published event; remove from storefront/API; purchase returns 404 | Not run before step 9 interruption. | Not run |
| F07-C02 | Cancelled event is immutable; repeat cancel/publish/edit and foreign-owner access denied | Cancelled-event operations not run. B's direct access to E1 returned 404 without event data, but does not cover cancellation lifecycle. | Not run |
| F07-C03 | Pending becomes cancelled and confirmed becomes refunded within 10 seconds | Not run. | Not run |
| F07-C04 | Slow gateway response cannot reverse cancellation after 45 seconds | Not run. | Not run |
| F07-C05 | Cancelled event has zero seats and accepts no sales | Not run. | Not run |
| F07-C06 | Dashboard matches the combined test dataset | Partial: after E1 had two confirmed tickets, dashboard displayed `2, 0, 0, 0, R$ 200,00, 0`. The intended four-purchase dataset was not reached because edit failed and T4 returned 409. | FAIL |
| F07-C07 | Revenue uses purchase-time price; check-in does not change status; refunds excluded | Partial: before edit, revenue was R$ 200,00 for C1/T3 at R$100 each. Price change did not persist; refund not tested. | FAIL |
| F07-C08 | Partner ticket flows through dashboard/check-in/cancellation like web ticket | T2/T3 API purchases affected inventory, dashboard and check-in. This run did not verify a confirmed partner ticket through cancellation. | Partial |
| F07-C09 | Another organizer cannot see event data through direct URL | Playwright as B opened E1 URL and received 404 ?No Event matches the given query?; event name/data absent. Seed participant received 403 with no E1 data; visitor was redirected to login with no E1 data. | PASS (observed checks) |
| F07-C10 | Complete cross-feature flow 1-17 from clean clone | Not completed. Steps 2-8 and parts of 10-11 were exercised; step 9 failed and stopped a valid full-flow run. | FAIL |
| F07-C11 | Latest reports/state/commits coherent; each feature has independent PASS | At the evaluated snapshot, `docs/project-state.json` still marked F07 `in_progress`, result `FAIL`, with prior evaluated commit `11b239b...`; it did not record PASS after this commit. The other features were not fully audited in this run. | FAIL |
| F07-C12 | Real parallel-wave PRs and overlapping timestamps | Not checked in this flow. | Not run |

## Observed actions and evidence

The automation did not follow the published 1-17 order throughout. On the second clean attempt, invalid-date creation (step 3) happened before draft E1 (step 2). The list below records observed results approximately chronologically; it is not a complete valid run of the published flow.

1. `scripts/up.sh` built and started web, worker, beat, PostgreSQL and Redis. Health checks became healthy. Organizer A's seed account was usable.
2. A creation attempt with yesterday's date stayed on the creation form and displayed `A data e hora de inicio precisam estar no futuro.`
3. E1 was created as draft. UI and `GET /api/partner/events` did not list E1.
4. E1 was published; API returned `priceCents=10000`, `availableSeats=2`.
5. A new participant was registered through UI. Web purchase showed `Pendente`, code `XBXFXV9F`; after five seconds and reload it showed `Confirmado`.
6. API purchase with card ending 0004 returned HTTP 202 `{"ticketId":"tkt_309177a59312","code":"E5VXPUKW","status":"pending"}`; listing then showed `availableSeats=0`.
7. Another purchase before 30 seconds returned HTTP 409 `{"error":"sold_out"}`; storefront showed `Ingressos esgotados`.
8. After 45 seconds, T2 returned `status=declined`. New T3 returned 202 and, after five seconds, its query returned `status=confirmed`.
9. Attempt to reduce capacity to 1 left E1 unchanged. For capacity 3 / price R$150, management form rendered `input[name="starts_at"]` empty despite the event already having a future date. The change was not saved. A later GET showed capacity `2`, price `100`; T4 therefore received HTTP 409 `sold_out`. Dashboard remained Confirmados 2, Pendentes 0, Check-ins 0, Vagas disponiveis 0, Receita R$ 200,00, Estornados 0. This stopped the rest of the published sequence.
10. R10 UI messages observed: C1 -> `Entrada liberada`; repeat C1 -> `Ingresso j\u00e1 utilizado`; C2 (declined) -> `Ingresso n\u00e3o confirmado`; `ZZZZZZZZ` -> `Ingresso inv\u00e1lido para este evento`. Dashboard then showed one check-in.
11. B's direct access to E1 returned 404 without event data. B created/published E2; partner purchase returned 202. Seed participant received 403 without E1 data; visitor was redirected to login without E1 data.
12. Steps 12-16 were not run after the step 9 defect. Clean gates run after temporary helper removal printed `All checks passed!`, `156 files already formatted`, then `14 passed, 77 errors in 38.32s`; exit code 1.
13. `scripts/down.sh` stopped the services; `docker ps --filter name=f07eval4f4ab07` listed no containers and `curl http://localhost:18087/health/` returned connection refused / HTTP 000. A later up of the isolated project completed health checks and allowed seed login. Final cleanup removed only this evaluator's containers, volumes, network and clone.

## Verdict

- Result: **FAIL / incomplete**
- Observed blocker: the step 9 management form rendered `starts_at` empty; price/capacity change was not persisted and T4 returned `409 sold_out`.
- Not completed: F07-C01 through C05, C12, and evaluator steps 12-16; F07-C10 failed because steps 1-17 were not completed.
- Limitation: Windows host with Docker Desktop Linux. An independent evaluator must repeat the complete flow from a clean clone on a commit containing the form correction.

This supplement does not replace or edit earlier reports. A full post-fix evaluation must use a new report file.