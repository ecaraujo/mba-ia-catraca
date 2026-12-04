# Tasks

## 1. Role-based web navigation (F02/F03)

- [x] 1.1 Add a shared role-aware navigation template; migrate storefront, tickets, organizer list/management/forms, login, and registration pages to extend it; verify visitor/participant/organizer links and CSRF logout with Django Client/Playwright tests. Verified by `bash scripts/gates.sh` (Git Bash + Docker): 100 passed.
- [x] 1.2 Redirect organizers to `/organizer/events/` and participants to `/` after login while respecting only safe same-host `next` targets; add success, role-default, safe-next and external-next tests; keep R13 backend authorization tests passing. Verified by `tests/test_identity_access.py` in the full Docker gate: 7 passed, including R13 authorization and role redirects.
- [x] 1.3 Update F02/F03 acceptance-contract rows for UI discoverability and login destinations; verify each added expectation has an automated test and contract mappings remain valid. Verified by the new `test_navigation_links_are_limited_by_role`, existing Playwright registration/login/logout flow, and strict OpenSpec validation.

## 2. Event edit feedback (F03)

- [x] 2.1 Restore the event object from storage after a rejected service update while retaining form errors; add a capacity-below-occupancy regression test asserting both saved values and rejection feedback, then run the F03 Docker tests. `tests/test_event_management.py`: 20 passed in Docker; full suite: 100 passed.

## 3. Inventory ownership and check-in normalization (F04)

- [x] 3.1 Centralize occupied-seat counting in `apps.ticketing.services`, route event availability/capacity checks through that function, and remove unused duplicate capacity helpers; `bash scripts/gates.sh` via Git Bash + Docker passed all 100 tests, including event, ticketing, payment, cancellation and reporting.
- [x] 3.2 Normalize check-in codes by trimming and uppercasing while retaining R10 precedence/messages; parameterized ticketing tests cover lower-case/whitespace codes across R10 states. Full Docker gate: 100 passed.
- [x] 3.3 Update the F04 acceptance-contract check-in verification and confirm its existing PRD/R10 mappings remain accurate. F04-C07 now documents normalized code input; R10 ordering/messages remain unchanged and covered by `test_checkin_order_and_status_independence`.

## 4. Partner API compatibility (F06)

- [ ] 4.1 Accept valid required purchase fields alongside ignored extra JSON fields without changing authorization/validation order; add valid-extra and missing-required-field-plus-extra tests for exact HTTP status/body.
- [ ] 4.2 Serialize `startsAt` with the configured timezone offset while preserving the same instant and response shape; add an offset/instant test and run the F06 Docker tests.
- [ ] 4.3 Update the F06 acceptance contract to cover extra fields and configured-offset timestamps; verify the contract mapping.

## 5. Cross-feature traceability (architect/spec writer)

- [ ] 5.1 Add PRD-X13 F01→F05, PRD-X14 F01→F06, and PRD-X15 F01→F07 using the behaviors stated in the existing reports; map them to F05-C02/C03, F06-C01, and F07-C10 respectively, then verify every dependency edge and cross criterion is represented in `docs/traceability.md` and a contract.
- [ ] 5.2 Add the same cross-criterion references to the existing F05/F06/F07 contract rows and confirm the linked report evidence actually proves them; if evidence is insufficient, create a new verification item and leave the affected feature open for independent re-evaluation.

## 6. README and historical report clarity

- [ ] 6.1 Correct `$API` to the host root, add exact `$WEB`/`$API`/`$KEY` commands and account/organizer URLs, and verify the documented authenticated API command returns 200 in the Docker harness.
- [ ] 6.2 Add the delivery-rules checklist; explain stack rationale, PostgreSQL R07 locking and evidence, asynchronous gateway/outbox, evaluator isolation, single Gunicorn worker, and local DEBUG/HTTPS coupling; verify each statement against current code/configuration.
- [ ] 6.3 Replace the PR list with a table separating implementation PRs from correction/evaluation PRs and identify Wave 3 #1/#3 as parallel; list each feature's actual spec, design, tasks, contract, and reports path, then compare it with GitHub and `project-state.json`.
- [ ] 6.4 Clarify F04/F05/F06 report chronology through new later independent reports (never edit prior reports); verify each new report is unique, PASS, path-valid and committed after the older BLOCKED attempts.

## 7. Integrated automated verification

- [ ] 7.1 Run `bash scripts/gates.sh` through Docker after code/docs integration; require Ruff, format, PostgreSQL-backed tests and report-immutability check to pass.
- [ ] 7.2 Run `openspec validate --all --strict`, `git diff --check`, and a JSON/schema check for project state; fix every reported issue before requesting independent evaluation.

## 8. Independent feature evaluations

- [ ] 8.1 Have a fresh independent evaluator assess F01 against its updated contract on the integrated commit and create a new immutable PASS report; verify report metadata, per-item evidence, path and commit ancestry.
- [ ] 8.2 Have fresh independent evaluators assess F02 and F03 against their updated contracts and create new immutable PASS reports; verify report metadata, per-item evidence, paths and commit ancestry.
- [ ] 8.3 Have fresh independent evaluators assess F04, F05, and F06 against their updated contracts and create new immutable PASS reports; verify per-item evidence, including F04 R07 on real PostgreSQL, F05 standard timing, and F06 exact routes and validation order.
- [ ] 8.4 Have a fresh independent evaluator assess F07 against its contract and the updated README/PR traceability, then create a new immutable PASS report; verify C10 clean-clone flow and C12 PR chronology evidence.

## 9. Project state and post-commit reconciliation

- [ ] 9.1 After every new evaluation report is merged, update all seven state pointers to the newest reports and set features to `completed` only if each latest report is PASS; verify each report exists, each evaluated commit is an ancestor of main, and the state schema/gates pass.
- [ ] 9.2 Perform a separate read-only post-commit C11 reconciliation of all seven completed features, report chronology/immutability, state coherence, and PR integration; store evidence outside `reports/`, then verify the evidence file exists in main.

## 10. Final evaluator flow

- [ ] 10.1 From a clean clone of final main, execute evaluator steps 1–18 through the Docker harness; run the 30-request capacity-5 PostgreSQL API stress against two new events (and repeat additional rounds if any discrepancy occurs), confirm exactly 5 HTTP 202 plus 25 HTTP 409 per round, then run down/re-up and verify complete teardown.
