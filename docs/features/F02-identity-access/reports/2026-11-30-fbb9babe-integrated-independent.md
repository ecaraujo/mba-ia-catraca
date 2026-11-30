# Avaliação complementar independente F02 — snapshot integrado

- **Feature:** F02 — Identity and Access
- **Data/hora:** 2026-11-30 13:31 UTC
- **Commit avaliado:** `fbb9babea5e2b281a638649f5b10daaf25e09641` (snapshot integrado da worktree F07; sem merge nesta avaliação)
- **Avaliador:** Codex, GPT-6 (submodelo não exposto neste contexto), contexto independente do implementador
- **Ambiente:** Windows PowerShell + Docker Desktop Linux containers; Docker Compose; projeto isolado `f02-integrated-20261130`; web em `http://127.0.0.1:18089`; Python 3.13.14, Django 5.2.19, PostgreSQL 17.12, Redis 8.4.7.
- **Contrato:** `docs/features/F02-identity-access/acceptance-contract.md`, versão presente no commit avaliado.
- **Veredito F02:** **PASS** — C01–C08 aprovados no produto integrado. A lista de eventos de organizador não tem endpoint/página dedicada neste snapshot; leitura e mutação por URL direta foram exercitadas e negadas para evento alheio.
- **Resultado dos gates integrados:** Ruff passou; 88 testes passaram e 2 falharam em pagamentos com Celery/Redis (`tests/test_payments.py`), fora do escopo funcional F02. Não trato a falha ampla de pagamentos como aprovação do gate geral.

## Ambiente e evidências comuns

1. `git rev-parse HEAD` → `fbb9babea5e2b281a638649f5b10daaf25e09641`. Antes da avaliação, `git status --short` já mostrava `M docs/project-state.json` e `?? docs/features/F07-cancellation-reporting/reports/`; estes arquivos preexistentes não foram alterados.
2. `$env:COMPOSE_PROJECT_NAME='f02-integrated-20261130'; $env:WEB_PORT='18089'; docker compose -p f02-integrated-20261130 up -d --build` → build e start concluídos. `docker compose ... ps` mostrou db, redis, web e worker saudáveis; beat saudável; web publicado em `0.0.0.0:18089->8000`.
3. `docker compose -p f02-integrated-20261130 logs --no-color web` → migrations `accounts`, `events`, `ticketing`, `payments` aplicadas e `Local seed is ready.`
4. `docker compose -p f02-integrated-20261130 --profile test run --rm tests` → `All checks passed!`, `128 files already formatted`; pytest coletou 90: **88 passed, 2 failed in 64.63s**. Falhas: `test_standard_delays_with_real_celery_worker_and_redis` (espera status terminal e dá `KeyError` ao não observar um ticket dentro do prazo) e `test_real_broker_interruption_recovers_from_database_outbox` (ticket permaneceu `pending` em vez de `confirmed`). Os testes de identidade e de gestão de eventos passaram nessa execução.
5. HTTP foi exercitado contra Gunicorn do Compose, com sessões/cookies e formulários CSRF reais. Foi criado no banco isolado um evento publicado de A com marcador `F02 ownership marker 771` e um ticket desse evento atribuído ao participante seed P2; os fixtures foram usados apenas para tornar verificáveis ownership e privacidade.
6. `docker compose ... logs web` também registra respostas observadas: `Not Found` nas tentativas de B, `Forbidden` na área organizadora para participante e `Forbidden (CSRF token missing)` na primeira tentativa de logout. O logout foi repetido com token CSRF renovado do formulário e teve sucesso; a primeira resposta 403 foi erro do probe, não do fluxo do produto.

## Resultado por item

