# Relatório de avaliação — F06

- **Feature:** F06 — Partner API
- **Data/hora:** 2026-11-30 10:28 -03:00
- **Commit avaliado:** `0ca398e5ff49a75f8d03660c2ea6f139559cd9c5`
- **Branch / PR:** `feature/f06-partner-api` / não avaliado
- **Ferramenta e versão:** Codex (sessão de agente; identificador de versão não exposto), PowerShell 5.1, Docker Compose
- **Modelo:** GPT-6 (versão exata não exposta nesta sessão)
- **Ambiente:** Windows host; API, PostgreSQL 17.12, Redis e worker em Docker; projeto Compose `f06-eval-20261130`; HTTP `localhost:18086`
- **Versão/hash do contrato:** `docs/features/F06-partner-api/acceptance-contract.md`, SHA-256 `BDD18D8BDBB15428206A35FC164F69E05210133A3DD2EFD2411D15DF95B0EC46`
- **Avaliador/contexto:** agente avaliador independente em contexto separado do implementador; nenhuma alteração ao código, tasks, estado ou contrato.

## Itens

| ID | Comando/ação executada | Esperado | Obtido / evidência | Veredito |
|---|---|---|---|---|
| F06-C01 | `curl.exe -sS -i` em `GET /api/partner/events`, `POST /api/partner/events/evt_eval_pub/purchases` e `GET /api/partner/tickets/tkt_unknown`, repetido sem `X-Api-Key` e com chave inválida. POST usou body inválido. | As três rotas retornam 401 e `{"error":"unauthorized"}` antes de validar o body. | Seis respostas HTTP 401; cada corpo `{"error": "unauthorized"}`. | PASS |
| F06-C02 | Criadas no PostgreSQL real, por `docker compose exec -T web uv run python manage.py shell -c <fixture>`, quatro linhas de evento: published `evt_eval_pub`/capacidade 3, draft `evt_eval_draft`, cancelled `evt_eval_cancel`, published `evt_eval_full`/capacidade 1. `Invoke-WebRequest GET http://localhost:18086/api/partner/events` com a chave local documentada no README. | HTTP 200; somente publicados não cancelados; campos e tipos exatos; disponibilidade compartilhada. | HTTP 200; listagem continha somente `evt_eval_pub` e `evt_eval_full`, com campos `id`, `name`, `startsAt`, `priceCents`, `availableSeats`; preços e disponibilidade eram inteiros. Após uma compra no evento de capacidade 3 e uma no de capacidade 1, listagem mostrou respectivamente 2 e 0 lugares. Draft/cancelled não apareceram. | PASS |
| F06-C03 | `Invoke-WebRequest -Method Post` a `/api/partner/events/evt_eval_pub/purchases`, JSON válido, header de chave documentada, cartão simulado final 0001; resposta capturada na chamada, seguida mais tarde por GET do ticket. | Resposta rápida HTTP 202 com `ticketId`, `code`, `status: pending`, sem aguardar gateway. | HTTP 202 `{"ticketId":"tkt_df4366cda19f","code":"XZRT6LZG","status":"pending"}`. A consulta posterior observou `confirmed`, consistente com transição assíncrona. O corpo/cartão não é reproduzido integralmente neste relatório. | PASS |
| F06-C04 | `Invoke-WebRequest -Method Post` com body `{"bad":"x"}` para `evt_missing`, e depois body de campos esperados mas e-mail malformado para o mesmo ID. | HTTP 422 `invalid_request` precede a consulta do evento. | Ambos HTTP 422 `{"error": "invalid_request"}`. | PASS |
| F06-C05 | `Invoke-WebRequest -Method Post` com body válido para `evt_missing`, `evt_eval_draft` e `evt_eval_cancel`. | HTTP 404 `event_not_available` nos três casos. | HTTP 404 `{"error": "event_not_available"}` para evento ausente, draft e cancelled. | PASS |
| F06-C06 | Compra válida via `Invoke-WebRequest` em `evt_eval_full` (capacidade 1), seguida de outra compra igual. | Primeira compra 202; segunda HTTP 409 `sold_out`. | Primeira HTTP 202 e pending (`tkt_fbe5b2845ccc`); segunda HTTP 409 `{"error": "sold_out"}`. | PASS |
| F06-C07 | Compra API e observação da listagem no mesmo evento; consulta SQL/ORM indireta via shell para fixture de ticket web confirmado; busca documental das rotas de painel e compra. | Comparar compra web e API e demonstrar inventário e painel comuns. | A compra API reduziu disponibilidade em 1 e criou ticket com `participant_id` nulo. A consulta retornou também ticket de participante do mesmo evento. A parte de painel e uma compra criada pela interface web não foram demonstradas neste commit isolado; o contrato registra que painel aguarda F07. | BLOCKED — evidência parcial de inventário/consulta; falta painel e comparação de compra web no fluxo HTTP. |
| F06-C08 | `Invoke-WebRequest GET /api/partner/tickets/tkt_df4366cda19f`, `.../tkt_eval_web` e `.../tkt_unknown`, com chave local. | Tickets dos dois canais retornam forma exata e boolean `checkedIn`; ID ausente retorna 404 `ticket_not_found`. | Parceiro: HTTP 200 `{"ticketId":"tkt_df4366cda19f","code":"XZRT6LZG","eventId":"evt_eval_pub","status":"confirmed","checkedIn":false}` antes do check-in. Web: HTTP 200 `{"ticketId":"tkt_eval_web","code":"9CY92ZUK","eventId":"evt_eval_pub","status":"confirmed","checkedIn":true}`. Desconhecido: HTTP 404 `{"error": "ticket_not_found"}`. | PASS |
| F06-C09 | `docker compose exec -T web uv run python manage.py shell -c <check_in_ticket(event_id='evt_eval_pub', code='XZRT6LZG')>`; consulta GET da API imediatamente depois. | Ticket API participa do check-in, cancelamento e painel como venda web. | Serviço compartilhado retornou `Entrada liberada True`; GET subsequente do ticket retornou HTTP 200 e `checkedIn: true`. Cancelamento e painel não estão integrados neste commit/ambiente; dependem de F07 conforme estado descrito no próprio contrato F06. | BLOCKED — check-in observado; transições de cancelamento e painel não verificáveis neste commit. |

