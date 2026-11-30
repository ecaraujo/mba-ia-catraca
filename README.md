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
- Relatórios: `docs/features/<feature>/reports/`; ainda não existem relatórios de avaliação independente. F01 aguarda handoff e avaliação em contexto separado. O CI rejeita edição ou remoção de relatórios já existentes; cada avaliação deve criar um arquivo novo.
- PRs da wave paralela: serão vinculados aqui após existirem PRs reais e mergeados. Não há links de PR nesta etapa.

## Decisões técnicas

Stack aprovada: Python 3.13, Django 5.2 LTS, Django REST Framework, Django Templates/Bootstrap, PostgreSQL, Celery/Redis, Gunicorn, pytest, Playwright e Ruff. Versões Python estão travadas em `pyproject.toml`/`uv.lock`; imagens Docker são versionadas em `compose.yaml`/`Dockerfile`.

Contratos e decisões de R07, pagamentos assíncronos e avaliação independente estão em `docs/architecture/contracts.md`, `docs/architecture/adr/` e `AGENTS.md`. Nesta primeira feature, eles são o plano de implementação: o caso de compra e gateway ainda serão entregues por F04/F05, e cada feature só será aprovada por avaliador em contexto separado do implementador.
