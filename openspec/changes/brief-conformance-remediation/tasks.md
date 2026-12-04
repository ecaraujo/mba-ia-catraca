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

- [x] 4.1 Accept valid required purchase fields alongside ignored extra JSON fields without changing authorization/validation order; tests prove valid extras return 202 and missing required fields plus extras return exact 422 JSON. F06 Docker tests: 22 passed.
- [x] 4.2 Serialize `startsAt` with the active configured timezone offset while preserving the same instant and response shape; offset/instant test passes. F06 Docker tests: 22 passed.
- [x] 4.3 Update the F06 acceptance contract to cover extra fields and configured-offset timestamps; C02/C03/C04 now express these behaviors and map to PRD API criteria. F06 Docker tests: 22 passed.

## 5. Cross-feature traceability (architect/spec writer)

- [x] 5.1 Added PRD-X13 F01→F05, PRD-X14 F01→F06, and PRD-X15 F01→F07 and mapped them in `docs/traceability.md`; all 15 dependency edges now have cross-feature coverage in a feature contract.
- [x] 5.2 Added the cross-criterion references to F05-C02/C03, F06-C01, and F07-C10. Read the linked F01/F05/F06/F07 reports: their real Docker/seed, worker/Redis timing, authenticated API, and clean-clone lifecycle evidence supports these behaviors. New full contract evaluations remain required in section 8.

## 6. README and historical report clarity

- [x] 6.1 Correct `$API` to the host root, add exact `$WEB`/`$API`/`$KEY` commands and account/organizer URLs; `scripts/up.sh` succeeded and the documented authenticated GET returned HTTP 200 in the Docker harness.
- [x] 6.2 Add the delivery-rules checklist and explain stack rationale, PostgreSQL R07 lock/count/insert and evidence, asynchronous gateway/outbox/reconciliation/ETA/acks_late, evaluator isolation, Gunicorn's one-worker default, and local DEBUG/HTTPS coupling. Verified against Compose, settings, entrypoint, ticketing/payment code, architecture and AGENTS instructions.
- [x] 6.3 Replaced the PR list with implementation and follow-up columns, identified Wave 3 PRs #1/#3 as parallel, and listed each feature's spec/design/tasks/contract/reports paths. Cross-checked the feature PRs with GitHub and `project-state.json`; added PR #15 for the current API/documentation correction.
- [ ] 6.4 Clarify F04/F05/F06 report chronology through new later independent reports (never edit prior reports); verify each new report is unique, PASS, path-valid and committed after the older BLOCKED attempts.

## 7. Integrated automated verification

- [x] 7.1 After code/documentation integration, `bash scripts/gates.sh` via Git Bash + Docker passed Ruff, formatting, report-immutability checks, and 102 PostgreSQL-backed tests (including concurrency).
- [x] 7.2 `openspec validate --all --strict`: 9 passed; `git diff --check`: passed; the full Docker gate included `test_project_state_matches_declared_schema_shape` and passed. No validation issues remain.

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
