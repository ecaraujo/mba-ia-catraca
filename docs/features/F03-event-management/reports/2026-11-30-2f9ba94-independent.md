# Avaliação independente F03

- **Feature:** F03 Event Management
- **Data/hora:** 2026-11-30 (UTC; horário local America/Sao_Paulo)
- **Commit avaliado:** `2f9ba94f8a6cec52105c08042fc9638d2e233a13`
- **Branch:** `feature/f03-event-management`
- **Ferramenta/modelo:** Codex, GPT-6
- **Ambiente:** Windows host; Docker Compose isolado `f03-eval-20261130`, porta HTTP `18083`, PostgreSQL `postgres:17.12-alpine`, Redis `redis:8.4.7-alpine`.
- **Contrato:** `docs/features/F03-event-management/acceptance-contract.md` no commit avaliado.
- **Veredito geral:** **FAIL**. C01, C02, C06 e C07 passaram. C03 falhou parcialmente porque a rota de listagem parceira retorna 404. C04 e C05 não podem ser demonstrados neste commit: os apps/modelos de tickets, compras e pagamentos de F04/F05 não estão presentes; o serviço F03 retorna ocupação zero quando o modelo `ticketing.Ticket` não existe.

## Evidência do ambiente e comandos

Subida limpa do projeto isolado:

```text
docker compose -p f03-eval-20261130 --env-file .env up -d --build db redis web worker
```

Resultado observado: imagens web/worker construídas; containers PostgreSQL e Redis iniciados e saudáveis; web aplicou migrations `accounts`, `auth`, `contenttypes`, `events`, `partner_api`, `sessions`; seed local executada (`Local seed is ready.`); Gunicorn iniciou. `web` ficou healthy em `http://localhost:18083/health/`. IDs `evt_` e estados definidos no contrato compartilhado foram inspecionados no modelo e migration.

Suíte específica e suíte completa, executadas no serviço de testes em container:

```text
docker compose -p f03-eval-20261130 --env-file .env run --rm --no-deps tests uv run pytest -q tests/test_event_management.py
...............                                                          [100%]
15 passed in 2.70s

docker compose -p f03-eval-20261130 --env-file .env run --rm --no-deps tests uv run pytest -q
.............................                                            [100%]
29 passed in 14.55s
```

Os gates padrão foram iniciados via perfil `test`; Ruff reportou `All checks passed!` e formatação reportou `97 files already formatted`. A execução inicial do `docker compose run` ficou ativa além do limite da chamada; o container foi inspecionado e concluiu com sucesso. O comando `down` isolado foi executado no final; não foram removidos volumes de outros projetos.

As verificações HTTP abaixo foram executadas via Django Test Client dentro do container `web`, contra o PostgreSQL do Compose; `HTTP_HOST=localhost` foi usado. Evidência resumida literal:

```text
CREATE 302 /organizer/events/evt_m2r8hhw9itpf/
EVENT evt_m2r8hhw9itpf draft 2 1234
STOREFRONT_DRAFT False
PUBLISH 302
STOREFRONT_PUBLISHED True
OWNER_MANAGE 200 True
OTHER_MANAGE 404 False
PARTICIPANT_MANAGE 403 False
ANON_MANAGE 302
INVALID_CAPACITY 200 1
PAST_CREATE 200 0
CAPACITY_ZERO 200 0
PRICE_ZERO 200 0
EDIT_VALID 302 Eval F03 edited New Place 3 1500
Not Found: /api/partner/events
PARTNER_EVENTS_HTTP 404
```

`INVALID_CAPACITY 200 1` significa que o formulário reapresentou erro (HTTP 200) e a quantidade do evento válido preexistente permaneceu 1; não houve persistência do registro inválido.

## Resultado por item do contrato

| Item | Resultado | Evidência observada |
|---|---|---|
| **F03-C01** | **PASS** | POST de criação com data passada, capacidade 0 e preço 0 retornou formulário (200) sem persistir nenhum dos nomes inválidos (`0` registros em cada consulta). A capacidade decimal `1.5` também retornou formulário sem criar registro (`INVALID_CAPACITY 200 1`, contagem do registro válido de controle). Os testes `test_event_form_rejects_invalid_values` e a constraint/migration também passaram na suíte F03. |
| **F03-C02** | **PASS** | Criação válida retornou 302 para URL própria; registro persistido como `draft`, capacidade 2 e `price_cents=1234` para `12.34`. Edição para data futura, nome/local novos, capacidade 3 e preço 15.00 retornou 302 e persistiu `capacity=3`, `price_cents=1500`. Coberto também por 15 testes da feature e suíte total. |
| **F03-C03** | **FAIL (parcial)** | Storefront excluiu draft (`False`) e incluiu published (`True`) após publicação. A rota API parceira exigida pelo item não está disponível: `GET /api/partner/events` retornou 404. Logo não foi comprovado o requisito de ambas as consultas. |
| **F03-C04** | **BLOCKED / não aprovado** | Não foi possível criar tickets ocupando vagas: o checkout não contém `apps/ticketing/models.py`, migration ou endpoint de compra; as migrations aplicadas tampouco incluem ticketing. `occupied_ticket_count` trata `LookupError` do modelo como zero. A redução abaixo de pending+confirmed e aumento com disponibilidade coerente não foram verificáveis. O teste unitário existente usa monkeypatch de contagem, não prova integração com tickets/PostgreSQL. |
| **F03-C05** | **BLOCKED / não aprovado** | Este checkout não contém modelo/fluxo de compra Ticket ou snapshot de preço. A edição do preço corrente foi verificada (valor de evento alterado para 1500 cents), mas não existem duas compras/tickets para comparar snapshot antigo e novo. Não há evidência de preservação histórica. |
| **F03-C06** | **PASS** | Na mesma URL de evento: proprietário A obteve 200 e conteúdo do evento; organizador B obteve 404 sem conteúdo; participante obteve 403 sem conteúdo; visitante recebeu 302 para login. Tentativa inválida manteve dados sem alteração. |
| **F03-C07** | **PASS** | Subida com banco/volumes novos aplicou migration `events.0001_initial` e demais migrations; seed concluiu. Criado ID real `evt_m2r8hhw9itpf` (prefixo `evt_`, opaco/string), estado inicial `draft`, compatíveis com `docs/architecture/contracts.md`. A migration contém chaves e valores cents, sem redefinir o contrato compartilhado. |

## Limites e conclusão

Não executei compras API/web nem tentei substituir componentes F04/F05 ausentes. A inexistência desses componentes impede aprovar C04/C05 e o lado parceiro de C03; testes isolados com mocks não foram considerados prova desses itens. O relatório avalia somente o commit indicado. Resultado final **FAIL**, sem alteração de código, testes, tasks, state ou contrato durante a avaliação.
