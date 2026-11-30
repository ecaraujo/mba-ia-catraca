# F07 independent evaluation — consolidated C01–C12

- Feature: F07 — Event Cancellation and Reporting.
- Evaluated commit: `fbb9babea5e2b281a638649f5b10daaf25e09641`, branch `feature/f07-cancellation-reporting`.
- Evaluation timestamp: 2026-11-30 10:10 America/Sao_Paulo (UTC−03:00).
- Evaluator: OpenAI Codex, GPT-6; independent subagent context separate from the implementer.
- Environment for functional evidence: Windows host / Docker Desktop Linux containers; Docker 29.2.0, API 1.53; app/test runtime Python 3.13.14; PostgreSQL 17.12-alpine. The real-worker C04 rerun used normal `config.settings.dev` services, not eager test settings.
- F07 contract SHA-1: `1e08570a47ec834a470b5b07a5d53983d9a4606c` (`git hash-object docs/features/F07-cancellation-reporting/acceptance-contract.md`).
- This is a new consolidation report. No earlier report or project state was modified in this turn.

## Consolidated criterion results

### C01–C09 — functional criteria

| Item | Result | Evidence source |
|---|---|---|
| C01 | PASS | `2026-11-30-fbb9babe-independent-c01-c09-elevated.md`: targeted PostgreSQL/Django request-client test asserts storefront and partner listing removal and exact API 404 purchase response. |
| C02 | PASS | Same report: service-level repeat cancel/edit/publish/foreign-owner assertions and request-client denial for a different organizer. |
| C03 | PASS | Same report: PostgreSQL-backed cancellation test asserts pending→cancelled, confirmed→refunded, and measured elapsed time `<=10s`. |
| C04 | PASS | `2026-11-30-fbb9babe-independent-c04-worker.md`: a live, non-eager worker processed a final-0003 attempt after authenticated HTTP cancellation; the worker returned `ignored`; subsequent partner API lookup still showed `cancelled`, while the previously confirmed control ticket was `refunded`. |
| C05 | PASS | Elevated report: persisted cancelled availability is zero and partner purchase returns exact `404 event_not_available`; storefront/listing assertions also pass. |
| C06 | PASS | Elevated report: exact PostgreSQL-backed panel aggregate fixture and cross-channel assertions; management panel rendering is covered. |
| C07 | PASS | Elevated report: snapshot price, status, check-in, pending, and refunded aggregate assertions; partner check-in then refund leaves the ticket checked-in but excludes it from confirmed/check-in/revenue counts. |
| C08 | PASS | Elevated report: partner purchase → check-in → cancellation → partner ticket lookup → dashboard assertions pass through Django request client and persisted PostgreSQL test state. |
| C09 | PASS | Elevated report: different organizer's direct management GET and cancellation POST return 404 and leave the event unchanged. |

For C01–C03 and C05–C09, the exact targeted command and result are recorded in the elevated source report:

```text
docker compose -p catraca-f07-eval-20261130 -f compose.yaml --env-file .env.example --profile test run --rm tests uv run pytest -q tests/test_cancellation_reporting.py
.........                                                                [100%]
9 passed in 1.83s
```

C04 has separate normal-runtime evidence: the purchase returned HTTP 202 at 13:05:28 UTC; owner cancellation returned HTTP 302 at 13:05:37 UTC (9 seconds later); worker log showed the task result `ignored` at 10:06:03.941 São Paulo time, about 35 seconds after purchase; partner API lookup at 13:06:30 UTC still returned `status: cancelled`; the control ticket returned `status: refunded`. The detailed commands, responses, and cleanup are in `2026-11-30-fbb9babe-independent-c04-worker.md`.

The first C01–C09 reports remain in the history and record earlier incomplete attempts. In particular, `2026-11-30-fbb9babe-independent-c01-c09.md` records the initial Docker engine denial; `2026-11-30-fbb9babe-independent.md` and `2026-11-30-fbb9babe-independent-rerun.md` record earlier blocked functional evidence. The later elevated run and live-worker run supersede those earlier results for C01–C09.

### C10 — Full cross-feature evaluator flow on clean `main`

**BLOCKED / NOT RUN; `main` is not an eligible evaluation target under the user's branch-preservation decision.** No full evaluator flow was run on `main` or represented as passing.

