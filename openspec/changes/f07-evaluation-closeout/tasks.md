# Tasks

## 1. Supported-host harness evidence

- [x] 1.1 Add an Ubuntu CI lifecycle job that uses the public `up.sh`, verifies web health and seed, runs `gates.sh`, performs down/re-up and proves teardown; verify workflow syntax and local OpenSpec validation.
- [x] 1.2 Run the lifecycle job on the candidate branch/PR and preserve its actual logs; confirm Docker services, migrations, seed, all gates, re-up, port release and zero remaining project containers. Evidence: [Ubuntu lifecycle run 46983907761](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/46983907761) and [container gates run 46983907554](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/46983907554) on `17e1915`; [Ubuntu lifecycle run 47113427396](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/47113427396) and [container gates run 47113427421](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/47113427421) on `63a52b3`; and [Ubuntu lifecycle run 47115349481](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/47115349481) / [container gates run 47115349646](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/47115349646) on `6446c38`, which verified seed authentication, active key, controlled Ruff failure exit 1, then 96 valid tests. Finally, [Ubuntu lifecycle run 47116577258](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/47116577258) and [container gates run 47116577248](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/47116577248) on `361464e` passed, including report immutability over `6446c38…361464e`. All GitHub Actions job logs are retained at these links.
- [x] 1.3 An independent evaluator checked F01-C01–C08 against the Linux runner and clean-clone workflow logs and created the corrected report `docs/features/F01-foundation/reports/2026-12-03-17e1915-independent-corrected.md` (the earlier draft is preserved and marked superseded). Result: 5 PASS, 3 FAIL (C02, C04, C08). Updated only F01's state to `in_progress` / `FAIL` with the observed blockers; verify report path and evaluated-commit ancestry after commit.
- [x] 1.4 Closed F01 evidence gaps in the Ubuntu lifecycle workflow: C02 verified three account logins and active local partner key; C04 produced a controlled Ruff F401 failure with exit 1 then reran valid gates; C08 passed report immutability over `6446c38…361464e`. A fresh independent evaluation passed F01-C01–C08 (8/8) at `docs/features/F01-foundation/reports/2026-12-03-6446c38-independent.md`; F01 state now records PASS while remaining `in_progress` pending main integration.

## 2. Integrated acceptance flow

- [x] 2.1 Start a clean clone of the candidate commit using the README commands and execute evaluator steps 1–18 with default gateway timings; record exact UI/API observations, status transitions, dashboard values, timestamps and redacted evidence in a new report artifact, including failed or pending criteria.
- [x] 2.2 Re-run the two required PostgreSQL HTTP concurrency rounds and `scripts/gates.sh` on that same clean candidate; require 5×202 plus 25×409 `sold_out` in each round and preserve command output.

## 3. Independent F07 evaluation

- [x] 3.1 Perform the pre-verdict C11 audit against current `origin/main`. F02–F06 latest reports are PASS, paths exist in main, and evaluated commits are ancestors of main. Current `origin/main` still has F01 `in_progress` with the prior host blocker; this candidate has a newer independent F01 PASS 8/8, but commit `6446c38` and its report are not integrated. C11 prerequisite therefore fails on integration: keep F07 open and hand off the PR/integration blocker; do not start F07 evaluation.
- [ ] 3.2 Have a fresh independent evaluator run F07-C01–C12 against the integrated candidate and exact contract; create a new immutable report with evidence for every item, without editing implementation or state.

## 4. State and post-commit reconciliation

- [ ] 4.1 After the F07 report commit, update `docs/project-state.json` to the actual latest report/commit/result for every feature; set F07 to `approved` only if its report is PASS and all required integration gates pass, otherwise retain `in_progress` with accurate blockers.
- [ ] 4.2 Run a separate read-only C11 reconciliation after the report and state commits; verify F01–F07 latest reports, passing verdicts, paths, ancestry to `main`, report immutability gate and state coherence, then preserve reconciliation evidence separately.
