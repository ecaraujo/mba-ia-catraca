# Tasks

## 1. Shared baseline

- [x] 1.1 Create Django project, modular app layout, custom user model and locked Python dependencies; verify image builds with `docker compose build`.
- [x] 1.2 Define shared event, ticket, actor, purchase, payment, cancellation, state and money contracts in architecture docs; verify every consuming feature references the same contract.

## 2. Harness

- [x] 2.1 Add Compose services, health checks, isolated test settings and scoped volumes; verify `scripts/up.sh` reaches healthy web, PostgreSQL, Redis and worker services from a clean clone.
- [x] 2.2 Add migrations and idempotent organizer/participant/partner-key seed; verify two consecutive seed runs preserve usable accounts without duplicates.
- [x] 2.3 Add up/down/gates scripts and README command map; verify down releases project ports and gates return nonzero when a check is deliberately made to fail.

## 3. Agent workflow

- [x] 3.1 Add root AGENTS.md with role boundaries, feature map, contracts and independent-evaluation procedure; verify a fresh agent can locate the assigned feature artifacts and commands.
- [x] 3.2 Add CI workflow invoking the same container gates; verify the workflow definition and local gate command use equivalent steps.
- [x] 3.3 Maintain README delivery map with runnable commands, addresses, fake seed credentials, decisions, artifacts and real parallel PR links; verify every required section against the brief before delivery. README identifies Wave 3 (F05/F06) as the qualifying PR-integrated parallel wave and records commit timestamps from both merged PRs.
- [x] 3.4 Maintain project-state schema and immutable evaluation-report template; verify an unevaluated feature has null evidence fields and no fabricated approval.
