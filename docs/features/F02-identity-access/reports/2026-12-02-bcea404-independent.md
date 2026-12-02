# Relatório de avaliação independente — F02 Identity and Access

- Data/hora: 2026-12-02 14:24 UTC (11:24 -03:00)
- Commit avaliado: `bcea4043cc64890b66820d3456fba604a6b495fd`
- Ferramenta/modelo: Codex, GPT-6.2
- Ambiente: Windows host, Docker Desktop Linux Engine; Docker 29.2.0, Compose 5.0.2; containers Linux amd64, Python 3.13.14, Django 5.2.19, PostgreSQL 17.12, pytest 9.2.0. Projeto isolado `catraca_eval_f02f03_bcea404`.
- Contrato: `docs/features/F02-identity-access/acceptance-contract.md`
- Avaliador em sessão/contexto separado do implementador; nenhuma implementação corrigida.

## Execuções

- `docker compose -p catraca_eval_f02f03_bcea404 --profile test build tests` — imagem construída.
- `docker compose -p catraca_eval_f02f03_bcea404 up -d --wait db redis` — PostgreSQL e Redis healthy.
- `docker compose -p catraca_eval_f02f03_bcea404 run --rm --no-deps tests uv run pytest tests/test_identity_access.py tests/test_event_management.py -q` — `26 passed in 16.66s`.
- `docker compose -p catraca_eval_f02f03_bcea404 run --rm --no-deps tests uv run pytest -q` — `95 passed in 55.09s`.
- Os gates do container reportaram `All checks passed!` e `326 files already formatted` (ruff check e format check).
- Tentativa inicial com projeto Compose compartilhado falhou por banco `test_catraca` já existente/em uso; reexecução no projeto exclusivo acima passou. O wrapper `bash scripts/gates.sh` não iniciou porque o host não dispõe de `/bin/bash`; foram executadas as etapas Compose do harness diretamente.

## Itens do contrato

| ID | Ação e evidência observada | Resultado | Veredito |
|---|---|---|---|
| F02-C01 | Playwright em `test_playwright_registration_login_and_csrf_protected_logout`: registro e login; botão “Sair” visível na vitrine e em “Meus ingressos”; clique envia o formulário POST com CSRF, termina na tela de login. Teste passou na execução focada. | Fluxo observável concluiu e encerrou sessão. | PASS |
| F02-C02 | `test_registration_normalizes_email_hashes_password_and_never_accepts_role` e `test_registration_rejects_invalid_email_and_weak_password` passaram. Confirmam normalização, duplicidade rejeitada, senha hash e erro para dados inválidos. | Sem duplicação; senha não fica em texto claro. | PASS |
| F02-C03 | Mesmo teste de registro enviou `role=organizer`; usuário persistido ficou `participant`. Rotas de accounts expõem registro/login/logout, sem endpoint de criação de organizer. | O produto não cria organizer via registro público. | PASS |
| F02-C04 | `test_management_url_is_scoped_to_owner` passou: organizer diferente recebe 404 no POST ao URL direto; corpo não contém título privado e o evento permanece inalterado. `test_organizer_event_list_only_shows_owned_events` também passou. | Sem divulgação ou mutação cruzada. | PASS |
| F02-C05 | `test_organizer_required_redirects_anonymous_and_denies_participant` e `test_management_url_is_scoped_to_owner` passaram: visitante redirecionado e participante recebe 403 sem conteúdo de gestão. | Acesso negado no backend. | PASS |
| F02-C06 | Revisei views/rotas: rotas de gestão usam `organizer_required`; acesso ao objeto/lista passa por `organizer_owned`. Testes de helper, URL direto e lista passaram. | Autorização não depende somente dos templates. | PASS |
| F02-C07 | `test_purchase_snapshots_price_and_participant_list_is_private` passou na suíte completa e confirma que `participant_tickets(other)` retorna lista vazia. A tentativa por URL/ID alterado no endpoint web de ingressos não foi exercitada. | Privacidade do query/service comprovada; cenário de URL do contrato não verificado. | FAIL (not verified) |
| F02-C08 | `test_local_seed_is_idempotent_and_hashes_partner_key` passou e verifica A/B/participante seedados duas vezes; `test_login_normalizes_email_allows_seeded_roles_and_logout_is_post_only` passou para papéis participant e organizer. | Seed idempotente e autenticação de ambos os papéis demonstradas. | PASS |

## Veredito

**FAIL — 7/8 itens aprovados.** F02-C07 requer tentativa HTTP/URL com identificador de outro participante; a evidência disponível prova o filtro de domínio, não esse cenário de interface.
