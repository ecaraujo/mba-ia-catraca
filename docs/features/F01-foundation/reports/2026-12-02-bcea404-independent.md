# Relatório de avaliação independente — F01

- Feature: F01 — Foundation and Harness
- Data/hora: 2026-12-02 11:33 -03:00
- Commit avaliado: `bcea4043cc64890b66820d3456fba604a6b495fd`
- Branch / PR: `fix/acceptance-ui-gaps`; sem PR informado
- Ferramenta e versão: OpenAI Codex 0.173.0-alpha.4.1
- Modelo: metadado exato do modelo não exposto nesta sessão
- Ambiente: host Windows (versão não inspecionada), PowerShell e Git Bash; Docker Desktop 4.60.1, Docker Engine 29.2.0 Linux/amd64; containers Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7; clone limpo temporário `.eval-f01-bcea404`; Compose project `catraca-f01-eval-bcea404`, porta `18765`
- Versão/hash do contrato: `docs/features/F01-foundation/acceptance-contract.md`, SHA-256 `B9EC25282D6C3AA9F6DA82A640AA716709543011ECDB6F02A565F352E9E9DD99`
- Avaliador: subagente independente em contexto separado do implementador. Não alterei código, state, specs ou relatórios existentes. Após a avaliação, removi o clone descartável, o arquivo de falha controlada e os recursos Compose temporários.

## Itens

| ID | Comando/ação executada | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F01-C01 | `git clone --no-hardlinks . .eval-f01-bcea404`; checkout detached no SHA avaliado; `COMPOSE_PROJECT_NAME=catraca-f01-eval-bcea404 WEB_PORT=18765 bash scripts/up.sh`; `docker compose ps`; `curl.exe -i http://localhost:18765/health/` | Clone limpo constrói, aplica migrations/seed em container e deixa web e health acessíveis sem runtime Python no host | O clone resolveu para o SHA informado. O `up.sh` terminou; `docker compose ps` mostrou db, redis, web, worker e beat healthy. Health respondeu `HTTP/1.1 200 OK` e `{"status": "ok"}`. | PASS |
| F01-C02 | Executei `docker compose -p eval-f01-bcea404 exec -T web uv run python manage.py seed_local` duas vezes no clone; depois do re-up público no projeto canônico, consultei contagem e `check_password` via Django dentro de `web` | Rerun não duplica contas e as três credenciais seed permanecem utilizáveis | As duas execuções repetidas imprimiram `Local seed is ready.`. No projeto canônico, o re-up também concluiu a seed; a consulta retornou contagem `1` e autenticação `True` para organizador A, organizador B e participante. Não registrei senhas. | PASS |
| F01-C03 | `bash scripts/down.sh`; `docker ps -a --filter "name=catraca-f01-eval-bcea404"`; `curl.exe --max-time 2 -i http://localhost:18765/health/`; novo `bash scripts/up.sh` | Down remove containers e libera a porta; re-up conclui novamente | Down terminou sem erro. Consulta Docker não listou containers do projeto. Curl falhou com `curl: (7) Failed to connect to localhost:18765`. O re-up recriou os serviços; db, redis, web, worker e beat ficaram healthy. | PASS |
| F01-C04 | Rodada válida: `bash scripts/gates.sh`. Depois, apenas no clone descartável, criei `eval_failure_probe.py` com `import sys`, rodei novamente `bash scripts/gates.sh` e removi o arquivo | Gates passam no estado válido e retornam código não zero em falha controlada | Rodada válida: Ruff `All checks passed!`, `163 files already formatted`, `95 passed in 51.38s`, exit `0`. Falha controlada: Ruff apontou `F401` no arquivo de prova e o wrapper capturou `CONTROLLED_GATE_EXIT=1`; removi o arquivo antes do cleanup do clone. | PASS |
| F01-C05 | Revisão de `docs/architecture/contracts.md`, `docs/architecture/architecture.md`, PRD, traceability, change/spec F01 e referências de interfaces usadas pelas features F02–F07 | Campos, estados, IDs, dinheiro e fronteiras compartilhadas coerentes entre features | Os contratos documentam IDs string `evt_`/`tkt_`, estados comuns de Event/Ticket, dinheiro em integer cents, `checked_in` separado do status, compra compartilhada, ownership e limites entre eventos, tickets, pagamentos, API, cancelamento e reporting. As referências do PRD/matriz apontam para os contratos das features consumidoras. | PASS |
| F01-C06 | Leitura de `AGENTS.md` | Papéis, comandos, mapa de artefatos, limites e evidências localizáveis | O arquivo enumera responsabilidades, mapa canônico de changes/contratos, comandos públicos, regras de segurança, workflow e política de relatórios. | PASS |
| F01-C07 | Revisão do README contra o brief; execução de `up.sh`, `gates.sh` e `down.sh` no clone limpo | README localiza comandos, URLs, credenciais fictícias, artefatos, decisões e PRs; comandos funcionam | README documenta os três comandos, URLs web/API/health, credenciais locais, mapa de artefatos, decisões técnicas e PRs. Os comandos públicos foram executados no clone isolado; os resultados estão em C01–C04. | PASS |
| F01-C08 | Conferência de `docs/project-state.json`, template/relatórios referenciados; gates incluindo `tests/test_project_state.py` e `tests/test_report_immutability.py` | State corresponde à evidência persistida; relatórios têm formato/evidência e não são alterados | No commit candidato, F01 permanece `in_progress`, com resultado `PASS` e caminho para o relatório F01 então mais recente; todos os sete caminhos de relatório no state existem. Template contém campos de evidência por item. Na suite, `test_project_state.py` passou e os quatro testes de imutabilidade passaram. | PASS |

## Veredito final

- Resultado: **PASS — 8/8 itens**.
- Itens reprovados e handoff para correção: nenhum.
- Limitações do ambiente: o host foi Windows, não Linux/macOS. A avaliação comprova o ciclo operacional em clone limpo usando Docker Engine Linux e Git Bash, mas não afirma execução em host Linux/macOS. Docker/Python/dependências/migrations/seed/lint/testes foram executados em containers. O clone e os serviços temporários foram removidos após a verificação.
