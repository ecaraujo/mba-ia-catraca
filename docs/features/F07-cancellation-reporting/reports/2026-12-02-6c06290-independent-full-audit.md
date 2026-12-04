# Auditoria técnica e funcional independente — Catraca

- Escopo: auditoria integrada das regras R01–R13, harness, API de parceiros, segurança, OpenSpec, rastreabilidade e protocolo de avaliação F07-C11.
- Data/hora: 2026-12-02 14:57 -03:00.
- Commit avaliado: `6c06290b96d1ae5b3da591dab6dae04a6b7c531b` (`main`).
- Working tree: modificado. Há sete alterações não commitadas apenas em `AGENTS.md`, `docs/PRD.md`, contrato F07 e artefatos OpenSpec F07; nenhum código/configuração de execução foi alterado localmente. Resultados do harness também foram repetidos em clone limpo deste commit.
- Ferramenta/modelo: Codex, GPT-6.2.
- Ambiente: Windows 11, PowerShell 5.1, Git Bash e Docker Desktop 4.60.1 / Engine 29.2.0 Linux/amd64; Docker Compose 5.0.2; containers Python 3.13.14, Django 5.2.19, PostgreSQL 17.12, Redis 8.4.7. Não é execução em host Linux/macOS.
- Contrato F07 usado nesta auditoria: `docs/features/F07-cancellation-reporting/acceptance-contract.md`, SHA-256 `283F7DCCB3E1E186744D3EFE2FF242CF86F086F92EC2EB2B8E5140AB91161502` (versão local modificada, ainda não commitada).
- Contexto: avaliador desta sessão separado dos implementadores. Não corrigi aplicação, requisitos ou relatórios existentes; criei somente este relatório permanente.

## Inventário e comandos executados

| Verificação | Resultado observado |
|---|---|
| `git status --short --branch`; `git rev-parse HEAD` | `main`, HEAD `6c06290…`; sete arquivos documentais modificados. Nenhuma mudança local em `apps/`, `config/`, testes, Docker ou dependências. |
| Histórico / ancestry | Commits avaliados em F01–F06 são ancestrais de HEAD. Relatórios e mudanças anteriores preservados. |
| `openspec list`; `openspec list --specs` | Sete changes reportadas completas; `list --specs` respondeu `No specs found` (as specs existem dentro das changes ativas, enquanto `openspec/specs/` não contém specs principais). |
| `openspec validate --all --strict` | Exit 0; 7 changes validadas, 0 falhas. Validação estrutural, não prova funcional. |
| `bash scripts/up.sh` em Compose isolado | Exit 0; db, Redis, web, worker e beat ficaram saudáveis; migrations e seed concluídas. Projeto `catraca-audit-6c06290`, porta 18786. |
| `bash scripts/gates.sh` no checkout | Exit 0; Ruff passou, 174 arquivos formatados, 96 testes passaram em 53,75 s. PostgreSQL/Redis reais em containers. |
| Clone local limpo de HEAD; `up.sh`, `gates.sh`, `down.sh` | Clone em TEMP iniciou todos serviços saudáveis; Ruff passou, 174 arquivos formatados, 96 testes passaram em 64,78 s; `down.sh` removeu containers e rede. Clone temporário removido. |
| Teardown dos dois projetos isolados | Nenhum container ou volume com os nomes de auditoria restou; porta 18786 sem resposta. Nenhum projeto Compose preexistente foi atingido. |

## Evidência funcional R01–R13

