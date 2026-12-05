# AGENTS.md — Catraca

## Fonte e autoridade

- Leia `docs/enunciado.md` integralmente; é a fonte primária. Leia `docs/PRD.md`, `docs/traceability.md`, `docs/architecture/architecture.md` e a change/contract atribuídos.
- Não altere nem flexibilize o brief, as rotas, respostas, erros, ordem de validação, tempos do gateway, critérios ou fora de escopo.
- Dinheiro em integer cents/Decimal exato; nunca float. PostgreSQL real é obrigatório em testes transacionais e concorrência. Lock in-memory/SQLite não prova R07.
- Python e todas as dependências, migrations, seeds, linters e testes rodam em containers. Host do avaliador: Linux/macOS, Docker, Git e Node.js LTS.
- Sem cartão real, PAN persistido/logado, gateway real, deploy, app mobile, e-mail, notificações ou funcionalidades fora do brief.

## Features e mapa canônico

| Feature | OpenSpec change (proposal/design/spec/tasks) | Contrato independente |
|---|---|---|
| F01 Foundation and Harness | `openspec/changes/f01-foundation-and-harness/` | `docs/features/F01-foundation/acceptance-contract.md` |
| F02 Identity and Access | `openspec/changes/f02-identity-access/` | `docs/features/F02-identity-access/acceptance-contract.md` |
| F03 Event Management | `openspec/changes/f03-event-management/` | `docs/features/F03-event-management/acceptance-contract.md` |
| F04 Ticketing, Seat Allocation and Check-in | `openspec/changes/f04-ticketing-check-in/` | `docs/features/F04-ticketing-check-in/acceptance-contract.md` |
| F05 Asynchronous Payment Processing | `openspec/changes/f05-payment-processing/` | `docs/features/F05-payment-processing/acceptance-contract.md` |
| F06 Partner API | `openspec/changes/f06-partner-api/` | `docs/features/F06-partner-api/acceptance-contract.md` |
| F07 Event Cancellation and Reporting | `openspec/changes/f07-cancellation-reporting/` | `docs/features/F07-cancellation-reporting/acceptance-contract.md` |

PRD: `docs/PRD.md`; matrix: `docs/traceability.md`; architecture/ADRs: `docs/architecture/`; state: `docs/project-state.json`; report template: `docs/features/evaluation-report-template.md`; report history: `docs/features/<feature>/reports/`.

## Handoffs and roles

- **Architect/orchestrator:** owns PRD, contracts, wave order, state, handoffs, cross-feature gates and integration.
- **Spec writer:** changes specs/contracts only with explicit scope; maps every PRD criterion and R01–R13.
- **Implementer:** works only on assigned feature branch/worktree; reads upstream provides/consumes contracts; adds tests/docs with the feature; leaves evaluator reports to evaluator.
- **Independent evaluator:** new session/context (or genuinely fresh subagent); does not rely on implementer claims, executes exact contract, records actual evidence, does not repair code.
- **Integrator:** merges real PRs, resolves conflicts, runs cross-feature/regression suite on main and clone-clean flow.
- Independent evaluators clone or create worktrees outside the repository or under `.worktrees/`, use a unique `COMPOSE_PROJECT_NAME` and `WEB_PORT`, run `bash scripts/down.sh` when finished, and record the isolation and teardown in the evaluation report. Never reuse or tear down another evaluator's project.
- The implementer must never evaluate the same feature. Different personas in one continuing context do not qualify. If independent context/GitHub permissions are unavailable, record blocker and hand off; never fabricate PRs, evidence, reports or temporal overlap.

## Change workflow

1. Implement only after explicit approval to start. Use `openspec-apply-change <change-id>` (or the approved OpenSpec apply workflow) for one feature at a time; do not check off tasks before implementation and verification.
2. Follow dependencies/waves in `docs/PRD.md`. Before Wave 1 freeze F01 contracts; before Wave 3 freeze F04 purchase/payment/API boundaries.
3. Each feature gets a dedicated branch/worktree and PR. Parallel work means actual overlapping commits in separate branches, followed by real PR merges; use unique Compose project names/ports/volumes per worktree.
4. Do not mark `completed` until implementation, independent PASS report, PR integration, and applicable gates all exist.
5. Preserve each evaluator report after its creating commit. A correction produces a new report file; never overwrite a prior result.
6. For F07-C11, the independent evaluator first audits F01–F06 only; the F07 result currently being produced cannot be a prerequisite to itself. After the report is committed, the integrator updates project state and performs a separate read-only reconciliation of F01–F07, including the report-immutability gate. Keep F07 in_progress after FAIL; only set completed after the post-commit reconciliation and all other DoD conditions pass. Store reconciliation evidence separately from evaluator reports.

## Public environment commands

F01 establishes these public commands; verify them through the Docker harness before relying on them:

- `bash scripts/up.sh` — build/start, wait health, migrate and seed.
- `bash scripts/down.sh` — stop/remove only project resources and release project ports.
- `bash scripts/gates.sh` — lint and automated tests; nonzero on any failure.

Final evaluator command: `seq 30 | xargs -P 30 ...` as specified in `docs/enunciado.md`, twice on new capacity-5 events; API contract and full evaluator flow are in the brief. Run every Python/Playwright/PostgreSQL/Redis test through the container harness.

## Security and evidence

- Backend authorization on every read/write; deny by default, least privilege, no UI-only permission.
- Hash passwords and partner key; CSRF-protect browser mutations; secrets are environment-specific.
- Never write full PAN, passwords, API key or secret to logs, reports or commits. README may contain only the fake seed credentials and local partner key required by the brief.
- Reports require feature ID, timestamp, evaluated commit, tool/model, environment, contract version, item ID, exact command/action, expected and actual result, real evidence and per-item/final PASS/FAIL.
- CI checks the commit range and rejects modification or removal of an existing evaluation report; each evaluation creates a new report file.
- Never claim a command/test/PR/evaluation ran unless it actually did.
