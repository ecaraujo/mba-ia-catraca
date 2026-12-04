# Evidência do fluxo integrado final (passos 1–17)

- Data: 2026-12-04
- Checkout avaliado: clone limpo da `main`, commit `2e291c13e757b54e34e54e8d99a8694753ccbbf1`
- Ambiente: Windows com Docker Desktop; aplicação, PostgreSQL, Redis, worker, Playwright, gates e testes executados em containers; projeto Compose isolado `catraca-final-20261204-a0ac2d5-run3`, porta 18090.
- Fonte do fluxo: `docs/enunciado.md`, passos 1–17. Cenários F01–F07; banco PostgreSQL real.
- Código/testes do produto alterados nesta execução: nenhum. O helper Playwright temporário foi removido do clone após a execução.

## Resultados

| Etapa | Ação/comando executado | Resultado observado |
|---|---|---|
| 1–4 | `bash scripts/up.sh`; login do organizador A; criação de rascunho, tentativa de data passada, publicação e consulta autenticada à API | PASS. Seed pronta; data passada rejeitada; rascunho ausente da vitrine/API; publicação retornou `availableSeats=2`, `priceCents=10000`. |
| 5–10 | Fluxo de compra Playwright/API em E1, cartões finais 0001/0004, alteração de preço/capacidade e check-in | PASS. C1 confirmou em menos de 5s; T2 ocupou a vaga e declinou após 45s; lotação 2→1 rejeitada e aumento para 3 com preço R$150 aceito; painel `3/0/0/0/R$350,00/0`; mensagens R10 exatas e painel após check-in `3/0/1/0/R$350,00/0`. |
| 11 | Isolamento de E1 para organizador B, participante seeded e visitante; compra API de E2 por B e tentativa de check-in cruzado | PASS. Nenhum dado de E1 vazou; compra de parceiro integrou-se ao fluxo; check-in cruzado retornou `Ingresso inválido para este evento`. |
| 12–14 | E3: cartão lento final 0003, compra confirmada final 0001, cancelamento, consulta imediata e após 45s | PASS. Cancelamento levou 0,133s; resposta imediata deixou T5 `cancelled` e T6 `refunded`; venda posterior retornou HTTP 404 `event_not_available`; após 45s T5 continuou `cancelled`; painel `0/0/0/0/R$0,00/1`; check-in indicou evento cancelado. |
| 15 | Duas rodadas com 30 compras simultâneas em eventos novos de lotação 5, usando PostgreSQL | PASS. E4 e E5: cada rodada produziu exatamente 5 HTTP 202 e 25 HTTP 409; cada painel registrou 5 confirmados, 0 vagas e receita R$50,00. |
| 16 | Três rotas da API, ausência de chave e chave errada; cartão inválido e ticket inexistente | PASS. Todas as seis verificações de autenticação retornaram HTTP 401 `unauthorized`; cartão retornou HTTP 422 `invalid_request`; ticket inexistente retornou HTTP 404 `ticket_not_found`. Saída final do fluxo: `FLOW_1_16_PASS`. |
| 17 — gates | `bash scripts/gates.sh` | PASS. Ruff: `All checks passed!`; formatador: `203 files already formatted`; pytest: `102 passed in 51.34s`, incluindo `test_project_state.py` e `test_report_immutability.py`. |
| 17 — teardown/restart | `bash scripts/down.sh`; inspeção de `docker ps` filtrada pelo projeto e conexão TCP à porta 18090; `bash scripts/up.sh` | PASS. Nenhum container do projeto permaneceu e a porta fechou. Nova subida ficou saudável e repetiu migrations/seed. `python manage.py seed_local` executado novamente: `Local seed is ready.` |
| 17 — contas seed | Login Playwright após o restart | PASS. Organizador A e B chegaram a `/organizer/events/`; participante chegou à vitrine `/`; sessão autenticada confirmada em cada caso. |
| Encerramento | `bash scripts/down.sh`; nova inspeção de containers e TCP | PASS. Nenhum container do projeto permaneceu e a porta 18090 ficou fechada. |

Os comandos públicos foram executados por Git Bash e Docker Compose no clone limpo. O helper de navegador ficou fora do commit. O passo 18 depende do merge do estado `completed` e será verificado em uma reconciliação C11 pós-closeout separada; portanto esta evidência não declara o passo 18 concluído.
