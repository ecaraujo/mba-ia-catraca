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

- Vitrine: `http://localhost:8000/` (ou a porta configurada por `WEB_PORT`).
- Entrar: `http://localhost:8000/accounts/login/`.
- Criar conta de participante: `http://localhost:8000/accounts/register/`.
- Gestão do organizador: `http://localhost:8000/organizer/events/`.
- Health: `http://localhost:8000/health/`.

A raiz `$API` é o host da aplicação; os caminhos de cada rota são acrescentados a ela. Os comandos abaixo usam a chave fictícia local da seed:

```sh
WEB=http://localhost:8000
API=http://localhost:8000
KEY=catraca-partner-local-key
curl --fail-with-body -i -H "X-Api-Key: $KEY" "$API/api/partner/events"
```

Listagem: `GET $API/api/partner/events`; compra: `POST $API/api/partner/events/{eventId}/purchases`; consulta: `GET $API/api/partner/tickets/{ticketId}`. Status, campos, erros e exemplos obrigatórios estão em `docs/enunciado.md` e `docs/architecture/contracts.md`. Para testar a chamada autenticada, execute `bash scripts/up.sh` antes; ela deve retornar HTTP 200.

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
- Estado: `docs/project-state.json` (schema: `docs/project-state.schema.json`); instruções de agentes: `AGENTS.md` e [CLAUDE.md](CLAUDE.md).
- Features (cada diretório contém `proposal.md`, `design.md`, `specs/` e `tasks.md`):

| Feature | OpenSpec change | Contrato independente | Relatórios |
|---|---|---|---|
| F01 — Foundation and Harness | `openspec/changes/f01-foundation-and-harness/` | `docs/features/F01-foundation/acceptance-contract.md` | `docs/features/F01-foundation/reports/` |
| F02 — Identity and Access | `openspec/changes/f02-identity-access/` | `docs/features/F02-identity-access/acceptance-contract.md` | `docs/features/F02-identity-access/reports/` |
| F03 — Event Management | `openspec/changes/f03-event-management/` | `docs/features/F03-event-management/acceptance-contract.md` | `docs/features/F03-event-management/reports/` |
| F04 — Ticketing and Check-in | `openspec/changes/f04-ticketing-check-in/` | `docs/features/F04-ticketing-check-in/acceptance-contract.md` | `docs/features/F04-ticketing-check-in/reports/` |
| F05 — Payment Processing | `openspec/changes/f05-payment-processing/` | `docs/features/F05-payment-processing/acceptance-contract.md` | `docs/features/F05-payment-processing/reports/` |
| F06 — Partner API | `openspec/changes/f06-partner-api/` | `docs/features/F06-partner-api/acceptance-contract.md` | `docs/features/F06-partner-api/reports/` |
| F07 — Cancellation and Reporting | `openspec/changes/f07-cancellation-reporting/` | `docs/features/F07-cancellation-reporting/acceptance-contract.md` | `docs/features/F07-cancellation-reporting/reports/` |

Os relatórios registram o commit avaliado e não devem ser alterados; correções geram um arquivo novo. Os resultados são específicos aos commits informados e não substituem a validação final na `main`.

## Pull requests e evidência de integração

