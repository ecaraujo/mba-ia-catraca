# Avaliação complementar independente — F01

- Feature: F01 — Foundation and Harness
- Data/hora (timezone): 2026-11-30 10:21:22 -03:00
- Commit avaliado: `8a8c557fbbc1a43cf214bc7286b521eb087d3da5`
- Branch: `main`
- Ferramenta/modelo: OpenAI Codex, GPT-6.2; contexto independente do implementador
- Ambiente: Windows 11, PowerShell e Git Bash `C:\Program Files\Git\bin\bash.exe`; Docker Desktop Linux engine. Projeto Compose isolado `f01-eval-20261130-gitbash`, `WEB_PORT=18081`. Imagens: Python 3.13.14, PostgreSQL 17.12 Alpine, Redis 8.4.7 Alpine.
- Contrato: SHA-256 `6FF86D8279ACBB059F7F35DCDE26734ED7CF9F69DE79166DC6CB5B0264697CF8`.
- Escopo: complemento ao relatório `2026-11-30-8a8c557-independent.md`; este arquivo não o substitui. Não alterei implementação, state, tasks ou contrato. Não fiz commit.

## Itens

| ID | Ação/comando executado | Esperado | Evidência real | Veredito |
|---|---|---|---|---|
| F01-C01 | PowerShell: `$env:COMPOSE_PROJECT_NAME='f01-eval-20261130-gitbash'; $env:WEB_PORT='18081'; & 'C:\Program Files\Git\bin\bash.exe' scripts/up.sh` | Comando público inicia stack, migra, semeia e espera health. | Exit 0. Saída final: `db: healthy`, `redis: healthy`, `web: healthy`, `worker: healthy`, `Catraca is ready at http://localhost:18081`. Endpoint `GET /health/`: HTTP 200, `{"status": "ok"}`. | PASS |
| F01-C02 | Duas vezes `docker compose exec -T web uv run python manage.py seed_local`; depois Django shell consulta contagem/digest sem imprimir chave: `PartnerAPIKey` ativa com label `local-evaluator`, comparando `key_digest` com `PartnerAPIKey.digest(os.environ['CATRACA_PARTNER_API_KEY'])`. | Seed sem duplicatas; três contas utilizáveis e fake partner key presente/valida. | Duas saídas `Local seed is ready.`; consulta das três contas no ciclo anterior: uma por endereço e `check_password=True`. Nesta execução: `active_key_count= 1 digest_matches_seed_value= True`. A key é armazenada como digest SHA-256. | PASS |
| F01-C03 | Executados `scripts/down.sh` e novo `scripts/up.sh`, ambos via Git Bash, com o mesmo projeto/porta; após cada down `docker compose ps -a`, labels dos recursos e listener 18081. | Down remove containers/rede e libera porta; up seguinte volta saudável com seed. | `scripts/down.sh` exit 0; containers e rede do projeto ausentes e listener em 18081 ausente. Segundo `scripts/up.sh` exit 0 e reportou DB/Redis/web/worker healthy. Segundo down removeu containers e rede. Volumes foram preservados pelo down público e, após o ciclo, removidos com `docker compose down --volumes --remove-orphans` no projeto isolado; listagens finais por label vazias. | PASS |
| F01-C04 | PowerShell: `$env:COMPOSE_PROJECT_NAME='f01-eval-20261130-gitbash'; $env:WEB_PORT='18081'; & 'C:\Program Files\Git\bin\bash.exe' scripts/gates.sh` | Gates executam em container e passam. | Exit 0; `All checks passed!`; `83 files already formatted`; pytest coletou 7, resultado `7 passed in 1.21s`. | PASS |
| F01-C05 | Revisão documental dos contratos compartilhados, spec F01, PRD, traceability e contratos F02–F07 (conforme relatório complementar anterior). | Contratos comuns coerentes e referenciados. | Os artefatos fixam atores/ownership, IDs, estados, cents, interfaces de compra e pagamento e ownership por feature. Gates F01 passaram. Esta revisão não demonstra integrações futuras em runtime. | PASS |
| F01-C06 | Leitura de `AGENTS.md`. | Handoff, comandos, mapa e limites encontráveis. | O arquivo lista features, changes, contratos, papéis, comandos e restrições. | PASS |
| F01-C07 | Leitura do README e comparação com brief; `git status --short --branch`; leitura dos campos `pullRequest` do state. | README traz artefatos e links reais das PRs paralelas; comandos documentados executáveis. | Comandos públicos agora foram executados via Git Bash com sucesso. README cobre URLs, fake credentials, mapa de artefatos e decisões, mas declara que os links de PR serão incluídos quando existirem. State tem `pullRequest: null` para F01/F02/F03 e README não contém URLs reais de PR. Requisito de entrega por PR permanece pendente. | FAIL |
| F01-C08 | `git ls-files 'docs/features/*/reports/*'`; inspeção de `docs/project-state.json`, template e workflow; listagem de `docs/features/F01-foundation/reports`. | State referencia evidência mais recente e imutabilidade do relatório é demonstrada por commit/CI. | Antes deste complemento, nenhum relatório estava tracked. Agora existem dois arquivos locais de relatório, nenhum commitado. State ainda tem F01 `evaluatedCommit`, `latestEvaluationResult` e `latestEvaluationReport` nulos; não o editei segundo o escopo recebido. Não há evidência temporal de imutabilidade ou execução do CI sobre commit destes relatórios. | FAIL |

## Portabilidade dos scripts

`bash -n` nos arquivos `scripts/*.sh` via Git Bash retornou `bash_syntax=all scripts/*.sh passed`. Os scripts usam Bash (`#!/usr/bin/env bash`, `set -euo pipefail`, `source`, `[[ ]]`, `BASH_SOURCE`); não são scripts POSIX `sh`. A execução real em Git Bash confirma funcionamento neste host Windows. A sintaxe e comandos são compatíveis com Bash, mas esta avaliação não executou os scripts em Linux ou macOS e não declara esses hosts testados. O README documenta Linux/macOS e Bash como pré-requisitos.

`config/urls.py` deste commit registra apenas `/health/`; não há rota parceira no checkout avaliado. A validade do segredo foi conferida no nível da seed/modelo e digest, sem afirmar autenticação HTTP; as rotas são atribuídas a F06 pelo contrato F01.

## Veredito complementar

- Resultado desta execução: **FAIL** (6 PASS, 2 FAIL: C07, C08).
- O C02 antes não estava integralmente provado; este complemento verifica agora o digest ativo da chave contra o segredo injetado no container sem exibi-lo.
- O F01 ainda não passa integralmente por falta de PRs reais e de state/report imutável commitado. A ausência de teste em Linux/macOS é limitação de ambiente, não prova de falha nesses sistemas.
- Limpeza final: removidos apenas containers, rede e volumes rotulados pelo Compose project `f01-eval-20261130-gitbash`; listagens finais desses recursos estavam vazias.
