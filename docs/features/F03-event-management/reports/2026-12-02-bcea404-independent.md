# Relatório de avaliação independente — F03 Event Management

- Data/hora: 2026-12-02 14:24 UTC (11:24 -03:00)
- Commit avaliado: `bcea4043cc64890b66820d3456fba604a6b495fd`
- Ferramenta/modelo: Codex, GPT-6.2
- Ambiente: Windows host, Docker Desktop Linux Engine; Docker 29.2.0, Compose 5.0.2; containers Linux amd64, Python 3.13.14, Django 5.2.19, PostgreSQL 17.12, pytest 9.2.0. Projeto isolado `catraca_eval_f02f03_bcea404`.
- Contrato: `docs/features/F03-event-management/acceptance-contract.md`
- Avaliador em sessão/contexto separado do implementador; nenhuma implementação corrigida.

## Execuções e evidência comum

- `docker compose -p catraca_eval_f02f03_bcea404 --profile test build tests` — imagem construída.
- `docker compose -p catraca_eval_f02f03_bcea404 up -d --wait db redis` — PostgreSQL e Redis healthy.
- `docker compose -p catraca_eval_f02f03_bcea404 run --rm --no-deps tests uv run pytest tests/test_identity_access.py tests/test_event_management.py -q` — `26 passed in 16.66s`.
- `docker compose -p catraca_eval_f02f03_bcea404 run --rm --no-deps tests uv run pytest -q` — `95 passed in 55.09s`.
- Gates: `All checks passed!`; `326 files already formatted`.
- O wrapper `bash scripts/gates.sh` não iniciou por ausência de `/bin/bash` no host; etapas Docker foram executadas diretamente. Uma tentativa anterior em outro projeto Compose falhou por conflito de `test_catraca`; execução final usou o nome exclusivo informado acima.

## Itens do contrato

| ID | Ação e evidência observada | Resultado | Veredito |
|---|---|---|---|
| F03-C01 | `test_event_form_rejects_invalid_values` passou com data passada, capacidade zero/fracionária, preço não positivo e campos obrigatórios vazios. | Form rejeita dados inválidos. | PASS |
| F03-C02 | `test_event_form_converts_price_exactly`, `test_publish_and_edit_lifecycle` e `test_management_form_preserves_start_time_when_editing` passaram; cobrem criação/edição válida, início futuro e preço em cents. | Evento válido persiste com campos esperados. | PASS |
| F03-C03 | `test_storefront_only_renders_published_events` e `test_public_query_only_returns_published` passaram; a suíte completa também passou nos testes de contrato da API parceira. | Draft fica fora da vitrine/query pública e published é exposto. | PASS |
| F03-C04 | `test_capacity_cannot_drop_below_occupied_tickets` passou, rejeitando redução e aceitando aumento; o teste substitui `occupied_ticket_count` por mock (3), sem criar tickets ocupantes reais. | Regra do serviço coberta, cenário contratual com tickets reais não verificado. | FAIL (not verified) |
| F03-C05 | `test_purchase_snapshots_price_and_participant_list_is_private` passou: ticket existente conserva 1250 cents após evento mudar para 2500. A suíte completa também passou. | Snapshot de preço preservado. | PASS |
| F03-C06 | `test_management_url_is_scoped_to_owner` passou: owner recebe página, outro organizer recebe 404 sem título privado, participante recebe 403 e visitante 302; POST cruzado não altera evento. | URL de gestão é exclusiva do owner. | PASS |
| F03-C07 | Migrações foram aplicadas na DB PostgreSQL da suíte; `test_identifier_and_draft_defaults` passou para ID `evt_` e estado draft; `test_local_seed_is_idempotent_and_hashes_partner_key` passou. | Compatibilidade de ID/estado, migração e seed demonstradas em testes. | PASS |
| F03-C08 | `test_organizer_event_list_only_shows_owned_events` e `test_organizer_event_list_rejects_non_organizers` passaram: cada organizer vê somente seu evento; participante recebe 403 e visitante 302. | Lista segregada com negação de não-organizadores. | PASS |

## Veredito

**FAIL — 7/8 itens aprovados.** F03-C04 precisa de evidência usando tickets pendentes/confirmados reais ocupando capacidade, sem substituir a contagem por mock.
