# Relatório de avaliação complementar — F06 integrado

- **Feature:** F06 — Partner API (reavaliação no snapshot integrado F07)
- **Data/hora:** 2026-11-30 10:44 -03:00
- **Commit avaliado:** `fbb9babea5e2b281a638649f5b10daaf25e09641`
- **Branch / PR:** `feature/f07-cancellation-reporting` / não avaliado
- **Ferramenta e versão:** Codex (sessão de agente; versão não exposta), PowerShell 5.1, Docker Compose
- **Modelo:** GPT-6 (versão exata não exposta nesta sessão)
- **Ambiente:** Windows host; Django, PostgreSQL 17.12, Redis e Celery em Docker; Compose `f06-integrated-20261130`, HTTP `localhost:18092`
- **Versão/hash do contrato:** `docs/features/F06-partner-api/acceptance-contract.md`, SHA-256 `A22B5A53C12941C7CDBFB7A6670403642CFA3C8A4031C1940FF525EF0FE2D81D`
- **Avaliador/contexto:** agente independente do implementador; avaliação complementar, preservando o relatório isolado `2026-11-30-0ca398e-independent.md`.

## Itens do contrato

| ID | Comando/ação executada | Esperado | Obtido / evidência | Veredito |
|---|---|---|---|---|
| F06-C01 | Cliente `Invoke-WebRequest` nas três combinações corretas: `GET /api/partner/events`, `POST /api/partner/events/evt_f6_pub/purchases` e `GET /api/partner/tickets/tkt_unknown`, sem chave e com chave inválida. POST enviado com body inválido. | Todas retornam 401 `unauthorized` antes de outras validações. | Seis chamadas HTTP 401 com `{"error": "unauthorized"}`. | PASS |
| F06-C02 | Fixtures draft, published, cancelled e published foram criadas no PostgreSQL real pelo comando `docker compose exec -T web uv run python manage.py shell -c <fixture>`. `Invoke-WebRequest GET /api/partner/events` com a chave local do README; listagem e seats foram consultados antes/depois das compras. | HTTP 200, somente eventos publicados não cancelados, campos/tipos fixos e disponibilidade do inventário comum. | Listagem inicial continha o published `evt_f6_pub` e omitia draft/cancelled. JSON: `id`, `name`, `startsAt` string; `priceCents`, `availableSeats` inteiro. Capacidade 5 passou a 4 após compra API e a 3 após compra web. Após cancelamento, evento não aparece. | PASS |
| F06-C03 | `POST /api/partner/events/evt_f6_pub/purchases` com body válido, comprador de teste e cartão simulado final 0001; resposta capturada sem esperar transição. Em novo evento, repetido com final 0004 para a resposta lenta. | HTTP 202 com `ticketId`, `code`, `status: pending`, sem esperar gateway. | Primeira resposta: HTTP 202 `{"ticketId":"tkt_1cba4b36f946","code":"JD4GNSR8","status":"pending"}`. Na compra de resposta lenta: HTTP 202 `{"ticketId":"tkt_950800cf9a21","code":"H6VGFNKB","status":"pending"}`; ambas retornaram antes da transição final. Números completos de cartão não são reproduzidos. | PASS |
| F06-C04 | `POST` com body inválido (e-mail malformado/cartão inválido) para ID inexistente `evt_missing`; também body ausente/incompleto foi usado nas chamadas sem chave. | Com chave válida, body inválido precede consulta do evento: 422 `invalid_request`. Sem chave, 401 precede body. | HTTP 422 `{"error": "invalid_request"}` para body inválido + ID inexistente; 401 `unauthorized` sem/com chave inválida. | PASS |
| F06-C05 | `POST` com body válido para `evt_missing`, `evt_f6_draft` e `evt_f6_cancel`. | HTTP 404 `event_not_available`. | As três respostas foram HTTP 404 `{"error": "event_not_available"}`. | PASS |
| F06-C06 | Duas compras consecutivas válidas em `evt_f6_full` de capacidade 1; cartão simulado de resposta lenta mantém a primeira reserva durante a verificação. | Primeira 202; segunda 409 `sold_out`. | Primeira HTTP 202 pending (`tkt_db26e9f277c5`); segunda HTTP 409 `{"error": "sold_out"}`. | PASS |
| F06-C07 | Login do participante seed por HTTP; `GET /` e `POST /events/evt_f6_pub/purchase/` com CSRF e sessão; compra API no mesmo evento; consulta da listagem e gestão pelo organizador. | Compras web/API compartilham inventário e são contabilizadas no painel. | Compra web real: POST HTTP 302 para `/tickets/`, ticket `tkt_a11a87950df5`, participante ligado ao usuário seed. Compra API: HTTP 202, ticket `tkt_1cba4b36f946`, `participant_id` nulo. No evento de capacidade 5, disponibilidade caiu para 3. Painel do mesmo evento: 2 confirmados, 1 pendente, 2 vagas, receita R$ 350; check-in do ticket web alterou Check-ins de 0 para 1. | PASS |
| F06-C08 | `GET /api/partner/tickets/{ticketId}` para ticket API, ticket web e ID desconhecido; chamadas feitas antes e depois de check-in/cancelamento. | HTTP 200 com os cinco campos fixos e boolean `checkedIn`; desconhecido 404 `ticket_not_found`. | Antes do cancelamento, API ticket retornou confirmed/`checkedIn:false`; ticket web foi localizado no PostgreSQL com participant associado. Na reavaliação de ciclo API, ticket parceiro consultado após check-in retornou HTTP 200 `{"ticketId":"tkt_c1c0c1e5ef4e","code":"3V5SPNYK","eventId":"evt_f6_life","status":"confirmed","checkedIn":true}`. Desconhecido: HTTP 404 `{"error": "ticket_not_found"}`. Após cancelamento, API preservou `checkedIn:true` no ticket refunded. | PASS |
| F06-C09 | No evento `evt_f6_life`, criado ticket pela API com final 0001; login do organizador seed e POST HTTP do formulário `/organizer/events/evt_f6_life/check-in/` com o código retornado; depois criada outra compra API lenta final 0004, cancelado pelo formulário `/organizer/events/evt_f6_life/cancel/`, consultados painel e tickets via API. | Ticket API deve reduzir inventário, passar pelo check-in, entrar no painel, ser refunded se confirmado ou cancelled se pendente; evento cancelado sai da API e não aceita compra; resposta tardia não reverte status terminal. | Ticket API `tkt_c1c0c1e5ef4e` confirmou; check-in HTTP 302 e consulta API mostrou `checkedIn:true`; painel HTTP 200: Confirmados 1, Check-ins 1, Receita R$ 200. Segundo ticket API `tkt_950800cf9a21` foi criado pending (202). Cancelamento HTTP 302; painel depois: Confirmados 0, Pendentes 0, Check-ins 0, Vagas 0, Receita R$ 0, Estornados 1. API mostrou primeiro ticket `refunded`/checkedIn true e segundo `cancelled`; evento ausente da listagem e nova compra HTTP 404 `event_not_available`. Após aguardar 42 s e observar o worker processar a tarefa (`ignored`), GETs seguiram `refunded` e `cancelled`. | PASS |

