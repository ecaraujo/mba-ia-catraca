# Reconciliação pós-commit C11 — F01–F07

- Data: 2026-12-04 (America/Sao_Paulo)
- Auditor: OpenAI Codex, contexto integrador
- Tipo: reconciliação separada e somente leitura; não é avaliação independente de feature
- Commit de `main` verificado: `79e97b2309304f2bd2e7c1a0bcc8a31a57835cf0`
- Estado: `docs/project-state.json` integrado pelo PR #10
- Relatório F07: `docs/features/F07-cancellation-reporting/reports/2026-12-04-6e8260b-independent.md`, integrado pelo PR #9

## Procedimento e resultado

No snapshot `origin/main` em `79e97b2`, consultei `docs/project-state.json`, verifiquei a existência dos caminhos dos relatórios com `git cat-file -e origin/main:<caminho>`, confirmei a ancestralidade de cada `evaluatedCommit` com `git merge-base --is-ancestor <sha> origin/main` e contei os vereditos por item nos relatórios apontados pelo estado.

| Feature | Estado/result. | Itens PASS | FAIL | Relatório mais recente presente em main | Commit avaliado ancestral de main | Bloqueios |
|---|---|---:|---:|---|---|---:|
| F01 | approved / PASS | 8 | 0 | Sim | Sim | 0 |
| F02 | approved / PASS | 8 | 0 | Sim | Sim | 0 |
| F03 | approved / PASS | 8 | 0 | Sim | Sim | 0 |
| F04 | approved / PASS | 10 | 0 | Sim | Sim | 0 |
| F05 | approved / PASS | 9 | 0 | Sim | Sim | 0 |
| F06 | approved / PASS | 9 | 0 | Sim | Sim | 0 |
| F07 | approved / PASS | 12 | 0 | Sim | Sim | 0 |

Resultado: as sete entradas do estado apontam para seus relatórios mais recentes existentes; todos os itens registrados nesses relatórios são PASS; todos os commits avaliados são ancestrais do `main`; todos os vetores de bloqueios estão vazios. Para F07, o PR #9 integrou o relatório de 12/12 PASS e o PR #10 atualizou o estado, sem editar o relatório de avaliação.

## Imutabilidade e gates integrados

- PR #10, execução do job `gates` `145093532537` (run `47348249677`): status success; intervalo reportado literalmente no log `REPORT_DIFF_BASE=8652cb10164c25c767602f136e40bcaac57032b9` e `REPORT_DIFF_HEAD=9c629ec80aba1b71a1b24a42993177d797ea8381`; saída `Evaluation reports are immutable in the checked commit range.`
- PR #10, execução do job `gates` `145093678094` (run `47348291400`): status success; repetiu o gate de imutabilidade no mesmo intervalo do PR.
- Pós-merge em `main`, run de gates `47348942382`, job `145095960214` (push no commit verificado): status success; `All checks passed!`, `183 files already formatted`, `96 passed in 42.29s`; checker com base `8652cb10164c25c767602f136e40bcaac57032b9` e head `79e97b2309304f2bd2e7c1a0bcc8a31a57835cf0`, saída `Evaluation reports are immutable in the checked commit range.`
- Pós-merge em `main`, lifecycle Linux run `47348942519`, job `145095959852`: status success; harness iniciou serviços saudáveis, rodou gates (`96 passed in 43.97s`) e concluiu o ciclo de lifecycle.

## Veredito da reconciliação

**PASS — C11 pós-commit reconciliado para F01–F07** no commit `79e97b2309304f2bd2e7c1a0bcc8a31a57835cf0`. Esta evidência é posterior à integração do relatório F07 e do estado, e fica fora do diretório `reports/` para preservar a imutabilidade dos relatórios de avaliação.
