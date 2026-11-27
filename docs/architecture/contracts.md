# Contratos compartilhados de integração

Fonte canônica dos contratos técnicos congelados por F01 antes das waves. Feature não redefine nomes, estados ou significado; evolução exige mudança coordenada no PRD, specs e contratos envolvidos.

## Identidade e ownership

- Principal: `User(id, email, name, role, is_active)`; `role` ∈ `participant | organizer`.
- Organizer vem da seed e é proprietário por `owner_id = User.id`; toda leitura/escrita de gestão é escopada no backend.
- Participant purchase associa `participant_id`; partner purchase deixa `participant_id = null` e mantém `buyer_email`.
- IDs de Event e Ticket são strings opacas com prefixos `evt_` e `tkt_`; não interpretar IDs como autorização.

## Helpers de autorização (F02 fornece)

- `organizer_required`: anônimo é redirecionado ao login; usuário autenticado sem papel organizer recebe 403.
- `organizer_owned(queryset, user)`: para organizer autenticado, filtra por `owner_id=user.id`; para qualquer outro principal, retorna `queryset.none()`.
- `participant_owned(queryset, user)`: para participant autenticado, filtra por `participant_id=user.id`; para qualquer outro principal, retorna `queryset.none()`.
- F03 usa `organizer_required` em rotas de gestão e `organizer_owned` para lista, leitura e mutação de eventos. F04 usa `participant_owned` para consultas de ingressos.
- Views e templates não substituem o escopo da queryset; lookup por ID de objeto protegido ocorre somente depois do filtro de ownership.

## Evento e ingresso

- `Event`: `id`, `owner_id`, `name`, `starts_at` (timezone-aware), `location`, `capacity` (int >=1), `price_cents` (int >0), `status`.
- `EventStatus`: `draft -> published -> cancelled`; cancelled é terminal. Draft não é vendável; apenas published e não cancelled aparece em listagens e vende.
- `Ticket`: `id`, `event_id`, `participant_id` opcional, `buyer_email`, `code` único, `status`, `price_cents` snapshot de compra, `checked_in` boolean independente e `created_at`.
- `TicketStatus`: `pending`, `confirmed`, `declined`, `cancelled`, `refunded`. Occupancy inclui pending+confirmed; declined/cancelled/refunded não ocupam. Check-in não altera status.
- Moeda é sempre integer cents no domínio/DB/API; formulários em reais convertem por decimal exato. Float é proibido.

## Integração do inventário de tickets (F03/F04)

- F04 implementa o modelo canônico como `ticketing.Ticket`, com FK `event` para `events.Event` e os campos/estados definidos acima.
- Ao validar redução de capacidade, F03 conta somente tickets `pending` e `confirmed` desse modelo. Tickets `declined`, `cancelled` e `refunded` não ocupam vagas.

## Caso de uso compartilhado de compra

- Command conceitual: `PurchaseCommand(event_id: str, buyer_email: str, participant_id: UUID | null, card_number: str)`.
- Entrada HTTP parceira continua exatamente `{ "buyerEmail": ..., "cardNumber": ... }`; web compõe o mesmo command com o principal participante.
- Resultado síncrono: `PurchaseResult(ticket_id: str, code: str, status: "pending")`; o adapter API responde HTTP 202 e a UI mostra pending. Nenhum canal espera o gateway.
- Transação: validar request/card shape -> lock Event row -> validar published/not cancelled -> contar pending+confirmed -> recusar sold_out ou inserir Ticket pending com `price_cents` e PaymentAttempt/outbox -> commit. Publicar trabalho após commit.
- Nenhum PAN inteiro é persistido, enviado em fila ou logado. Somente cartão simulado.

## Pagamento e cancelamento

- Outbox/PaymentAttempt associa `id`, ticket, estado de dispatch, chave idempotente e dados simulados sem PAN. Worker transporta somente attempt ID.
- Resultado idempotente: apenas Ticket ainda pending pode tornar-se confirmed/declined se evento ainda não cancelled. Declined libera vaga.
- Cancelamento transacional, lock order sempre Event antes de Ticket: Event->cancelled, pending->cancelled, confirmed->refunded; resposta tardia não altera terminal state.
- Contrato é independente de Celery API concreta; PostgreSQL segue autoridade, Redis só transporta trabalho.

## API externa fixa

- `GET /api/partner/events`: 200 `[{id,name,startsAt,priceCents,availableSeats}]`, published e não cancelled.
- `POST /api/partner/events/{eventId}/purchases`: auth `X-Api-Key`; validação após auth: body/e-mail/cartão inválido -> 422 `invalid_request`; event missing/draft/cancelled -> 404 `event_not_available`; sold out -> 409 `sold_out`; sucesso -> 202 `{ticketId,code,status:"pending"}`.
- `GET /api/partner/tickets/{ticketId}`: 200 `{ticketId,code,eventId,status,checkedIn}`; missing -> 404 `ticket_not_found`.
- Nas três rotas, chave ausente/inválida -> 401 `{"error":"unauthorized"}`.
- `PartnerAPIKey` persiste somente SHA-256 digest da chave local. O raw local key aparece apenas em `.env` não versionado, `.env.example` fictício e README como exige o brief.

## Relatórios

Dashboard usa Ticket table comum: confirmed inclui check-ins; pending é pending; check-ins = confirmed AND checked_in; disponibilidade = capacity - pending - confirmed ou zero se cancelado; receita = soma `price_cents` apenas de confirmed; estornados = refunded. Vendas partner/web têm tratamento idêntico.
