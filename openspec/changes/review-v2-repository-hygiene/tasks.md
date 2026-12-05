# Tasks

## 1. Protect repository checks from evaluator workspaces

- [x] 1.1 Ignore `.eval-*/` and configure Ruff `extend-exclude` for `.eval-*` and `.worktrees`; verified with `git check-ignore .eval-f05-recheck/eval_setup.py` and Ruff in Docker (`All checks passed!`).
- [x] 1.2 Add evaluator isolation and teardown requirements to `AGENTS.md`; verified the rule specifies external/`.worktrees/` workspaces, unique `COMPOSE_PROJECT_NAME`/`WEB_PORT`, own-project `down.sh`, and recording teardown.

## 2. Complete required agent and delivery documentation

- [x] 2.1 Split README decisions from delivery rules, remove the empty heading, and include one-project/main-branch, visible merged wave PRs, and immutable-report rules; verified the README section structure and required delivery bullets by reading the rendered source.
- [x] 2.2 Add the requested root `CLAUDE.md` pointer and mention it in the README artifact map; verified `CLAUDE.md` links to the root `AGENTS.md` and the README artifact map names both.

## 3. Verify the change

- [x] 3.1 Run OpenSpec validation, `git diff --check`, and the Compose `tests` service (the host has no Bash); strict validation, diff check, Ruff/format checks, and all 102 PostgreSQL-backed tests passed. Confirmed no evaluation report, application code, or project-state file changed.
- [x] 3.2 Confirmed `.eval-*` directories are ignored with `git check-ignore`. The Linux/macOS host clean-clone flow could not be run from this Windows host; no local evaluator clone or unrelated Docker resource was deleted or stopped.