| Feature | PR de implementação | Correções / avaliação / integração |
|---|---|---|
| F01 | — (sem PR exclusivo; base/harness e closeout foram ajustados em PRs compartilhados) | [#6 estado do projeto](https://github.com/ecaraujo/mba-ia-catraca/pull/6), [#7 closeout e correções F07](https://github.com/ecaraujo/mba-ia-catraca/pull/7), [#8 estado F01](https://github.com/ecaraujo/mba-ia-catraca/pull/8), [#12 plano OpenSpec](https://github.com/ecaraujo/mba-ia-catraca/pull/12), [#17 avaliação inicial (Windows)](https://github.com/ecaraujo/mba-ia-catraca/pull/17), [#25 reavaliação Linux (FAIL C08, preservado)](https://github.com/ecaraujo/mba-ia-catraca/pull/25), [#28 reavaliação Linux (PASS)](https://github.com/ecaraujo/mba-ia-catraca/pull/28) |
| F02 | [#4](https://github.com/ecaraujo/mba-ia-catraca/pull/4) | [#13 navegação por papel](https://github.com/ecaraujo/mba-ia-catraca/pull/13), [#18 avaliação independente atual](https://github.com/ecaraujo/mba-ia-catraca/pull/18) |
| F03 | — (sem PR dedicado na Wave 1) | [#13 navegação e feedback de edição](https://github.com/ecaraujo/mba-ia-catraca/pull/13), [#16 avaliação independente atual](https://github.com/ecaraujo/mba-ia-catraca/pull/16) |
| F04 | [#2](https://github.com/ecaraujo/mba-ia-catraca/pull/2) | [#14 inventário e normalização do check-in](https://github.com/ecaraujo/mba-ia-catraca/pull/14), [#21 avaliação independente atual](https://github.com/ecaraujo/mba-ia-catraca/pull/21) |
| F05 | [#1](https://github.com/ecaraujo/mba-ia-catraca/pull/1) | [#20 avaliação independente inicial (FAIL, preservado)](https://github.com/ecaraujo/mba-ia-catraca/pull/20); [#23 reavaliação independente (PASS)](https://github.com/ecaraujo/mba-ia-catraca/pull/23) |
| F06 | [#3](https://github.com/ecaraujo/mba-ia-catraca/pull/3) | [#15 compatibilidade da API e rastreabilidade cross-feature](https://github.com/ecaraujo/mba-ia-catraca/pull/15), [#19 avaliação independente atual](https://github.com/ecaraujo/mba-ia-catraca/pull/19) |
| F07 | [#5](https://github.com/ecaraujo/mba-ia-catraca/pull/5) | [#7 correções/closeout](https://github.com/ecaraujo/mba-ia-catraca/pull/7), [#9 relatório de avaliação](https://github.com/ecaraujo/mba-ia-catraca/pull/9), [#10 estado](https://github.com/ecaraujo/mba-ia-catraca/pull/10), [#11 reconciliação C11](https://github.com/ecaraujo/mba-ia-catraca/pull/11), [#26 reavaliação independente (FAIL C11, preservado)](https://github.com/ecaraujo/mba-ia-catraca/pull/26), [#30 reavaliação independente (PASS)](https://github.com/ecaraujo/mba-ia-catraca/pull/30), [#33 estado completed e fluxo integrado final](https://github.com/ecaraujo/mba-ia-catraca/pull/33), [#34 reconciliação final C11](https://github.com/ecaraujo/mba-ia-catraca/pull/34), [#35 fechamento OpenSpec](https://github.com/ecaraujo/mba-ia-catraca/pull/35) |

Os PRs [#1 F05](https://github.com/ecaraujo/mba-ia-catraca/pull/1) e [#3 F06](https://github.com/ecaraujo/mba-ia-catraca/pull/3) foram a Wave 3 paralela. Os primeiros commits de ambos antecedem os últimos commits do outro: F05 `2bf3de3` (2026-11-28 00:18:31Z) a `c0d2b31` (2026-11-30 21:16:48Z); F06 `3bbfbc4` (2026-11-30 20:09:43Z) a `7899023` (2026-11-30 21:14:50Z). O PR #15 é uma correção posterior e não altera essa evidência histórica. Verifique os detalhes no histórico vinculado de cada PR.

## Evidência complementar da Wave 1 (sem PR dedicado para F03)

A validação do histórico Git local encontrou F02 e F03 em branches e worktrees separados, criados do mesmo commit `e57d3fe` em `2026-11-27T19:43:13-03:00` (reflog local). Ambas avançaram para o baseline compartilhado `7720af8` antes da implementação.

- F02: commit de implementação [`0571d75`](https://github.com/ecaraujo/mba-ia-catraca/commit/0571d7542ebc9cc1005773adf06e37456aabd573), `2026-11-27T19:59:09-03:00`, parent `7720af8`.
- F03: commit de implementação [`70faf93`](https://github.com/ecaraujo/mba-ia-catraca/commit/70faf93978eb72bae463785248a933f135148f3a), `2026-11-27T19:59:34-03:00`, parent `7720af8`.
- Integração de F02 no worktree F03: commit [`78549b0`](https://github.com/ecaraujo/mba-ia-catraca/commit/78549b0fdf69b42d769f8460d276c30d00347205), `2026-11-27T20:00:15-03:00`, com os commits de F02 e F03 na ancestralidade.
- Validação de integração F03: commit [`2f9ba94`](https://github.com/ecaraujo/mba-ia-catraca/commit/2f9ba94f8a6cec52105c08042fc9638d2e233a13), `2026-11-27T20:02:29-03:00`.

Os dois commits de implementação são ramos irmãos do mesmo baseline; os worktrees existiram simultaneamente e a integração de F03 incorporou F02. Isso comprova atividade de implementação paralela na Wave 1, mas não integração por PR dessa wave, pois não há PR dedicado de F03. A evidência que atende ao critério de integração por PR está na tabela da Wave 3 acima.

## Decisões

O monólito Django e PostgreSQL mantêm regras web/API e invariantes transacionais em um único domínio, reduzindo duplicação e permitindo que o banco serialize vendas concorrentes. PostgreSQL real é obrigatório porque SQLite, mocks e locks locais não provam R07. A compra bloqueia a linha do evento com `select_for_update`, conta tickets pending e confirmed e cria o ticket pending e a tentativa/outbox na mesma transação; a suíte repete 30 solicitações concorrentes contra capacidade 5 e espera exatamente 5 HTTP 202 e 25 HTTP 409.

O gateway é simulado e assíncrono para a compra responder antes do resultado e para manter o SLA do brief: F05 usa Celery/Redis e tentativa/outbox persistida no PostgreSQL; `on_commit` inicia o dispatch com ETA persistido, reconciliação periódica recupera pendências, `acks_late` permite redelivery e a transição condicional/idempotente impede efeitos repetidos ou resposta tardia após cancelamento. Os atrasos padrão não são reduzidos fora de testes isolados.

O avaliador independente não implementa nem corrige a feature que avalia. Avalia o commit integrado e registra ação, esperado, resultado e evidência por item em arquivo novo; CI rejeita modificação/remoção de relatórios anteriores. O fluxo F07 tem auditoria C11 pré e pós-relatório para evitar autorreferência.

O Compose inicia Gunicorn com um worker para manter comportamento simples e determinístico no MVP. Em `config/settings/base.py`, `DEBUG=false` habilita redirecionamento HTTPS e cookies seguros; o Compose local ativa `DEBUG` para servir HTTP em localhost. Não altere workers, tempos do gateway ou a configuração de segurança para satisfazer testes.

Consulte `docs/architecture/contracts.md`, `docs/architecture/adr/`, `docs/architecture/architecture.md`, `AGENTS.md` e os `integration.md` por feature para os contratos e a justificativa detalhada.

## Regras de entrega

- Este repositório contém um único projeto; a entrega integrada fica na branch `main`.
- Os PRs da Wave 3 paralela, [#1 F05](https://github.com/ecaraujo/mba-ia-catraca/pull/1) e [#3 F06](https://github.com/ecaraujo/mba-ia-catraca/pull/3), estão mergeados e continuam visíveis no GitHub; as branches podem ser apagadas depois do merge.
- Relatórios de avaliação são imutáveis depois do commit que os criou. Cada nova avaliação gera um arquivo novo.
- Sem deploy remoto, gateway real, app mobile, e-mail ou notificações.
- Sem cartão real; PAN não é persistido nem incluído em logs ou relatórios.
- Dinheiro é inteiro em centavos; PostgreSQL real comprova concorrência.
- Autorização no backend, negação por padrão e escopo por proprietário.
- Mudança de feature passa pelo OpenSpec, branch e PR; tarefas só são concluídas após implementação/verificação.
