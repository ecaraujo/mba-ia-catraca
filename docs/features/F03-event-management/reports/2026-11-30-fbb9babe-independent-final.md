# Avaliação independente final F03 — snapshot integrado

- **Feature:** F03 Event Management
- **Data:** 2026-11-30, America/Sao_Paulo
- **Commit avaliado:** `fbb9babea5e2b281a638649f5b10daaf25e09641`
- **Branch:** `feature/f07-cancellation-reporting`
- **Ferramenta/modelo:** Codex, GPT-6
- **Ambiente desta rodada:** Docker Compose isolado `f03-final-20261130`, porta HTTP `18091`; PostgreSQL `postgres:17.12-alpine`, Redis `redis:8.4.7-alpine`; Python 3.13 no container.
- **Contrato:** `docs/features/F03-event-management/acceptance-contract.md` no commit avaliado.
- **Evidências complementares usadas:** relatório integrado C03–C05 em `docs/features/F03-event-management/reports/2026-11-30-fbb9babe-integrated-independent.md`; rodada isolada anterior em `C:\Fontes\catraca\.worktrees\f03\docs\features\F03-event-management\reports\2026-11-30-2f9ba94-independent.md`. Nenhum relatório anterior foi alterado.
- **Veredito global:** **PASS — C01 a C07 aprovados para este snapshot integrado.**

## Execução desta rodada

Subida limpa com migrations e seed:

```text
docker compose -p f03-final-20261130 --env-file .env up -d --build db redis web worker beat
```

Logs do web mostraram aplicação limpa de `events.0001_initial`, `ticketing.0001_initial`, `payments.0001_initial` e demais migrations. O entrypoint concluiu `Local seed is ready.` Os serviços PostgreSQL/Redis ficaram saudáveis e o web ficou healthy em `http://localhost:18091`.

Teste específico F03 executado no container:

```text
docker compose -p f03-final-20261130 --env-file .env run --rm --no-deps tests uv run pytest -q tests/test_event_management.py
...............                                                          [100%]
15 passed in 1.62s
```

As verificações funcionais de criação/edição/ownership foram requests com Django Test Client contra o web, usando o PostgreSQL real recém-migrado. Depois da avaliação, o Compose próprio foi encerrado com `docker compose -p f03-final-20261130 --env-file .env down --remove-orphans`.

## Veredito por item

| Item | Resultado | Evidência |
|---|---|---|
| **F03-C01 — R01** | **PASS** | POST de criação com data passada, capacidade zero, capacidade decimal e preço zero retornou formulário de erro (HTTP 200) e `Event.objects.filter(name=...)` retornou 0 para cada caso. Saída: `PAST 200 0`, `CAPACITY_ZERO 200 0`, `CAPACITY_DECIMAL 200 0`, `PRICE_ZERO 200 0`. Nenhum inválido persistiu. |
| **F03-C02 — R01** | **PASS** | Criação futura válida retornou 302 e persistiu `evt_xsizyxqbiz4l`, draft, data futura, local `Final Hall`, capacidade 5 e preço `2550` cents. Editar início para data passada retornou 200 e o timestamp armazenado permaneceu inalterado. Edição futura válida retornou 302 e persistiu nome/local atualizados, capacidade 6 e preço `3075` cents. Saída: `CREATE_VALID 302 evt_xsizyxqbiz4l draft 2026-12-10T16:37:00+00:00 Final Hall 5 2550`; `EDIT_PAST_REJECTED 200 2026-12-10T16:37:00+00:00`; `EDIT_VALID 302 F03 Final Edited Final Hall Updated 6 3075`. |
| **F03-C03 — R02** | **PASS** | Rodada complementar de mesmo commit: evento draft ausente da vitrine/API; depois do POST de publish, o mesmo evento apareceu na vitrine e em `GET /api/partner/events` HTTP 200. Respostas reais, ids, nomes e `availableSeats` estão no relatório complementar citado acima. |
| **F03-C04 — R03** | **PASS** | Rodada complementar de mesmo commit, PostgreSQL real e compras reais pela API: duas vagas ocupadas (pending no instante da edição) com capacidade 3; editar para capacidade 1 foi recusado e capacidade manteve 3; aumentar para 4 foi aceito. Depois, DB/API concordaram em capacidade 4, 3 ocupados e 1 disponível. Ver saídas `DB_TWO`, `REDUCE_BELOW_TWO_PENDING`, `INCREASE_AND_CHANGE_PRICE` e `FINAL_EVENT` no relatório complementar citado. |
| **F03-C05 — R03** | **PASS** | Rodada complementar de mesmo commit: duas compras antes da alteração persistiram snapshots de `2000` cents; depois da mudança do preço corrente para `3000` cents, uma terceira compra persistiu snapshot `3000`. Os três tickets e as respostas `GET /api/partner/tickets/{ticketId}` estão transcritos no relatório complementar citado. |
| **F03-C06 — R04 / R13** | **PASS** | Na URL de gestão do evento `evt_xsizyxqbiz4l`, A obteve 200 com o nome/dados; B recebeu 404 sem vazamento; participante recebeu 403 sem vazamento; visitante recebeu 302 para login sem conteúdo do evento. Saída: `A_OWNER 200 True`, `B_FOREIGN 404 False`, `PARTICIPANT 403 False`, `VISITOR 302 False`. |
| **F03-C07 — PRD-X02** | **PASS** | Em DB limpo, migrations aplicadas sem redefinir contratos; `showmigrations events ticketing payments partner_api` mostrou `[X] 0001_initial` para cada app. Seed criou 2 usuários organizer e 1 participant (`SEED_ROLES 2 1`). Criação real produziu ID string iniciado por `evt_`, estado draft, e campo capacity `PositiveIntegerField`; saída `EVENT_CONTRACT True draft 3075 PositiveIntegerField`. |

## Conclusão

Combinando a rodada desta execução (C01, C02, C06, C07 e 15 testes F03 aprovados) com a avaliação complementar no mesmo commit (C03, C04, C05 via API, UI de gestão e PostgreSQL real), todos os sete itens do contrato F03 passaram. Veredito final: **PASS para o commit `fbb9babea5e2b281a638649f5b10daaf25e09641`**. Não houve alteração de código, tasks, contrato, estado ou relatórios prévios; este arquivo é um relatório novo.
