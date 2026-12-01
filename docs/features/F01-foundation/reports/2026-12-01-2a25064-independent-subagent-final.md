# Relatório de avaliação independente — F01

- Feature: F01 — Foundation and Harness
- Data/hora: 2026-12-01 18:17 -03:00
- Commit avaliado: `2a25064e7b21ec52b9c250d371166adf804a4be7`
- Branch / PR: `main`, sem PR próprio
- Ferramenta e versão: OpenAI Codex; versão exata não exposta
- Modelo: GPT-6
- Ambiente: Windows 11, PowerShell 5.1, Git Bash e Docker Desktop com containers Linux; clone local limpo; Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7; Compose project `catraca-f01-eval-2a25064`, `WEB_PORT=18765`
- Versão/hash do contrato: `docs/features/F01-foundation/acceptance-contract.md`, SHA-256 `6FF86D8279ACBB059F7F35DCDE26734ED7CF9F69DE79166DC6CB5B0264697CF8`
- Avaliador: subagente em contexto separado do implementador; não alterei código, state, tasks nem relatórios existentes, e não criei commit.

## Itens

| ID | Comando/ação executada | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F01-C01 | Clone local limpo em `2a25064`; `COMPOSE_PROJECT_NAME=catraca-f01-eval-2a25064 bash scripts/up.sh`; `curl.exe -i http://localhost:18765/health/`; `docker compose ps` | Build, migrations, seed, web e health disponíveis sem runtime Python no host | `up.sh` terminou com exit 0. db, redis, web, worker e beat ficaram `healthy`. Health respondeu HTTP 200 e `{"status": "ok"}`. | PASS |
| F01-C02 | `docker compose exec -T web uv run python manage.py seed_local` duas vezes; Django `Client.login` para organizador A, organizador B e participante; teste `test_local_seed_is_idempotent_and_hashes_partner_key` na suite | Seed repetível sem duplicação; as três contas e chave local utilizáveis | As duas execuções imprimiram `Local seed is ready.`. Os três logins retornaram `True`. O teste de seed/key passou na suite final de 91 testes. Não registrei credenciais nem chave neste relatório. | PASS |
| F01-C03 | `bash scripts/down.sh`; `docker ps -a --filter 'name=catraca-f01-eval-2a25064'`; requisição HTTP à porta 18765; `bash scripts/up.sh` | Nenhum container/porta do projeto persiste; nova subida e seed funcionam | Down removeu containers e network. `docker ps` não listou containers do projeto; requisição à porta falhou (`WebException`). Re-up terminou com db, redis, web, worker e beat `healthy`. Volumes foram zerados somente durante a preparação da rodada limpa dos gates. | PASS |
| F01-C04 | `bash scripts/gates.sh`; no clone descartável, acrescentei `import sys` não usado a `apps/events/views.py` e rodei `bash scripts/gates.sh`; restaurei o arquivo; recriei o projeto isolado com volumes vazios e rodei `bash scripts/gates.sh` uma única vez, sem outras execuções de teste | Gates passam no estado válido e retornam código não zero após falha controlada | Falha controlada: exit 1 e Ruff apontou `E402` e `F401` para o import injetado antes de pytest; arquivo restaurado no clone. Rodada válida única: exit 0, Ruff `All checks passed!`, `156 files already formatted`, pytest `91 passed in 61.68s`. Uma tentativa anterior foi desconsiderada após suspeita de sessões concorrentes e o projeto isolado foi reinicializado antes da rodada válida. | PASS |
| F01-C05 | Revisão de `docs/architecture/contracts.md`, PRD, matriz de rastreabilidade, arquitetura e contratos F02–F07 | Contratos compartilhados coerentes para identidade, IDs, estados, dinheiro e interfaces consumidas | Revisão encontrou IDs opacos string, estados comuns de Event/Ticket, preço em integer cents, check-in separado do status, compra compartilhada e fronteiras de API/pagamento/cancelamento consistentes entre os artefatos lidos. | PASS |
| F01-C06 | Leitura de `AGENTS.md` | Responsabilidades, comandos, mapa de changes/contratos, segurança e limites localizáveis | O arquivo lista papéis, os comandos públicos, artefatos por feature e as restrições de segurança/escopo. | PASS |
| F01-C07 | Revisão do README e seções Entregável; execução dos comandos públicos no clone | Comandos, endereços, credenciais fictícias, mapa, decisões e links de PR presentes; comandos funcionam | README contém `up/down/gates`, URLs, credenciais locais fictícias, mapa de artefatos, decisões de stack/R07/gateway e links PR #1–#5. Up/down funcionaram; gates passou na rodada válida. | PASS |
| F01-C08 | Conferência de `docs/project-state.json`, template e relatórios apontados; `git log --format='%h %ad' --date=iso -- <path>` para cada relatório referenciado; `REPORT_DIFF_BASE=c4f768a2b6ce4d9fcc691c0baafc0e27a12d3280 REPORT_DIFF_HEAD=2a25064e7b21ec52b9c250d371166adf804a4be7 bash scripts/check-evaluation-report-immutability.sh` | State corresponde às evidências persistidas; paths existem; relatórios têm metadados/evidências e não mudaram após criação | Os sete paths no state existem e cada relatório aparece em exatamente um commit no `git log`, o commit de criação `4f4ab07`. O script imprimiu `Evaluation reports are immutable in the checked commit range.` e terminou com exit 0. No commit avaliado, F01 está `in_progress`/`FAIL` e aponta para o relatório anterior `11b239b`; isso corresponde à avaliação persistida mais recente naquele commit. Este novo relatório ainda não está commitado, portanto o state deverá ser atualizado depois para apontar para ele e seu resultado. | PASS |

## Veredito final

- Resultado: **PASS** — C01–C08 aprovados no commit avaliado.
- Limitação: os pré-requisitos do contrato especificam host Linux/macOS; a avaliação executou em host Windows com containers Linux. A compatibilidade do host Linux/macOS não foi exercitada.
- Após este relatório ser commitado, atualizar `docs/project-state.json` para apontar F01 para este relatório e para o resultado desta avaliação. Não sobrescrever este arquivo depois do commit; uma correção exige relatório novo.
