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

## Pull requests integrados

- F02 — [PR #4](https://github.com/ecaraujo/mba-ia-catraca/pull/4).
- F04 — [PR #2](https://github.com/ecaraujo/mba-ia-catraca/pull/2).
- F05 — [PR #1](https://github.com/ecaraujo/mba-ia-catraca/pull/1).
- F06 — [PR #3](https://github.com/ecaraujo/mba-ia-catraca/pull/3).
- F07 — [PR #5](https://github.com/ecaraujo/mba-ia-catraca/pull/5).

F01 foi desenvolvida inicialmente na `main` e F03 não tem PR dedicado encontrado. Portanto, os links acima documentam PRs reais, mas **não comprovam a implementação paralela da wave 1** exigida pelo brief. Não use esta lista como evidência de sobreposição.

## Decisões técnicas

Stack aprovada: Python 3.13, Django 5.2 LTS, Django REST Framework, Django Templates/Bootstrap, PostgreSQL, Celery/Redis, Gunicorn, pytest, Playwright e Ruff. Versões Python estão travadas em `pyproject.toml`/`uv.lock`; imagens Docker são versionadas em `compose.yaml`/`Dockerfile`.

Decisões e limites estão em `docs/architecture/contracts.md`, `docs/architecture/adr/` e `AGENTS.md`. R07 usa PostgreSQL e bloqueio transacional do evento; pagamentos simulados assíncronos usam Celery/Redis e registros persistidos para recuperação; avaliações são feitas por avaliador independente e geram relatórios novos. Consulte `docs/features/<feature>/integration.md` para os detalhes específicos de cada feature.
