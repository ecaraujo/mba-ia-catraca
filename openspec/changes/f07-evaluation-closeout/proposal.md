# Proposal

## Why

The integrated audit found that F07's tracking marked its end-to-end task complete without a recorded full 1–18 clean-clone run, while `project-state.json` points to a stale F07 report and disagrees with F01's own host limitation. These gaps prevent a truthful final approval even though the current container gates and two required R07 concurrency rounds pass.

## What Changes

- Complete and preserve evidence for the entire evaluator flow from a clean clone of the integrated `main` commit.
- Reconcile F01–F07 report paths, evaluated commits, verdicts and state from actual evidence; never infer approval from task checkboxes.
- Re-run F01's clean-clone harness contract on a supported Linux/macOS host, or keep its real blocker and dependent project status open if that environment is unavailable.
- Run a fresh independent F07 evaluation after the evidence is ready; commit its new report before the separate read-only post-commit C11 reconciliation.
- Keep every prior report immutable and leave F07 `in_progress` after any failed item.

The original brief and its acceptance criteria remain authoritative and unchanged.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a process/evidence closeout; it does not change observable product behavior or the acceptance contract.

## Impact

The change affects evaluator procedure and evidence in `docs/features/*/reports/`, reconciliation of `docs/project-state.json`, and the F07 closeout tasks. No product routes, response shapes, business rules, or runtime dependencies change. A supported Linux/macOS runner is required for the outstanding F01 host-specific verification.
