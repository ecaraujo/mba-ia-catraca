# Arquitetura conceitual — Catraca MVP

Status: proposta para implementação; deriva do brief em `docs/enunciado.md`.

## Forma e limites

Monólito modular Django, um banco PostgreSQL como autoridade transacional, templates server-side para participantes/organizadores e DRF apenas para o contrato parceiro. Apps lógicos: `identity`, `events`, `ticketing`, `payments`, `partner_api`, `reporting` (cancelamento integrado ao domínio de eventos/tickets). Vistas HTTP validam transporte e chamam casos de uso; regras de domínio não se duplicam entre web e API.

```text
Browser --> Django Views/Templates ----+
                                       +--> Application Services --> PostgreSQL
Partner --> DRF API ------------------+             |
                                                     +--> Outbox --> Celery/Redis --> Simulated Gateway
```

## Contratos de módulo

- **Identity:** principal autenticado com `id`, papel participant/organizer e identidade de propriedade; owner-scoped event access.
- **Events:** `id` string, `owner_id`, `name`, `starts_at`, `location`, `capacity`, `price_cents`, estado draft/published/cancelled, operações edit/publish/cancel e query sellable.
- **Ticketing:** `Ticket(id, event_id, participant_id nullable, buyer_email, code unique, status, price_cents, checked_in, created_at)`. Um pedido gera um ingresso. Web e parceiro chamam o mesmo `create_purchase`.
- **Payments:** attempt/outbox durável associado ao ticket; fila contém apenas ID/resultado simulado seguro, nunca PAN. Worker só altera ticket pending se evento/ticket seguem elegíveis.
- **Partner API:** camada adaptadora fixa; autenticação e ordem de validação conforme brief; delega os casos de uso acima.
- **Reporting:** query de leitura do estado oficial. Métricas sem cache no MVP para evitar dado obsoleto.

## Dados, integridade e valores

- Custom user model desde a primeira migration. Organizer accounts apenas seed.
- Event capacity `PositiveInteger`, price e ticket snapshot em `BigInteger`/inteiro cents; preço de form validado/conversão decimal exata.
- Ticket code único com constraint. Estado enum validado; `checked_in` independente de `status`.
- Índices por `(event_id, status)`, ticket code, owner/event e payment outbox state.
- Constraints garantem positivos, unicidade e relações; validações de domínio complementam constraints.
- Ocupação: `pending + confirmed`. Disponível: `capacity - occupied`; cancelled: zero. Declined/cancelled/refunded não ocupam vaga.
- Receita: soma de `price_cents` dos tickets `confirmed` (snapshot da compra); pending/refunded excluídos. Check-ins: confirmed e `checked_in=true`.

## Transações e concorrência

Compra: validar request/cartão antes da criação -> `atomic` -> lock linha Event -> confirmar published/not-cancelled -> contar ocupados -> recusar `sold_out` ou criar Ticket pending + PaymentAttempt/outbox -> commit -> publicar tarefa -> HTTP 202. Não chamar gateway dentro da transação.

Alteração de capacidade, resultado de gateway e cancelamento também usam lock order Event antes de Ticket. Capacity abaixo de ocupados é rejeitada no mesmo limite serializado. R07 é demonstrado em PostgreSQL real, com conexões independentes e requisições HTTP; duas rodadas em eventos novos, 30 concorrentes, exatamente 5x202 e 25x409.

## Pagamento, recuperação e cancelamento

Ticket + outbox são commitados juntos. Publicador após commit e reconciliador periódico tentam publicar tentativas não entregues; Celery/Redis transportam IDs, PostgreSQL é fonte da verdade. Worker idempotente guarda resultado e só faz transição condicional de pending. Gateway simulado usa os finais e atrasos exatos de F05; tempos reduzidos apenas em configuração de teste isolada.

Cancelamento transaciona evento para cancelled e atualiza pending->cancelled e confirmed->refunded com updates set-based; retorna após commit, medido para <=10s. Resposta tardia do gateway não pode sair de estado terminal. A compra verifica published/non-cancelled dentro da mesma transação e não pode vender após cancelamento comprometido.

## Segurança, erros e observabilidade

- Hash de senha Django, CSRF e sessões seguras; deny-by-default no backend; organizer query por owner; participante só acessa tickets próprios.
- API key parceira validada em todas as rotas, armazenada como hash; chave README é apenas para ambiente local.
- Nunca persistir/logar número completo de cartão; apenas cartões simulados. Configuração e secrets via ambiente.
- API mantém exatamente errors/status/ordem do brief. Formulários web apresentam validação segura sem revelar dados de terceiros.
- Logs estruturados mínimos com request ID, route, event/ticket IDs, gateway attempt ID e transições; remover senha, API key e PAN. Health checks para web, PostgreSQL, Redis e worker.

## Testes e integração

Unitários para regras e transições; integração PostgreSQL para invariantes/locks/outbox; contrato para rotas; autorização/IDOR; worker e pagamento; Playwright para fluxos UI; E2E do Fluxo do avaliador; gates em container. SQLite e mocks não substituem banco nos testes de integração/concorrência. Seed deve rodar repetidamente. Após todos PRs na main, executar o fluxo 1–18 em clone limpo.

## Diagramas

Fonte PlantUML em `docs/architecture/diagrams/catraca.puml`: context, containers, componentes, compra, pagamento assíncrono, concorrência, cancelamento, check-in e estados.
