# Catraca MVP

## Como rodar

Pré-requisitos: Linux/macOS, Docker Engine/Desktop com Compose, Git e Bash. Python, PostgreSQL, Redis, browser e dependências rodam nos containers.

```sh
bash scripts/up.sh
bash scripts/gates.sh
bash scripts/down.sh
```

`up.sh` copia `.env.example` para `.env` se necessário, constrói imagens, sobe os serviços, espera health checks, aplica migrations e executa seed. `down.sh` para os serviços e libera as portas; volumes nomeados ficam preservados para que a seed continue válida ao subir de novo. `gates.sh` executa Ruff e pytest em container.

Para worktrees simultâneos, cada caminho recebe por padrão um nome Compose isolado baseado no caminho absoluto. Se necessário, defina `COMPOSE_PROJECT_NAME` e `WEB_PORT` distintos antes de executar os scripts.

## Endereços

- Web: `http://localhost:8000` (ou a porta configurada por `WEB_PORT`).
- API parceira F06: `http://localhost:8000/api/partner` (`GET /events`, `POST /events/{eventId}/purchases`, `GET /tickets/{ticketId}`); contrato e exemplos fixos estão em `docs/enunciado.md` e `docs/architecture/contracts.md`.
- Health: `http://localhost:8000/health/`.

## Credenciais locais da seed

Essas credenciais são fictícias e somente para ambiente local. A seed reaplica os valores ao subir.

| Papel | E-mail | Senha |
|---|---|---|
| Organizador A | `organizador.a@example.test` | `organizador-a-local` |
| Organizador B | `organizador.b@example.test` | `organizador-b-local` |
| Participante | `participante@example.test` | `participante-local` |

Chave local da API parceira: `catraca-partner-local-key` (`X-Api-Key`).

## Mapa de artefatos

- Brief: `docs/enunciado.md`.
- PRD: `docs/PRD.md`; rastreabilidade: `docs/traceability.md`.
- Contratos compartilhados: `docs/architecture/contracts.md`; arquitetura/ADRs/diagramas: `docs/architecture/`.
- Estado: `docs/project-state.json` (schema: `docs/project-state.schema.json`); instruções de agentes: `AGENTS.md`.
- Features: `openspec/changes/<change-id>/` contém proposal, design, spec e plano `tasks.md`.
- Contratos de avaliação: `docs/features/<feature>/acceptance-contract.md`.
- Relatórios independentes: `docs/features/<feature>/reports/`. Os relatórios registram o commit que avaliaram e não devem ser alterados; correções geram um arquivo novo. Os resultados são específicos aos commits informados e não substituem a validação final na `main`.

## Pull requests integrados existentes

- F02 — [PR #4](https://github.com/ecaraujo/mba-ia-catraca/pull/4).
- F04 — [PR #2](https://github.com/ecaraujo/mba-ia-catraca/pull/2).
- F05 — [PR #1](https://github.com/ecaraujo/mba-ia-catraca/pull/1).
- F06 — [PR #3](https://github.com/ecaraujo/mba-ia-catraca/pull/3).
- F07 — [PR #5](https://github.com/ecaraujo/mba-ia-catraca/pull/5).

## Evidência de desenvolvimento paralelo da Wave 1 (sem PR dedicado para F03)

A validação do histórico Git local encontrou F02 e F03 em branches e worktrees separados, criados do mesmo commit `e57d3fe` em `2026-11-27T19:43:13-03:00` (reflog local). Ambas avançaram para o baseline compartilhado `7720af8` antes da implementação.

- F02: commit de implementação [`0571d75`](https://github.com/ecaraujo/mba-ia-catraca/commit/0571d7542ebc9cc1005773adf06e37456aabd573), `2026-11-27T19:59:09-03:00`, parent `7720af8`.
- F03: commit de implementação [`70faf93`](https://github.com/ecaraujo/mba-ia-catraca/commit/70faf93978eb72bae463785248a933f135148f3a), `2026-11-27T19:59:34-03:00`, parent `7720af8`.
- Integração de F02 no worktree F03: commit [`78549b0`](https://github.com/ecaraujo/mba-ia-catraca/commit/78549b0fdf69b42d769f8460d276c30d00347205), `2026-11-27T20:00:15-03:00`, com os commits de F02 e F03 na ancestralidade.
- Validação de integração F03: commit [`2f9ba94`](https://github.com/ecaraujo/mba-ia-catraca/commit/2f9ba94f8a6cec52105c08042fc9638d2e233a13), `2026-11-27T20:02:29-03:00`.

Os dois commits de implementação são ramos irmãos do mesmo baseline; os worktrees existiram simultaneamente e a integração de F03 incorporou F02. Isso comprova atividade de implementação paralela sem usar PR como evidência. **Não comprova integração por PR**: não há PR dedicado de F03. O enunciado original exige que a wave paralela seja integrada por PRs; essa parte permanece explicitamente não atendida nesta validação sem PRs.

## Decisões técnicas

Stack aprovada: Python 3.13, Django 5.2 LTS, Django REST Framework, Django Templates/Bootstrap, PostgreSQL, Celery/Redis, Gunicorn, pytest, Playwright e Ruff. Versões Python estão travadas em `pyproject.toml`/`uv.lock`; imagens Docker são versionadas em `compose.yaml`/`Dockerfile`.

Decisões e limites estão em `docs/architecture/contracts.md`, `docs/architecture/adr/` e `AGENTS.md`. R07 usa PostgreSQL e bloqueio transacional do evento; pagamentos simulados assíncronos usam Celery/Redis e registros persistidos para recuperação; avaliações são feitas por avaliador independente e geram relatórios novos. Consulte `docs/features/<feature>/integration.md` para os detalhes específicos de cada feature.