| Regra | Verificação e evidência | Resultado |
|---|---|---|
| R01 | `tests/test_event_management.py` no gate: campos, data passada, capacidade/preço inválidos, criação e edição; relatório F03 independente em `2026-12-02-433a11d-independent.md`. | PASS por testes e evidência F03. |
| R02 | Gate e F03/F06: draft/publicação e visibilidade; requests de listagem API executados no fluxo F07 histórico. | PASS. |
| R03 | Gate cobre redução/aumento de lotação e preço snapshot; relatório F03 observou tickets pending/confirmed e declined em PostgreSQL. | PASS. |
| R04 | Testes de gestão/ownership, páginas individuais e controles no backend; relatório F03. | PASS. |
| R05 | Gate de ticketing/cancelamento e consultas de disponibilidade; as duas cargas R07 abaixo deixaram 5/5 ocupadas e zero disponíveis. | PASS. |
| R06 | Gate de ticketing/pagamentos e API HTTP real: compras aceitas como pending e respostas de transporte independentes do worker. | PASS. |
| R07 | Duas rodadas HTTP independentes, cada uma com 30 POST concorrentes a evento novo de capacidade 5, serviço Gunicorn e PostgreSQL do Compose. Rodada 1 `evt_n0ajtqtnmqms`: 5×202, 25×409; rodada 2 `evt_s77rd8kju4a1`: 5×202, 25×409. Todos os 409 tinham `error=sold_out`; latência máxima observada por rodada 1571 ms e 627 ms. Consulta ao PostgreSQL após cada rodada: ocupados 5, capacidade 5, disponíveis 0. | PASS — cenário obrigatório repetido em dois eventos. |
| R08 | Gate inclui `test_standard_delays_with_real_celery_worker_and_redis`; código do teste desativa `PAYMENT_TEST_MODE`, mede respostas e aguarda até 42 s para 0003/0004. Testes validam 0001–0004, cartão inválido, liberação de vaga, idempotência e recuperação. Relatório F07 anterior também registrou fluxo real de cancelamento com resposta lenta após 45 s. | PASS por execução do teste de worker/Redis e evidência manual anterior; não repeti cada cartão manualmente nesta rodada. |
| R09 | Gate `tests/test_ticketing.py` e `tests/test_identity_access.py`; cobertura de código único, lista do participante e isolamento. | PASS por testes. |
| R10 | Gate de check-in valida precedência/mensagens; implementação consulta evento/ticket sob locks e `checked_in` é boolean separado do status. Relatórios F04/F07 registram fluxo de UI/API. | PASS por testes e evidência anterior. |
| R11 | Gate de cancelamento cobre estados terminais, SLA, idempotência e gateway tardio; `cancel_event` e worker serializam por Event. Relatório F07 independente `2026-12-02-bcea404-independent.md` registra compra lenta real, cancelamento e consulta após 45 s. | PASS por testes e evidência anterior no código de produção inalterado desde bcea404. |
| R12 | Gate de reporting testa agregação cross-channel, preço snapshot, check-in e estorno; relatório F07 anterior registra valores persistidos e apresentados no painel. | PASS por testes e evidência anterior. |
| R13 | Gate F02/F03/F07 cobre papéis, queries owner-scoped, acesso direto/IDOR e tickets de participantes; autorização é aplicada no backend. | PASS por testes e relatórios independentes. |

### API parceira — chamadas feitas nesta auditoria

Contra `http://localhost:18786` durante a execução isolada:

| Ação | HTTP e corpo observado | Resultado |
|---|---|---|
| `GET /api/partner/events` sem chave | 401 `{"error":"unauthorized"}` | PASS |
| `GET /api/partner/tickets/not-real` sem chave | 401 `{"error":"unauthorized"}` | PASS |
| `POST /api/partner/events/not-real/purchases` com JSON truncado | 422 `{"error":"invalid_request"}` | PASS: precede lookup do evento |
| Mesmo POST com e-mail/cartão inválidos e evento inexistente | 422 `{"error":"invalid_request"}` | PASS: corpo precede disponibilidade |
| POST concorrentes das duas rodadas | 202 e 409 `sold_out`, conforme R07 | PASS |

A suíte atual contém cobertura das três rotas e da precedência de erros. Não repeti nesta auditoria todos os shapes de sucesso/erros de cada rota via HTTP manual.

## F07-C01–C12 e avaliação independente

