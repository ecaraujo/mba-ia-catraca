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
- [x] 6.3 Replaced the PR list with implementation and follow-up columns, identified Wave 3 PRs #1/#3 as parallel, and listed each feature's spec/design/tasks/contract/reports paths. Cross-checked GitHub and `project-state.json`; table includes evaluation PRs #16–#21, #23 and #25–#28 and preserves report chronology for F01, F05 and F07.
- [x] 6.4 Clarify F04/F05/F06 report chronology through later independent reports (never edit prior reports); F04/F06 PASS reports are integrated (#21/#19). F05's initial FAIL remains preserved by #20 and the fresh PASS re-evaluation is integrated by #23.

## 7. Integrated automated verification

- [x] 7.1 After code/documentation integration, `bash scripts/gates.sh` via Git Bash + Docker passed Ruff, formatting, report-immutability checks, and 102 PostgreSQL-backed tests (including concurrency).
- [x] 7.2 `openspec validate --all --strict`: 9 passed; `git diff --check`: passed; the full Docker gate included `test_project_state_matches_declared_schema_shape` and passed. No validation issues remain.

## 8. Independent feature evaluations

- [x] 8.1 Fresh independent evaluator assessed F01 on `160925c4046bd068eebb79068b860b7ecd56283f`; new PASS 8/8 report is integrated by PR #17. Report metadata/path and evaluated-commit ancestry verified.
- [x] 8.2 Fresh independent evaluators assessed F02/F03 on `160925c4046bd068eebb79068b860b7ecd56283f`; new PASS reports (8/8 each) are integrated by PRs #18/#16. Report metadata/paths and evaluated-commit ancestry verified.
- [x] 8.3 F04 and F06 have new independent PASS reports integrated by #21/#19, including two PostgreSQL R07 rounds and all API routes/validation order. F05's first report (#20) remains immutable as FAIL; a fresh independent re-evaluation PASS is integrated by #23.
- [x] 8.4 Fresh independent evaluator assessed F07 on `e1eb1c1cf12ea3a02b1f68cb7dbffb0719c6cd63`; PASS 12/12 integrated by PR #30. C10 full clean-clone flow (102 tests, two exact R07 rounds, down/re-up/seed) and C12 chronology passed; C11 pre-verdict F01–F06 passed. Prior C11 FAIL #26 remains immutable.
- [x] 8.5 Fresh independent evaluator reassessed F01 against Ubuntu Actions evidence on `cb4d4850e31ffd0a78d64de2ab138670a4669f9b`; PASS 8/8 integrated by PR #28, with prior FAIL #25 preserved.

## 9. Project state and post-commit reconciliation

- [x] 9.1 State points to newest integrated reports: F01–F07 have their latest PASS reports (#28/#18/#16/#21/#23/#19/#30), all prior FAIL reports remain preserved, and all seven state entries are `completed`. The final clean-clone flow (steps 1–17), Docker gates, restart/seed/login, and prior post-commit C11 evidence passed; the separate post-completion C11 reconciliation and step 18 remain pending.
- [x] 9.2 Performed the separate read-only post-completion C11 reconciliation of all seven features, report chronology/immutability, state coherence, and PR integration. Evidence is outside `reports/` at `docs/reconciliations/2026-12-04-final-main-c11.md`; PR #34 merged it, and its presence in `main` was verified at `d7a551b0c09670e4be63397ebb6a92b5b699c30a`.
- [x] 9.3 Reconcile the F01 contract status with the Ubuntu evaluation and project state; preserve C08 FAIL #25, make the state reflect F01 `in_progress`, obtain independent PASS #28, then update state and contract status to `approved`.

## 10. Final evaluator flow

- [x] 10.1 From a clean clone, evaluator steps 1–17 passed against `2e291c13e757b54e34e54e8d99a8694753ccbbf1`: two new capacity-5 PostgreSQL API stress rounds each returned exactly 5 HTTP 202 plus 25 HTTP 409; gates passed (102 tests); down/re-up, repeated seed, three seed logins, and final teardown passed. Step 18 and post-completion C11 passed read-only against `e79a651c9ecd147096bb820a94eb018970f5a199`; evidence was integrated in PR #34 and verified in `main` at `d7a551b0c09670e4be63397ebb6a92b5b699c30a`.