| Item | Veredito | Ação, resultado esperado e evidência observada |
|---|---|---|
| F02-C01 | **PASS** | HTTP POST do formulário `/accounts/register/` com nome/e-mail/senha → **302** `/accounts/login/`; login por POST com e-mail em maiúsculas → **302** `/`; logout POST com token CSRF renovado → **302** `/accounts/login/`; novo GET `/tickets/` sem sessão → **302** `/accounts/login/?next=/tickets/`. A suíte também aprovou `test_playwright_registration_login_and_csrf_protected_logout`. |
| F02-C02 | **PASS** | POST de registro com e-mail inválido → **200**, formulário reexibido; POST duplicado (variação de caixa do e-mail já cadastrado) → **200** com erro de validação. Consulta dentro do container mostrou `password_hashed=True`; não foi armazenada em texto claro. O teste automatizado também verifica duplicidade, senha e `check_password`. |
| F02-C03 | **PASS** | O registro HTTP incluiu campo adulterado `role=organizer`; redirecionou como cadastro comum. Consulta PostgreSQL mostrou `eval_role=participant` e exatamente 2 contas organizer (seed). Não há fluxo público de criação de organizer. |
| F02-C04 | **PASS** | Com sessão de organizer B, GET `/organizer/events/evt_gokn4c3a38q4/` → **404**, sem o marcador do evento A; POST à mesma URL com dados de alteração → **404**, sem marcador. Consulta posterior confirmou `event_unchanged=True`. A inspeção de `apps/events/urls.py` não encontrou rota/página de lista de eventos de organizador; portanto não há listagem de terceiros exposta para acessar neste snapshot. `tests/test_event_management.py::test_management_url_is_scoped_to_owner` também passou. |
| F02-C05 | **PASS** | Visitante sem sessão GET na gestão do evento A → **302** para `/accounts/login/?next=...`; participante autenticado GET na mesma rota → **403**, sem marcador/dados de A. |
| F02-C06 | **PASS** | Inspeção de `apps/events/urls.py`/`views.py`: rotas de criar, ler/editar, publicar, cancelar e check-in estão sob `organizer_required`; lookup do evento é feito com `organizer_owned(..., request.user)` antes de ler/mutar. `/tickets/` exige login, exige papel participant e chama `participant_tickets(request.user)`, que filtra por `participant_owned`. `tests/test_identity_access.py` e `tests/test_event_management.py` passaram na suíte integrada. |
| F02-C07 | **PASS** | Com a sessão do participante seed P2, GET `/tickets/` → **200** e contém o marcador do evento/ticket atribuído a P2. Com P1 recém-cadastrado, GET `/tickets/?participant_id=1` → **200** sem marcador de P2. O parâmetro adulterado não muda o escopo; a rota não aceita identificador de participante/ticket na URL e a consulta backend filtra pelo usuário autenticado. |
| F02-C08 | **PASS** | Seed foi executada no startup. Logins HTTP dos organizers seed A e B e do participante seed retornaram **302** para a home, sem duplicar identidades. Consulta mostrou 2 organizers e a conta participante seed; teste `test_local_seed_is_idempotent_and_hashes_partner_key` passou nos gates. |

## Limites e riscos

- F02 passou no snapshot integrado avaliado. Isso não representa avaliação final do projeto em main nem elimina as duas falhas observadas nos testes de pagamento.
- Não existe lista de eventos do organizador registrada em `apps/events/urls.py`; a verificação de C04 cobre URL/leitura e mutação por ID direto, além da ausência de uma listagem capaz de expor eventos alheios.
- Não existe endpoint de ingressos com ID/participant ID; o teste de alteração de query confirmou que o escopo continua sendo o principal autenticado. A página de P2 foi usada como controle positivo para confirmar que o ticket fixture existia e era visível ao dono.
- A worktree já continha modificações em `docs/project-state.json` e um relatório de F07 não rastreado antes da avaliação. Nenhum deles foi modificado por este avaliador.

## Limpeza

O projeto `f02-integrated-20261130` foi encerrado com `docker compose -p f02-integrated-20261130 down`, removendo somente seus containers, rede e volumes.
