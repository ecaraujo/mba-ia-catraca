# F06 — API de parceiros

## Contrato exposto

- `GET /api/partner/events`
- `POST /api/partner/events/{eventId}/purchases`
- `GET /api/partner/tickets/{ticketId}`
- Todas as rotas exigem `X-Api-Key`; a seed local configura `catraca-partner-local-key` e o banco armazena somente seu SHA-256.
- Payloads, campos, status e erros são os definidos em `docs/enunciado.md` e `docs/architecture/contracts.md`.

## Fronteiras de integração

- Eventos e disponibilidade são lidos por `sellable_events()` e pelo contador canônico de tickets.
- Compras usam `create_pending_ticket(PurchaseCommand(..., participant_id=None, ...))`, compartilhado com a vitrine e integrado ao outbox F05.
- Consulta e check-in usam `ticketing.Ticket`, sem filtrar por canal de origem.
- A autenticação ocorre antes da leitura/validação do corpo; nenhuma chave ou PAN é registrado em log.
- Cancelamento e painel pertencem à F07. O teste cross-feature que comprova esses dois destinos permanece pendente até F07 e será fechado na integração.

## Validação automatizada executada

`bash scripts/gates.sh` executa Ruff, formatação e a suíte completa em containers. A suíte específica da API está em `tests/test_partner_api.py`; não representa avaliação independente nem substitui o fluxo de `docs/enunciado.md`.
