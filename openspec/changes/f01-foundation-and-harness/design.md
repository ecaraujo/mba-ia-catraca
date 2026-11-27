# Design

## Context

The repository has only the PRD source brief and OpenSpec configuration. The evaluator provides Docker, Git and Node.js on Linux/macOS; all other runtime and test tools must run in containers.

## Goals / Non-Goals

**Goals:** establish reproducible commands, shared contracts, and a minimal modular-monolith foundation before feature branches diverge.

**Non-Goals:** implement business features, deploy remotely, or create a production payment integration.

## Decisions

- Use Python 3.13 and Django 5.2 LTS with Django REST Framework, Django Templates and Bootstrap. Django 5.2 LTS is preferred over the newest feature release for a small MVP's support horizon; pin exact patches after the container compatibility gate. DRF is limited to the fixed partner API; server-rendered templates cover the human workflows.
- Use PostgreSQL as the only application/test database. Use integer cents for money, explicit state fields, database constraints, and `transaction.atomic` for business boundaries.
- Use Celery and Redis only for delayed/async simulated gateway work and cancellation follow-up. A durable payment outbox or equivalent transactionally persisted dispatch record is required so a task is not lost between database commit and queue publication; reconciliation recovers stranded work. F01 specifies the seam, F05 owns payment behavior.
- Use Gunicorn for the web process; pytest and Playwright run in containers. Ruff provides lint/format gates. Docker Compose defines health checks, dependency readiness, isolated test services, and named project resources.
- Define shared model/service contracts in this feature before parallel work: custom user model from initial migration; `Event` and `Ticket` identifiers; event/ticket status enums; `price_cents`; purchase request/result; payment command/result; cancellation invariant; and module ownership. Feature implementations remain separate Django apps in one deployment and one database.
- Use an idempotent management command for seed data. `up.sh` waits for PostgreSQL/Redis, migrates, seeds, and starts the app; `down.sh` removes all resources created for the project; `gates.sh` returns nonzero on the first or aggregated failure.
- Pin all Python and Node tooling versions in lock/manifests and image tags. CI invokes the same container gates as local evaluation.

## Risks / Trade-offs

- [Celery publication can be lost after a database commit] -> persist dispatch intent transactionally and reconcile pending intents; `on_commit` alone is not a durability guarantee.
- [Shared model changes create branch conflicts] -> freeze ownership and fields here; parallel branches may consume but not redefine contracts.
- [Django/DRF/Celery release compatibility changes] -> lock tested versions and validate the full compose stack before feature waves.
- [Docker cleanup can affect unrelated projects] -> use a fixed Compose project name and remove only resources scoped to that project.

## Migration Plan

Greenfield foundation: create the project skeleton and initial migration, then run clean-clone up/down/gates checks. No user data migration or rollback is needed before the first release.

## Open Questions

Exact patch versions and container image tags remain to be locked in the implementation after compatibility verification; this does not change the contracts or feature boundaries.
