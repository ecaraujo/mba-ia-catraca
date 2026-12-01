# Suplemento de avaliação independente — F01-C04

- Feature: F01 — Foundation and Harness
- Data/hora: 2026-12-01 17:50 -03:00
- Commit avaliado: 11b239b810d52b7726204116d85fc90f3a21f1e6
- Branch: clone temporário limpo de main
- Ferramenta/modelo: OpenAI Codex, GPT-6; versão exata não exposta no contexto
- Ambiente: Windows 11, Git Bash, Docker Desktop Linux; clone temporário .eval-clean-11b239b-a77d; Compose project catraca_eval_11b239b_clone_a77d
- Contrato: F01 acceptance-contract.md SHA-256 6FF86D8279ACBB059F7F35DCDE26734ED7CF9F69DE79166DC6CB5B0264697CF8
- Avaliador: mesmo subagente independente; complemento ao relatório principal de F01 no mesmo commit

## F01-C04 — falha controlada

| Ação | Esperado | Obtido / evidência | Veredito |
|---|---|---|---|
| No clone temporário, acrescentei import sys não utilizado em apps/events/views.py; executei bash scripts/gates.sh com COMPOSE_PROJECT_NAME=catraca_eval_11b239b_clone_a77d e WEB_PORT=18764. Depois restaurei o arquivo com git checkout -- apps/events/views.py e verifiquei git status/diff. | Gates retornam código diferente de zero ao haver falha controlada; o clone volta ao estado tracked original. | scripts/gates.sh saiu com código 1; Ruff apontou F401 em apps/events/views.py:1 (“sys imported but unused”) antes de pytest. Após restauração, git diff de apps/events/views.py ficou vazio e git status não mostrou modificações tracked. Nenhum arquivo do checkout principal foi tocado. | PASS |

## Veredito

- F01-C04: PASS neste suplemento.
- F01 no commit 11b239b continua FAIL por F01-C08, registrada no relatório principal: state não referencia esta avaliação e imutabilidade pós-commit ainda não pode ser demonstrada. Este suplemento não atualiza nem substitui o relatório principal.
- Clone temporário e recursos do Compose foram removidos após a verificação.
