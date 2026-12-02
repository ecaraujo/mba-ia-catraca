# Relatório de avaliação independente — F07

- Feature: F07 — Event Cancellation and Reporting
- Data/hora: 2026-12-02 14:26 UTC (11:26 America/Sao_Paulo)
- Commit avaliado: `bcea4043cc64890b66820d3456fba604a6b495fd`
- Branch: `fix/acceptance-ui-gaps` (HEAD confirmado pelo Git)
- Ferramenta: OpenAI Codex; versão exata não exposta
- Modelo: GPT-6; versão exata não exposta
- Ambiente: host Windows, Docker Desktop Linux `linux/x86_64`; Git Bash; Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7 em containers. Compose isolado `f07-eval-bcea404`, porta `18087`; web, db, redis, worker e beat saudáveis. Nenhuma alegação de host Linux/macOS nativo.
- Contrato: `docs/features/F07-cancellation-reporting/acceptance-contract.md` no commit avaliado.
- Avaliador: contexto separado do implementador; nenhuma alteração de código, especificação, estado ou relatórios anteriores.

## Execução e evidências

`COMPOSE_PROJECT_NAME=f07-eval-bcea404 WEB_PORT=18087 bash scripts/up.sh` (via `C:\Program Files\Git\bin\bash.exe`) terminou com exit 0: `db`, `redis`, `web`, `worker` e `beat` saudáveis. `scripts/gates.sh` terminou com exit 0: Ruff `All checks passed!`, formatter `326 files already formatted`, pytest `95 passed in 81.17s`.

`docker compose --profile test run --rm --no-deps tests uv run pytest tests/test_cancellation_reporting.py -vv` terminou com exit 0, `10 passed in 7.73s`. Passaram explicitamente os testes de transições/SLA, resultados do gateway após cancelamento, repetição/edição/publicação/proprietário estrangeiro, snapshots e agregados cross-channel, ticket de parceiro/check-in/cancelamento/painel, isolamento do painel, renderização do painel, Playwright de cancelamento e corrida compra/cancelamento.

O fluxo manual C04 foi feito no serviço web real do Compose: criei evento publicado; comprei pela API um ticket com cartão de aprovação rápida e esperei confirmação; comprei outro com aprovação lenta; entrei na gestão pela UI, cancelei, conferi painel e recarreguei a página; aguardei 45 segundos e consultei os dois tickets pela API. Saída observada antes da asserção auxiliar do script:

```json
{"eventId":"evt_50tdwpgd4t0b","fastTicketId":"tkt_889d640f0edf","fastStatusBeforeCancel":"confirmed","fastStatusAfter45s":"refunded","slowTicketId":"tkt_45054c726c82","slowStatusBeforeCancel":"pending","slowStatusAfter45s":"cancelled","dashboardAfterCancel":["0","0","0","0","R$ 0,00","1"],"persistentCancelledMessageAfterReload":1,"waitedSeconds":45.0}
```

A invocação do script temporário no container encerrou com exit 1 porque uma asserção escrita para a avaliação esperava, incorretamente, dois estornos no painel. O resultado observado correto é um estorno (o ticket previamente confirmado) e um cancelamento (o pendente). Fiz uma leitura API independente após a espera, com assertion corrigida; terminou com exit 0 e retornou `fast=refunded`, `slow=cancelled`. Portanto a falha foi da asserção auxiliar do avaliador, não do produto. O teste Playwright oficial também terminou com exit 0 e validou os seis números do painel após cancelar, mensagem `Evento cancelado` após `page.reload()`, campo de check-in ausente, evento ausente da vitrine e da listagem API e compra API com 404 `event_not_available`.

Para C09, uma sessão autenticada como organizer B pediu a URL direta do evento de A pelo Django Client no container. A primeira tentativa usou o host padrão `testserver` e recebeu 400 `DisallowedHost`; repetida com `HTTP_HOST=localhost`, o login teve sucesso e o GET retornou 404, com `eventNameLeaked=false`, `panelLeaked=false` e `metricLabelsLeaked=false`.

## Itens do contrato

