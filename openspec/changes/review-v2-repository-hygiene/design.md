# Design

## Context

See `proposal.md` for the review findings. The repository currently tracks `.worktrees/` in `.gitignore`, but does not ignore evaluator clones; Ruff has no `extend-exclude`. The README already documents Compose isolation for concurrent worktrees, while `AGENTS.md` does not prescribe evaluator cleanup. The README also contains an empty `Decisões técnicas` heading immediately before a combined decisions/delivery section.

## Goals / Non-Goals

**Goals:** Keep disposable evaluator files out of normal lint/status results and make required agent, README, and Claude Code instructions explicit.

**Non-Goals:** Delete existing evaluator clones or stop Docker projects; change application code or worker count; run the optional storefront formatting or worker-concurrency changes; alter evaluation reports or project state.

## Decisions

- Add `.eval-*/` to `.gitignore` and add `.eval-*` plus `.worktrees` to Ruff's `extend-exclude`. This protects Git status and lint discovery independently; it does not hide tracked source files.
- Extend the independent-evaluator role in `AGENTS.md` with isolation and teardown instructions. This is the durable operational rule for future evaluator runs.
- Split the README heading into `Decisões` and `Regras de entrega`, preserving the existing technical rationale and adding the exact brief delivery requirements and report immutability rule.
- Add the requested concise `CLAUDE.md` pointer and list it alongside `AGENTS.md` in the README artifact map.
- Leave local residue cleanup pending explicit owner approval. For repository verification, prove ignore behavior with Git's check-ignore and inspect Ruff's effective exclusions; run gates only if the local environment supports the Docker harness.

## Risks / Trade-offs

- [Ignoring `.eval-*` could conceal a deliberately named local directory] → Keep the pattern narrow and the files untracked evaluator outputs; tracked files remain visible to Git.
- [The host may not provide Git Bash/Docker access] → Run available static checks and report any harness verification that cannot be performed; do not claim Linux/macOS validation without executing it.