## Gates containerizados

- Comando: `docker compose --profile test run --rm tests` (projeto `f06-eval-20261130`).
- Ruff: `All checks passed!`; formatação: `119 files already formatted`.
- Pytest: `81` coletados; `79 passed`, `2 failed` em `62.04s`.
- Falhas observadas: `tests/test_payments.py::test_standard_delays_with_real_celery_worker_and_redis` (`KeyError` sem observação de conclusão no prazo) e `tests/test_payments.py::test_real_broker_interruption_recovers_from_database_outbox` (ticket permaneceu `pending`, esperado `confirmed`). São falhas reais do gate, registradas sem atribuí-las à F06.

## Documentação, ambiente e limpeza

- README documenta base da API, rotas, localização do contrato e chave exclusivamente local; brief e `docs/architecture/contracts.md` contêm os esquemas fixos. Verificado por leitura, sem alteração documental.
- Compose aplicou migrations e seed (`Local seed is ready.`); serviços web, PostgreSQL, Redis, worker e beat ficaram healthy. A chave foi usada do README, mas não foi copiada ao relatório. O número completo de cartão foi omitido.
- Inicialização via `bash scripts/up.sh` não estava disponível no host Windows (`/bin/bash` ausente). O equivalente Docker Compose foi usado diretamente, com projeto e porta isolados.
- Limpeza executada: `docker compose down --volumes --remove-orphans` com `COMPOSE_PROJECT_NAME=f06-eval-20261130`; containers, volumes e rede removidos; `docker compose ps -a` ficou vazio.

## Veredito final

- **Resultado: FAIL** — F06-C01 a C06 e C08 passaram; F06-C07 e C09 estão bloqueados pelas partes de painel/cancelamento ainda não integradas; os gates automatizados também tiveram duas falhas reais na área de pagamentos.
- **Handoff:** reavaliar C07/C09 após integração F07; investigar as duas falhas observadas nos testes F05/pagamentos e repetir gates e contrato em ambiente limpo.
- **Limitações:** avaliação no worktree/commit F06 informado, sem F07; o host Windows não tinha Bash, então os serviços/gates foram chamados via Docker Compose diretamente.
