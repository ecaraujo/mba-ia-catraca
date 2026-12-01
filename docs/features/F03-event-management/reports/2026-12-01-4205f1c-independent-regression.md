# Avaliação independente — F03, regressão de edição

- **Data/hora:** 2026-12-01 18:29 BRT (21:29 UTC)
- **Commit avaliado:** `4205f1cf0f11e0c99ef8dcdbd3adb95ffae552a2`
- **Branch:** `main`
- **Clone:** `.eval-f03-4205f1c`, criado limpo e confirmado no SHA acima antes dos testes.
- **Ferramenta/modelo:** Codex, GPT-6; sessão independente do implementador.
- **Ambiente:** host Windows/PowerShell, Docker Desktop 4.60.1 / Engine 29.2.0; Linux amd64 em containers, Python 3.13.14, Django 5.2.19, PostgreSQL 17.12-alpine, Redis 8.4.7-alpine, pytest 9.2.0.
- **Contrato F03:** SHA-256 `258398847541B76C0A04FE9261E9A872B1CE4191A377B8D28B08FFBFA867C721`.

## Veredictos por item

| Item | Ação executada e resultado observado | Veredito |
|---|---|---|
| F03-C01 | POSTs à rota de criação com início passado, capacidade `0`, capacidade `1.5` e preço `0`; todos retornaram HTTP 200 com formulário inválido, `persisted=False` e contagem inalterada. | PASS |
| F03-C02 | Criação válida via POST retornou 302, salvou evento draft com início futuro e campos esperados. Edição válida também retornou 302; persistiu início futuro, nome/local, capacidade `6` e preço `2550` cents. No probe focado da regressão, GET exibiu `starts_at` existente como `2027-01-05T18:27`; POST sem mudar esse valor e alterando lotação/preço salvou exatamente `starts_at=2027-01-05T18:27`, capacidade `7` e preço `15000` cents. | PASS |
| F03-C03 | Antes da publicação, o evento draft estava ausente da vitrine e de `GET /api/partner/events`; publicação retornou 302 e o evento passou a aparecer em ambas as consultas (API 200). | PASS |
| F03-C04 | Duas compras criaram ocupação real em PostgreSQL. Com ocupação 2 e capacidade 6, reduzir para 1 foi rejeitado e a capacidade permaneceu 6; aumentar para 8 foi aceito. Disponibilidade observada: 6. | PASS |
| F03-C05 | Uma compra antes e outra depois da mudança de preço persistiram snapshots `2550` e `3000` cents, respectivamente. | PASS |
| F03-C06 | A URL de gestão respondeu 200 para o proprietário; 404 para outro organizador sem vazar o nome; 403 para participante e 302 para visitante. | PASS |
| F03-C07 | Em volumes novos, migrations `accounts.0001`, `accounts.0002` e `events.0001` apareceram aplicadas (`[X]`). Seed tinha 2 organizers e 1 participant. Evento criado recebeu ID iniciado por `evt_` e começou como `draft`. Health check HTTP: `200 {"status":"ok"}`. | PASS |

## Execuções e evidências

- A tentativa de `bash scripts/up.sh` falhou no host: WSL não encontrou `/bin/bash`. Para manter o ambiente no clone e seguir o harness, executei `docker compose build` e `docker compose up -d` diretamente, com projeto `catraca-eval-f03-4205f1c` e porta `18045`; PostgreSQL, Redis, web, worker e beat ficaram healthy.
- `docker compose --profile test build tests` construiu a imagem de teste.
- `docker compose run --rm --no-deps tests`: `All checks passed!`; `158 files already formatted`; `92 passed in 49.72s`.
- `docker compose run --rm --no-deps tests uv run pytest -q tests/test_event_management.py`: `16 passed in 2.50s`, incluindo `test_management_form_preserves_start_time_when_editing`.
- O probe adicional usou `manage.py shell` e Django Test Client contra o banco PostgreSQL recém-migrado; conferiu o HTML do input, submeteu a edição sem mudar o início e releu os campos persistidos.
- Não houve alteração no código, OpenSpec, estado ou relatórios prévios. Não fiz commit.
- Removi containers, rede e volumes do projeto exclusivo (`docker compose down --volumes --remove-orphans`); `docker compose ps` e filtro dos volumes do projeto ficaram vazios. O clone temporário também foi removido após salvar este relatório.

## Conclusão

- **Resultado:** PASS — F03-C01 a F03-C07 aprovados no commit `4205f1cf0f11e0c99ef8dcdbd3adb95ffae552a2`.
- **Regressão priorizada:** aprovada. Editar capacidade e preço sem mudar o campo `starts_at` mantém o início persistido e atualiza os outros campos corretamente.
- **Limitação:** os scripts Bash públicos não puderam ser chamados literalmente no host Windows; seus serviços e gates foram executados por comandos Docker Compose equivalentes, usando containers Linux e PostgreSQL real.
