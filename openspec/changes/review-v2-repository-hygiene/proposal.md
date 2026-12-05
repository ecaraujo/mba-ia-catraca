# Proposal

## Why

The independent v2 review found that local evaluator workspaces can pollute Ruff checks and occupy the default port, while the README still has an empty heading and omits explicit delivery rules. Adding the missing Claude entry point and repository safeguards closes those documented harness gaps without changing evaluated product behavior.

## What Changes

- Ignore evaluator clone directories and exclude them, along with `.worktrees`, from Ruff discovery.
- Document that evaluators use isolated clones/worktrees, Compose project names and ports, and tear down their own project.
- Restructure the README's decision and delivery sections and include the required PR and immutable-report rules.
- Add a root `CLAUDE.md` that directs Claude Code to `AGENTS.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is repository tooling and documentation only; no product behavior changes.

## Impact

Affected files: `.gitignore`, `pyproject.toml`, `AGENTS.md`, `README.md`, and new `CLAUDE.md`. Existing evaluator reports, application code, runtime configuration, and project state remain untouched. Local cleanup of untracked clones and Docker resources is excluded pending owner confirmation and exact resource identification.
