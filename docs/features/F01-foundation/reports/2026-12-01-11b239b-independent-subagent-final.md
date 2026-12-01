# Relatório de avaliação independente — F01

- Feature: F01 — Foundation and Harness
- Data/hora: 2026-12-01 17:49:32 -03:00
- Commit avaliado: 11b239b810d52b7726204116d85fc90f3a21f1e6
- Branch: main
- Ferramenta/modelo: OpenAI Codex, GPT-6; versão exata não exposta no contexto
- Ambiente: Windows 11/PowerShell 5.1, Git Bash e Docker Desktop Linux; clone limpo local do commit; Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7; Compose project catraca_eval_11b239b_clone_a77d, WEB_PORT=18764
- Contrato: acceptance-contract.md, SHA-256 6FF86D8279ACBB059F7F35DCDE26734ED7CF9F69DE79166DC6CB5B0264697CF8
- Avaliador: subagente em contexto separado do implementador; sem correções, sem alteração de tasks/state/código e sem commit

## Itens

| ID | Ação/comando | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F01-C01 | No clone limpo: bash scripts/up.sh; health checks do Compose | Subida, migrations/seed e web healthy sem Python no host | Exit 0; db, redis, web, worker e beat reported healthy; pronto em http://localhost:18764. | PASS |
| F01-C02 | seed_local executado duas vezes; login web com organizer A, organizer B e participante da seed | Seed repetível, três identidades e chave local válidas | Duas saídas “Local seed is ready.”; logins A, B e participante da seed redirecionaram para /. A chave local foi usada nas chamadas autenticadas F06; não foi registrada neste relatório. | PASS |
| F01-C03 | bash scripts/down.sh; docker compose ps -a; curl /health; novo bash scripts/up.sh | Sem containers/porta após down e subida seguinte saudável | Down removeu containers e rede próprios; ps vazio; curl à porta 18764 falhou com HTTP 000. Up seguinte terminou com db/redis/web/worker/beat healthy. | PASS |
| F01-C04 | bash scripts/gates.sh no clone limpo | Gates passam e falha controlada retorna nonzero | Ruff “All checks passed!”, 140 arquivos formatados, pytest 91 passed em 53.34s. Não injetei falha controlada, pois isso alteraria arquivos de código fora do escopo desta avaliação. | FAIL |
| F01-C05 | Leitura do brief, contratos compartilhados, PRD, matriz, specs e contratos F02–F07 | Campos, estados, dinheiro e interfaces coerentes | IDs string, estados, cents, compra compartilhada e limites por módulo são coerentes entre docs/architecture/contracts.md e contratos avaliados; gates passam. | PASS |
| F01-C06 | Leitura de AGENTS.md | Papéis, comandos, mapa e limites localizáveis | AGENTS.md contém comandos, mapa canônico, responsabilidades, segurança e restrições. | PASS |
| F01-C07 | README e comandos públicos; verificação GitHub dos PRs F05/F06 | URLs, credenciais locais, artefatos e PRs reais documentados; comandos executáveis | README lista comandos/URLs/mapa/credenciais fake e PRs #1–#5. up/gates/down executaram no clone; PR #1 e #3 foram confirmados como merged no GitHub. Linux/macOS não foram testados. | PASS |
| F01-C08 | Inspeção de docs/project-state.json e histórico/arquivos de relatórios | State atual e evidência imutável commitada; reports com metadados | State ainda aponta F01 para commit 8a8c557 e F02–F07 para fbb9babe; não aponta para esta avaliação do HEAD 11b239b. Este relatório é novo e ainda não commitado, portanto imutabilidade pós-commit não pode ser demonstrada. | FAIL |

## Veredito final

- Resultado: FAIL (C04 e C08).
- C04 não incluiu injeção de falha controlada; C08 requer reconciliar state e commitar os relatórios antes de demonstrar imutabilidade.
- Limitação: host de avaliação foi Windows; a execução em Linux/macOS permanece sem prova. Recursos Compose próprios foram removidos com down --volumes --remove-orphans após a avaliação.
