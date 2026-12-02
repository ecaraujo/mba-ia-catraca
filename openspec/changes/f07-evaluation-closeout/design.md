# Design

## Context

See `proposal.md` for the audit findings. Product code and public contracts passed the current local gates, but acceptance closeout still needs evidence tied to a clean integrated commit. The available host is Windows, so it cannot prove the F01 Linux/macOS host prerequisite. Existing evaluation reports are immutable; new evidence must use new report files.

## Goals / Non-Goals

**Goals:**
- Produce reproducible F01 harness evidence on a native supported runner.
- Exercise the complete evaluator flow against a clean clone of the integrated application commit.
- Make the F07 independent report, project state and post-commit reconciliation agree with observed results.

**Non-Goals:**
- Change the founder brief, acceptance criteria, API, business rules, product behavior or feature dependencies.
- Turn an unavailable environment or unexecuted step into a passing result.
- Edit or replace any historical evaluation report.

## Decisions

1. **Use an Ubuntu CI runner for the host-specific F01 check.** Add a push/PR workflow that checks out a clean revision, creates the documented local environment file, runs the public `up.sh`, verifies health and seed, runs `gates.sh`, exercises down/re-up, and confirms teardown. This provides native Linux evidence; the existing Windows Docker Desktop result remains supplemental.
2. **Keep the full 1–18 evaluator flow as a separate clean-clone run.** Run it after the exact candidate commit is integrated, preserve requests, UI observations, timing and resulting metric values, and redact all credentials and full card numbers. The flow is broader than CI unit/integration gates and must not be inferred from them.
3. **Use a fresh independent evaluator for F07.** The evaluator receives the candidate commit and exact F07 contract, produces a new report, and does not edit code or state. Any failed item remains FAIL and triggers another new report after correction.
4. **Reconcile state only from persisted evidence.** After the report commit, the integrator updates `project-state.json` with the actual report path, commit and result. A separate read-only C11 pass then checks all seven latest reports, report immutability, commit ancestry, and state consistency. F07 stays `in_progress` until that reconciliation passes.
5. **Do not rewrite old reports.** CI and reconciliation evidence are appended as new evidence artifacts; each report is frozen by its creating commit and the existing immutability gate is run on the relevant range.

## Risks / Trade-offs

- [CI runner may lack Docker Compose or fail to bind the documented port] → use GitHub-hosted Ubuntu with Docker preinstalled, a unique Compose project name, and an ephemeral port; always tear down in a job-level cleanup step.
- [The full flow is long and depends on payment delays] → record timestamps and use the brief's real default delays; do not substitute accelerated tests for acceptance evidence.
- [A report can pass while state remains stale] → keep report creation, state update and read-only reconciliation as explicit sequential tasks and verify each commit range.

## Migration Plan

No application/database migration is needed. Land the Linux harness workflow, obtain its passing run, execute the clean-clone evaluator flow, then request the independent F07 report. Commit the report before updating project state; run the post-commit reconciliation and immutability gate after the state update. If any step fails, retain F07 as `in_progress`, address the cause in a new commit and create a new evaluation report.
