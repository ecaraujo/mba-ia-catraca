# Tasks

## 1. Supported-host harness evidence

- [x] 1.1 Add an Ubuntu CI lifecycle job that uses the public `up.sh`, verifies web health and seed, runs `gates.sh`, performs down/re-up and proves teardown; verify workflow syntax and local OpenSpec validation.
- [x] 1.2 Run the lifecycle job on the candidate branch/PR and preserve its actual logs; confirm Docker services, migrations, seed, all gates, re-up, port release and zero remaining project containers. Evidence: [Ubuntu lifecycle run 46983907761](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/46983907761) and [container gates run 46983907554](https://github.com/ecaraujo/mba-ia-catraca/actions/runs/46983907554); both completed successfully on commit `17e19155d4dc932cc0a5108ab2e8af1f8ab9b231`. Logs show Ubuntu 26.04, clean checkout, public `up.sh`, healthy db/redis/web/worker/beat, health `{"status":"ok"}`, idempotent seed, Ruff/formatted checks, 96 passing tests, down/re-up and cleanup. GitHub retains the job logs at those run links.
- [ ] 1.3 Have an independent evaluator check F01-C01–C08 against the Linux runner and a clean clone, create a new F01 report, and update only F01's state from the observed result; verify report path and commit ancestry.

## 2. Integrated acceptance flow

- [x] 2.1 Start a clean clone of the candidate commit using the README commands and execute evaluator steps 1–18 with default gateway timings; record exact UI/API observations, status transitions, dashboard values, timestamps and redacted evidence in a new report artifact, including failed or pending criteria.
- [x] 2.2 Re-run the two required PostgreSQL HTTP concurrency rounds and `scripts/gates.sh` on that same clean candidate; require 5×202 plus 25×409 `sold_out` in each round and preserve command output.

## 3. Independent F07 evaluation

- [ ] 3.1 Confirm the pre-verdict C11 audit finds F01–F06 latest reports PASS, report paths valid and commits integrated; if any prerequisite fails, keep F07 open and hand off the specific blocker.
- [ ] 3.2 Have a fresh independent evaluator run F07-C01–C12 against the integrated candidate and exact contract; create a new immutable report with evidence for every item, without editing implementation or state.

## 4. State and post-commit reconciliation

- [ ] 4.1 After the F07 report commit, update `docs/project-state.json` to the actual latest report/commit/result for every feature; set F07 to `approved` only if its report is PASS and all required integration gates pass, otherwise retain `in_progress` with accurate blockers.
- [ ] 4.2 Run a separate read-only C11 reconciliation after the report and state commits; verify F01–F07 latest reports, passing verdicts, paths, ancestry to `main`, report immutability gate and state coherence, then preserve reconciliation evidence separately.