| ID | Ação/comando | Esperado | Obtido / evidência | Veredito |
|---|---|---|---|---|
| F07-C01 | Teste Playwright `test_playwright_cancellation_updates_panel_storefront_and_partner_api`; cancelamento do dono e consulta storefront/API/compra | Evento removido das consultas públicas; compra indisponível | Teste passou; evento ausente da vitrine e listagem API vazia; compra retornou 404 `event_not_available`. | PASS |
| F07-C02 | `test_repeat_cancel_publish_edit_and_foreign_owner_are_rejected`; `test_dashboard_and_cancellation_are_scoped_to_owner` | Cancelamento irreversível; editar/publicar/repetir negados; outro organizador não vê nem opera evento | Ambos passaram. Repetição/publicação/edição geram rejeição; leitura e cancelamento por outro organizador retornam 404, sem métricas ou dados do evento. | PASS |
| F07-C03 | `test_cancel_transitions_ticket_states_and_late_gateway_cannot_reverse`; teste mede duração com `monotonic()` e exige `<=10` | `pending→cancelled` e `confirmed→refunded` em até 10 s | Teste passou; assertions de estados, evento terminal e limite de 10 s satisfeitas. | PASS |
| F07-C04 | Fluxo UI/API manual descrito acima; espera real de 45 s; leitura posterior API | Aprovação tardia não reverte ticket pendente cancelado; outro confirmado estornado | Antes: `pending` e `confirmed`; após 45 s: `cancelled` e `refunded`. Painel pós-cancelamento mostrou `0,0,0,0,R$ 0,00,1`; mensagem persistiu após recarga. Leitura API pós-espera terminou exit 0 com ambos estados esperados. Ver nota sobre asserção auxiliar incorreta acima. | PASS |
| F07-C05 | Playwright e `test_cancel_transitions_ticket_states_and_late_gateway_cannot_reverse` | Zero vagas e venda indisponível no cancelado | Painel pós-cancelamento mostrou vagas `0`; API não listou evento e compra recusou com 404 `event_not_available`. Testes passaram. | PASS |
| F07-C06 | `test_dashboard_uses_ticket_states_snapshots_and_both_channels`; `test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard`; Playwright | Painel agrega web/API e bate com estados persistidos | Testes passaram. Fixture conferiu `confirmed=2`, `pending=2`, `check_ins=1`, `refunded=1`, `revenue_cents=30075`, `available_seats=4`; o fluxo parceiro foi incluído e refletiu cancelamento no painel/API. | PASS |
| F07-C07 | Fixture com preço alterado após compras, estados pending/confirmed/declined/refunded e check-in | Receita usa snapshot apenas de confirmed; check-in separado; refunded fora da receita | Teste passou com receita exata `30075` cents para os dois confirmados, um deles check-in; ticket refunded excluído; campos e valores do painel concordaram. | PASS |
| F07-C08 | `test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard`; Playwright | Ticket parceiro usa mesmos estados, check-in, cancelamento e agregados | Teste passou; ticket API confirmado/check-in foi estornado, API retornou `status=refunded`, `checkedIn=true`; painel passou a `confirmed=0`, `check_ins=0`, `refunded=1`, receita `0`, vagas `0`. | PASS |
| F07-C09 | `test_dashboard_and_cancellation_are_scoped_to_owner`; Django Client autenticado como B, GET `/organizer/events/evt_50tdwpgd4t0b/` com `HTTP_HOST=localhost` | URL direta por outro organizador não expõe nome, números ou tickets | Testes passaram; GET do painel e POST de cancelamento do não-proprietário retornaram 404. A resposta direta de gestão foi inspecionada: nome, painel e rótulos de métricas ausentes. | PASS |
| F07-C10 | O contrato exige fluxo cross-feature completo em clone limpo na `main`. `git status --short --branch`, `git rev-parse HEAD`, `git log --oneline --decorate -12` | Fluxo integral na main limpa e evidência preservada | Não verificado. O commit avaliado está em `fix/acceptance-ui-gaps`; `main`/`origin/main` aponta para `db96b47`, sem o commit avaliado. Não tratei gates nesta branch como o fluxo na main. | FAIL — não verificado |
| F07-C11 | Auditoria read-only de `docs/project-state.json`, todos os caminhos `latestEvaluationReport` e relatórios apontados | Cada feature com avaliação mais recente PASS por item, estado/arquivos coerentes e relatórios persistidos imutáveis | Os sete caminhos apontados existem e estão rastreados no Git. F02–F06 apontam PASS; F01 aparece `in_progress`/PASS com bloqueio documentado de host Linux/macOS não exercitado. F07 está `in_progress`/FAIL e aponta para `2026-12-01-5ae9ec7-independent-final.md`, que declara resultado final FAIL/C11 FAIL. Esta avaliação nova ainda não existia durante a auditoria e não foi contada como evidência anterior. Logo, o snapshot auditado ainda não tem relatório mais recente PASS para F07 e não satisfaz o critério. | FAIL |
| F07-C12 | API pública do GitHub `GET /repos/ecaraujo/mba-ia-catraca/pulls/{1,3}` e `/commits` | PRs reais da wave paralela mergeados na main e intervalos de commits sobrepostos | PR #1: `closed`, `merged=true`, base `main`; commits `2026-11-28T00:18:31Z`–`2026-11-30T21:16:48Z`. PR #3: `closed`, `merged=true`, base `main`; commits `2026-11-30T20:09:43Z`–`2026-11-30T21:14:50Z`. Cada primeiro commit antecede o último do outro PR. | PASS |

## Veredito

**FAIL.** Aprovados: C01–C09 e C12. Reprovados/não verificados: C10 (commit na branch de correção, não na `main` limpa) e C11 (estado/relatório mais recente existente ainda registra F07 como FAIL). Os gates containerizados e o fluxo UI/API executados nesta avaliação passaram conforme as evidências acima; o ambiente host foi Windows com containers Linux, não Linux/macOS nativo.

Arquivos anteriores, código, specs e `docs/project-state.json` não foram alterados. Este é um arquivo novo; a imutabilidade pós-commit ainda precisa ser verificada depois que ele for commitado.
