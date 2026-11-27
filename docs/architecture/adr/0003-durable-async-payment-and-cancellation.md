# ADR-0003: Outbox durável e estados monotônicos

- **Status:** Aceito para o MVP
- **Contexto:** compra precisa responder sem gateway; Celery/Redis podem falhar entre commit e publish; cancelamento tem SLA de 10s e respostas do gateway podem chegar depois.
- **Decisão:** persistir tentativa/outbox junto ao ticket pending; publicar após commit e reconciliar pendências; processar de forma idempotente; cancelar em uma transação set-based e impedir transição de estado terminal.
- **Alternativas:** publicar antes do commit (task pode não encontrar ticket), usar apenas `on_commit` (janela de perda), chamar gateway síncrono (viola resposta imediata), agendar cancelamento assíncrono sem aguardar (viola prazo observável).
- **Consequências:** PostgreSQL guarda intenção e estado; Redis é transporte; lock order Event→Ticket é transversal; testes cobrem worker/broker indisponível, duplicação e resposta tardia.