## Gates containerizados

- Primeiro comando: `docker compose --profile test run --rm tests`, com web/worker/beat do projeto ainda ativos. Resultado observado: Ruff passou, 130 arquivos formatados, 88 testes passaram e 2 falharam em `tests/test_payments.py`.
- Repetição limpa: `docker compose down --remove-orphans` e depois `docker compose --profile test run --rm tests`, sem serviços web/worker/beat ativos. Resultado: `All checks passed!`, `131 files already formatted`, `90 passed in 45.51s`.
- O veredito dos gates usa a repetição limpa, não o primeiro resultado. A primeira execução permanece registrada aqui como resultado observado.

## Documentação, ambiente e limpeza

- README e contrato foram lidos: localização da chave local, rotas e esquemas documentados. A chave e credenciais usadas foram lidas do README; seus valores não são copiados a este relatório. Nenhum PAN completo foi registrado.
- Migrations e seed foram aplicadas ao iniciar o Compose; PostgreSQL, Redis, web e worker ficaram healthy. Testes de gates executados dentro do container.
- Compose isolado encerrado após os testes: `docker compose down --volumes --remove-orphans` com `COMPOSE_PROJECT_NAME=f06-integrated-20261130`. Removidos somente containers, volumes e rede desse projeto.
- `bash scripts/up.sh` não estava disponível no host (`/bin/bash` ausente); build, up, testes e down foram executados diretamente via Docker Compose com a porta 18092.

## Veredito final

- **Resultado: PASS** — todos os itens F06-C01 a F06-C09 passaram neste snapshot integrado.
- **Limitações:** avaliação do commit integrado especificado, em ambiente local isolado; não equivale ao fluxo final de avaliação da main.
