# Relatório de avaliação independente — F07 (rerun na main local)

- Feature: F07 — Event Cancellation and Reporting
- Data/hora: 2026-12-02 15:38 UTC (12:38 America/Sao_Paulo)
- Commit avaliado: `755e4eba14f57b7bd7b583fe94f77da6f3024c76`
- Checkout: clone local limpo, detached HEAD; `git status --short --branch` mostrou `## HEAD (no branch)` e `git rev-parse HEAD` confirmou o SHA acima.
- Ferramenta/modelo: OpenAI Codex, GPT-6.2; versão exata não exposta nesta sessão.
- Ambiente: host Windows/PowerShell, Docker Desktop com containers Linux; Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7. Clone temporário `C:\Users\ti-edson\AppData\Local\Temp\catraca-f07-755e4eb-rerun`, projeto Compose isolado `f07eval755e4eb`, porta 18087. Não é validação em host Linux/macOS nativo.
- Contrato: `docs/features/F07-cancellation-reporting/acceptance-contract.md` do commit avaliado.
- Avaliador: sessão independente; não alterei código, contrato, state nem relatórios existentes. Este arquivo novo foi criado no checkout compartilhado, sem commit.

## Execução e evidências observadas

Clonei o repositório local com `git clone --no-hardlinks --local . <temp>` e fiz checkout detached do SHA solicitado. `COMPOSE_PROJECT_NAME=f07eval755e4eb WEB_PORT=18087 bash scripts/up.sh` construiu e iniciou os serviços; `docker compose ps` mostrou db, redis, web, worker e beat saudáveis, e `http://localhost:18087/health/` respondeu `200 {"status":"ok"}`.

`bash scripts/gates.sh` terminou com Ruff `All checks passed!`, `169 files already formatted` e pytest `96 passed in 46.61s`. Uma tentativa adicional de iniciar pytest enquanto a primeira execução ainda estava ativa colidiu no banco de teste (`DuplicateDatabase`); descartei essa tentativa e não a conto como resultado do produto. Uma execução direcionada posterior terminou com `30 passed in 4.06s` para `tests/test_cancellation_reporting.py tests/test_partner_api.py`. O teste HTTP de concorrência `tests/test_ticketing.py::test_concurrent_http_sales_two_fresh_events` passou (`1 passed in 4.07s`); o teste executa duas rodadas de 30 requisições e afirma exatamente 5 respostas 202 e 25 respostas 409 em cada rodada.

No fluxo de cancelamento reproduzido contra o PostgreSQL/Redis e o worker reais do Compose, criei evento publicado, submeti cartão final 0004 (ticket pending) e 0001 (ticket pending, depois confirmed), cancelei pela rota de gestão autenticada e medi 3,812 s desde as compras até a resposta do cancelamento (HTTP 302). As consultas de ticket observaram `pending→cancelled` e `confirmed→refunded` imediatamente após o cancelamento. Aguardei pelo menos 45 segundos reais; consultas posteriores ainda retornaram `cancelled` e `refunded`. O teste direcionado de cancelamento e os testes de fluxo parceiro/painel/owner também passaram.

A auditoria manual de autenticação API usou uma chave inválida nas três rotas: listagem, compra e consulta de ticket retornaram 401; a listagem trouxe `{"error":"unauthorized"}`. Após `scripts/down.sh`, `docker ps --filter name=f07eval755e4eb` não listou containers e a porta 18087 não respondeu. Rodei `scripts/up.sh` de novo; health retornou 200. `manage.py seed_local` repetido imprimiu `Local seed is ready.` e o login do organizador seedado retornou 302 com sessão autenticada. Encerrei o projeto ao final; containers inexistentes e porta fechada foram confirmados novamente.

A suíte integral e os testes direcionados cobrem partes substanciais dos passos públicos 1–16, incluindo endpoints da API, transições, painel, isolamento de owner, autorização e concorrência. **Não percorri manualmente a sequência UI completa dos passos 1–16 em uma única execução**, inclusive criação/registro/compra pela vitrine, todos os campos de painel/check-in e todos os eventos de ponta a ponta. Não uso resultados de outra sessão para preencher essa lacuna.

## Itens do contrato

| ID | Evidência observada | Veredito |
|---|---|---|
| F07-C01 | `tests/test_cancellation_reporting.py` (8 testes passaram), incluindo Playwright que cancela e verifica storefront, listagem API e recusa de compra; teste direcionado completo também incluiu o contrato Partner API. | PASS |
| F07-C02 | Testes de repetição/cancelamento/publicação/edição e owner scope passaram na suíte de cancelamento. | PASS |
| F07-C03 | Teste de transição de estados/SLA passou; reprodução manual também observou resposta do cancelamento em 3,812 s, pending→cancelled e confirmed→refunded. | PASS |
| F07-C04 | Reprodução manual com gateway real do harness: após espera de 45 s, ticket iniciado por 0004 continuou `cancelled` e ticket iniciado por 0001 continuou `refunded`; os testes de resultado tardio também passaram. | PASS |
| F07-C05 | Testes de disponibilidade e indisponibilidade de compra para evento cancelado passaram; no fluxo manual, ambos os tickets mudaram para estados terminais. A resposta manual pós-cancelamento de compra não foi coletada. | PASS |
| F07-C06 | Testes de agregação do painel e de inclusão de tickets de parceiro passaram no conjunto direcionado; suíte completa também passou. | PASS |
| F07-C07 | Teste de preço snapshot e semântica de métricas passou no conjunto direcionado de F07. | PASS |
| F07-C08 | Teste de ponta a ponta do ticket parceiro (inventário, check-in, cancelamento, API e dashboard) passou. | PASS |
| F07-C09 | Teste de isolamento de painel por owner passou no conjunto direcionado de F07. | PASS |
| F07-C10 | Clone limpo do SHA, subida, health, gates e verificações automatizadas cruzadas passaram. Porém, a sequência integral do avaliador na UI/web dos passos 1–16 não foi percorrida nesta sessão. | FAIL — evidência end-to-end incompleta |
| F07-C11 | Li `docs/project-state.json` e os relatórios que ele referencia no SHA avaliado. Todos os caminhos referenciados existem. O state ainda marca F07 `in_progress`, resultado `FAIL`, e aponta para `2026-12-02-bcea404-independent.md`; esse relatório falha C10/C11 e precede este rerun. F02 e F03 também aparecem `in_progress` embora seus relatórios referenciados digam PASS; F01 está aprovado/PASS, F04–F06 aprovados/PASS. O relatório F07 anterior está em um único commit observado por `git log`: `9e7a551 2026-12-02 11:38:43 -0300`. O state não incorpora este arquivo novo, criado depois da avaliação e ainda sem commit. | FAIL — state e resultado mais recente não reconciliados |
| F07-C12 | Consultei API pública do GitHub para PRs #1 e #3 e suas listas de commits. Ambos `closed`, `merged=true`, base `main`. PR #1: primeiro `2026-11-28T00:18:31Z`, último `2026-11-30T21:16:48Z`; PR #3: primeiro `2026-11-30T20:09:43Z`, último `2026-11-30T21:14:50Z`. Os intervalos se sobrepõem conforme o critério. | PASS |

## Veredito

**FAIL.** C01–C09 e C12 passaram nas verificações listadas; C10 falha por não haver evidência nesta sessão do fluxo público completo em uma única execução; C11 falha porque o state do commit continua apontando para o relatório anterior FAIL e não lista este relatório novo. A avaliação foi em host Windows com containers Linux. A aprovação final exige uma nova avaliação independente completa e reconciliação do `project-state.json` por quem mantém o estado do projeto.