| Item | Veredito | Evidência / lacuna |
|---|---|---|
| C01–C09 | PASS | Testes integrados atuais passaram. O relatório independente F07 de `bcea404` contém execução UI/API, cancelamento lento real, SLA, painel e isolamento; diff de `bcea404` até HEAD não contém alterações de produção. |
| C10 | FAIL / não demonstrado | O clone limpo deste commit passou `up`, gates e `down`, mas não executei integralmente o Fluxo do avaliador 1–18 nesse clone. Gates e testes isolados não substituem essa execução exigida pelo contrato. |
| C11 — pré-auditoria F01–F06 | FAIL | Reports apontados para F02–F06 têm PASS e commits ancestrais de HEAD. F01 também tem relatório PASS, mas o próprio contrato F01 e relatório registram que a pré-condição Linux/macOS não foi atendida e deixam F01 `in_progress`; `project-state.json` marca F01 `approved`, sem blocker. Relatório, contrato e estado não são coerentes. O host disponível nesta rodada também é Windows. |
| C11 — estado F07 | FAIL | `project-state.json` aponta F07 para o relatório de `755e4eb` com FAIL, embora exista relatório F07 posterior de `bcea404`; o ponteiro está desatualizado. O protocolo C11 alterado localmente não está commitado. |
| C11 — reconciliação pós-commit | PENDENTE / não executada | O relatório desta auditoria ainda não foi commitado. A política proíbe commits nesta avaliação; logo, não pude verificar imutabilidade do relatório novo nem executar a reconciliação pós-commit que depende dele. |
| C12 | PASS | README relaciona PR #1/F05 e #3/F06. GitHub confirma ambos fechados e mergeados na `main`. Os quatro commits listados no README foram verificados localmente: primeiro F05 `2bf3de3` em 27/11 21:18 -03; último F05 `c0d2b31` em 30/11 18:16 -03; primeiro F06 `3bbfbc4` em 30/11 17:09 -03; último F06 `7899023` em 30/11 18:14 -03. Os heads dos dois PRs são ancestrais de HEAD, e os intervalos se sobrepõem. |

## Rastreabilidade, arquitetura, segurança e harness

- A matriz `docs/traceability.md` referencia R01–R13, critérios PRD, requirements OpenSpec e contratos; lista 12 arestas cross-feature e contrato verificador por aresta. O PRD tem sete features e waves, incluindo a Wave 3 paralela; README relaciona PRs e commits. Não encontrei ciclo no grafo descrito.
- OpenSpec tem proposal/design/spec/tasks nas sete changes; `validate --all --strict` passou. `openspec list --specs` não encontra specs mainline, mas isso não equivale a ausência das specs contidas nas changes.
- Arquitetura observada: monólito Django modular; web e API chamam `create_pending_ticket`; PostgreSQL é autoridade e `select_for_update` no evento serializa reserva/edição/cancelamento/pagamento. Celery/Redis recebe tentativa persistida após commit. O gate usa PostgreSQL real, sem SQLite para validar concorrência.
- Segurança inspecionada: senha via `set_password`; autorização owner-scoped no backend; middleware CSRF ativo para navegador; exceção CSRF localizada no POST da API autenticada por chave; chave parceira é comparada por digest em tempo constante; `PaymentAttempt` guarda apenas `card_final`, decisão e atraso, sem PAN. `.env.example` contém apenas valores explicitamente locais/fictícios; README declara credenciais seed e chave local. Varredura textual/histórico não encontrou evidência de credencial real, mas não foi executado scanner dedicado de segredos ou de advisories de dependências.
- Harness Docker: bootstrap, health checks, seed/migrations, Ruff, formatter e pytest foram verificados tanto no checkout quanto em clone limpo. `down.sh` remove containers/rede e libera portas; os volumes são preservados pelo comando público conforme README. Volumes dos projetos temporários desta auditoria foram removidos explicitamente.
- Diferenças classificadas: bloqueios de aceitação — C10 e C11; falha documental — F01 aprovado no state apesar do próprio report/contrato exigir evidência Linux/macOS; dívida de estado — ponteiro F07 desatualizado; limitação de auditoria — sem scanner dedicado de vulnerabilidades e sem fluxo 1–18 completo. Não encontrei falha funcional nos testes executados nem risco arquitetural que contradiga diretamente o enunciado.

## Veredito final

**FAIL — auditoria integrada não aprovada.** R01–R13 passaram nos testes/inspeções executados e as duas rodadas R07 passaram com PostgreSQL real. O produto não recebe PASS global porque F07-C10 não foi exercitado pelo fluxo integral em clone limpo, C11 falha por divergência F01/state e ponteiro F07 desatualizado, e a reconciliação de imutabilidade pós-commit ainda não pode ocorrer. A avaliação não declara conformidade do host Linux/macOS.

Limitações: o anexo do pedido termina no meio da seção 10 (“commit aval…”); usei o escopo completo disponível em `docs/enunciado.md`, contratos e OpenSpec. Não alterei state nem relatórios anteriores. Correções e reconciliação permanecem para o integrador; uma reprovação posterior deve gerar novo relatório.
