# Avaliação complementar independente F03 — snapshot integrado

- **Feature:** F03 Event Management (complemento para integrações F04/F06)
- **Data:** 2026-11-30, America/Sao_Paulo
- **Commit avaliado:** `fbb9babea5e2b281a638649f5b10daaf25e09641`
- **Branch:** `feature/f07-cancellation-reporting`
- **Ferramenta/modelo:** Codex, GPT-6
- **Ambiente:** Windows/WSL2 host; Docker Compose isolado `f03-integrated-20261130`, HTTP `localhost:18090`, PostgreSQL `postgres:17.12-alpine`, Redis `redis:8.4.7-alpine`.
- **Contrato avaliado:** F03 `docs/features/F03-event-management/acceptance-contract.md` presente no snapshot integrado.
- **Escopo desta rodada:** evidência complementar de C03, C04 e C05. C01, C02, C06 e C07 não foram reavaliados nesta rodada. O relatório anterior de avaliação isolada permanece inalterado.
- **Veredito complementar:** **PASS para C03, C04 e C05 neste snapshot integrado.**

## Ambiente e evidência de integração

Comando de subida:

```text
docker compose -p f03-integrated-20261130 --env-file .env up -d --build
```

Resultado observado: containers exclusivos de PostgreSQL, Redis, web, worker e beat; DB/Redis saudáveis; web healthy em `localhost:18090`; seed local aplicada. `showmigrations` confirmou migrations aplicadas para `events`, `ticketing`, `payments` e `partner_api` (além de accounts/auth/sessions). Uma consulta executada dentro do container web retornou `connection.vendor == postgresql`.

O evento de controle foi criado e publicado pela rota de gestão com Django Test Client dentro do container, conectado ao PostgreSQL. O POST de criação redirecionou para sua URL de gestão; em seguida houve POST de publicação. Evidência:

```text
CREATE 302 /organizer/events/evt_2wq68h2urkzg/
EVENT evt_2wq68h2urkzg published 2 1000
PUBLISH 302 published
```

O identificador tem prefixo `evt_`; após publicação, o estado era `published`, capacidade 2 e preço 1000 cents para R$10,00. A criação de draft observada diretamente está documentada em C03 com o evento complementar.

## F03-C03 — visibilidade draft/publicado

**Resultado: PASS.** O segundo evento de controle foi criado como draft. A vitrine via Test Client não continha seu nome. A API parceira real foi consultada por HTTP com a chave local, sem expor a chave na saída do relatório:

```text
DRAFT_CREATE 302 evt_jaumsljm1glr draft
ANON_STOREFRONT_DRAFT False
API_LIST_BEFORE HTTP 200 [{"id": "evt_2wq68h2urkzg", "name": "F03 Integrated Capacity Price Eval", "startsAt": "2026-12-10T22:33:00+00:00", "priceCents": 3000, "availableSeats": 1}]
```

Após `POST /organizer/events/evt_jaumsljm1glr/publish/` como Organizador A, o estado observado foi `published`; a vitrine passou a conter o evento e a chamada HTTP real à API retornou 200 incluindo o mesmo ID, nome e `availableSeats` 5:

```text
PUBLISH_CONTROL 302 published evt_jaumsljm1glr
ANON_STOREFRONT_PUBLISHED True
API_LIST_AFTER HTTP 200 [{"id": "evt_2wq68h2urkzg", ...}, {"id": "evt_jaumsljm1glr", "name": "F03 Draft Visibility Complement", "startsAt": "2026-12-20T16:34:00+00:00", "priceCents": 4500, "availableSeats": 5}]
```

## F03-C04 — lotação com tickets ocupados

**Resultado: PASS.** Duas compras parceiras HTTP reais para o evento `evt_2wq68h2urkzg`, então publicado, capacidade 3 e preço 2000 cents, retornaram HTTP 202 com tickets `pending`. Cartões simulados usaram o cenário de resposta lenta (`final 0003`); o número completo não é reproduzido aqui. Consulta ao DB após as duas respostas confirmou ocupação 2 e ambos tickets pendentes:

```text
PURCHASE_ONE HTTP 202 ticketId=tkt_e054ddce70b5 status=pending code=H5JHX9E2
PURCHASE_TWO HTTP 202 ticketId=tkt_519ea8e915ec status=pending code=23TS57T7
DB_TWO 3 2000 2 [('pending', 2000), ('pending', 2000)]
```

Como Organizadora A, foi enviado POST da interface de edição com capacidade 1, abaixo das duas vagas ocupadas. O formulário retornou 200 (reapresentação com erro), e o estado no banco continuou em capacidade 3, ocupação 2, tickets pendentes 2. Em seguida, aumentar para 4 e alterar o preço para R$30,00 retornou redirect de sucesso e persistiu as mudanças:

```text
REDUCE_BELOW_TWO_PENDING 200 3 2 2
INCREASE_AND_CHANGE_PRICE 302 4 3000 2
```

Uma consulta final ao PostgreSQL mostrou três tickets ocupando 3 das 4 vagas e disponibilidade 1; `available_seats()` e a listagem API retornaram o mesmo valor:

```text
FINAL_EVENT evt_2wq68h2urkzg published 4 3000 occupied 3 available 1
API_LIST_AFTER ... "priceCents": 3000, "availableSeats": 1 ...
```

Isso comprova a recusa de redução abaixo de pending+confirmed e o aumento de capacidade com cálculo coerente de disponibilidade, usando PostgreSQL real e requests HTTP/API.

## F03-C05 — snapshot de preço por compra

**Resultado: PASS.** As duas primeiras compras foram criadas antes da edição e persistiram `price_cents=2000`. Após a edição do evento para 3000 cents, uma terceira compra HTTP pela API retornou 202 e persistiu snapshot de 3000 cents. A leitura posterior do PostgreSQL e a consulta dos três tickets pela API confirmaram os snapshots/status:

```text
PURCHASE_THREE HTTP 202 ticketId=tkt_85e2d2a9f69f status=pending code=8PBZA5MV
TICKETS [('tkt_e054ddce70b5', 'confirmed', 2000), ('tkt_519ea8e915ec', 'confirmed', 2000), ('tkt_85e2d2a9f69f', 'pending', 3000)]
GET_TICKET tkt_e054ddce70b5 evt_2wq68h2urkzg confirmed checkedIn=False
GET_TICKET tkt_519ea8e915ec evt_2wq68h2urkzg confirmed checkedIn=False
GET_TICKET tkt_85e2d2a9f69f evt_2wq68h2urkzg pending checkedIn=False
```

Assim, tickets anteriores preservaram o preço de 2000 cents depois da mudança, e a compra posterior usou o novo preço de 3000 cents. Os dois pagamentos antigos completaram a aprovação assíncrona durante a coleta; o preço persistido e a contagem de ocupação permaneceram os observados. O terceiro seguia pending no registro final.

## Comandos e encerramento

As operações HTTP foram feitas por `Invoke-RestMethod`/`Invoke-WebRequest` em `localhost:18090`, com rotas parceiras `GET /api/partner/events`, `POST /api/partner/events/{eventId}/purchases`, `GET /api/partner/tickets/{ticketId}` e POST da gestão testado por Django Test Client no container web. As consultas de estado e snapshots foram feitas com Django ORM dentro do mesmo container sobre PostgreSQL.

O Compose usado nesta rodada foi encerrado com `docker compose -p f03-integrated-20261130 --env-file .env down --remove-orphans`. Nenhum código, task, contrato, state ou relatório anterior foi alterado; somente este relatório complementar foi criado.