Current repository evidence:

```text
git rev-parse HEAD
fbb9babea5e2b281a638649f5b10daaf25e09641

git rev-parse main
8a8c557fbbc1a43cf214bc7286b521eb087d3da5

git merge-base main HEAD
7720af884ef6a67761d9e25786d70028eeb5198b

git merge-base --is-ancestor feature/f07-cancellation-reporting main
F07_NOT_ANCESTOR_OF_MAIN

git merge-base --is-ancestor main HEAD
MAIN_NOT_ANCESTOR_OF_F07
```

`git branch --contains fbb9babea5e2b281a638649f5b10daaf25e09641` listed only `feature/f07-cancellation-reporting`. The F07 change is not integrated into `main`; `main` was deliberately not treated as a clean, eligible clone target. Independently, OpenSpec task `openspec/changes/f07-cancellation-reporting/tasks.md` still has unchecked task 3.3: “Add end-to-end cancellation and panel tests/docs; verify full Fluxo do avaliador and `scripts/gates.sh` on main.” The targeted F07 test suite is not a substitute for the full evaluator flow.

### C11 — Latest PASS reports and project-state coherence for all features

**FAIL.** Current artifacts do not meet C11:

- `dir /s /b docs\features\F01-foundation` through `F06-partner-api` showed contracts/integration notes but no `reports` directory or evaluation report for F01–F06. Their `docs/project-state.json` entries have `latestEvaluationReport: null`, `latestEvaluationResult: null`, and no evaluated commit.
- F07 has five reports in its local `reports/` directory. C01–C09 and C04 evidence is now consolidated, but reports and project-state are uncommitted: `git status --short` showed `M docs/project-state.json` and `?? docs/features/F07-cancellation-reporting/reports/`.
- The current local `docs/project-state.json` records F07 as `in_progress`, points `latestEvaluationReport` to `2026-11-30-fbb9babe-independent-c01-c09-elevated.md`, and stores `latestEvaluationResult: "FAIL"`. It omits the later C04 worker report and this consolidation, so the pointer/result are stale relative to the new evidence. F01–F06 remain `implemented`/`in_progress` with null report fields.
- Report immutability cannot be demonstrated from Git history because the report files are untracked in this checkout. No claim is made that these reports are commit-protected or immutable after commit.

`git diff -- docs/project-state.json` shows the state file is locally modified relative to the evaluated commit. I inspected it but did not edit it.

### C12 — Real parallel-wave PRs and temporal overlap

**BLOCKED / NOT MET.**

- `git remote -v` returned no output; there is no configured remote from which to inspect actual GitHub PRs.
- The README “Mapa de artefatos” section says: “PRs da wave paralela: serão vinculados aqui após existirem PRs reais e mergeados. Não há links de PR nesta etapa.”
- `docs/project-state.json` lists `pullRequest: null` for all seven features. `git branch -avv` showed local branches only; the presence of local feature branches does not prove real PRs, merges, or temporal overlap.
- No PR IDs, merge commits, or GitHub commit dates were available to establish the required first-commit/last-commit overlap. No remote or PR evidence was invented.

## Source report inventory checked

`dir /s /b docs\features\F01-foundation` through `F06-partner-api` found no evaluator report files. The F07 report directory contains:

- `2026-11-30-fbb9babe-independent.md`
- `2026-11-30-fbb9babe-independent-rerun.md`
- `2026-11-30-fbb9babe-independent-c01-c09.md`
- `2026-11-30-fbb9babe-independent-c01-c09-elevated.md`
- `2026-11-30-fbb9babe-independent-c04-worker.md`

All were inspected. The reports are not all from the same evaluation stage; earlier blocked reports are preserved and the elevated/worker reports provide the later C01–C09 evidence.

## Overall verdict

**FAIL / INCOMPLETE for the full F07 contract.** C01–C09 pass on the evidence listed above. C10 is not run because `main` is not eligible under the branch-preservation decision and the F07 commit is not integrated there; C11 fails because F01–F06 lack independent PASS reports and the project-state/report pointers are stale and uncommitted; C12 is blocked/not met because no remote or real PR evidence exists. This report does not claim main integration, project completion, PR delivery, or a full clean-clone evaluator run.

No merge, commit, code edit, task edit, or project-state edit was performed.
