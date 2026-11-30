# Relatório de avaliação independente integrada — F05

- Feature: F05 — Asynchronous Payment Processing
- Data/hora: 2026-11-30 10:42 BRT (2026-11-30 13:42 UTC)
- Commit avaliado: fbb9babea5e2b281a638649f5b10daaf25e09641
- Branch: feature/f07-cancellation-reporting
- Ferramenta/modelo: Codex, GPT-6
- Ambiente: avaliador independente; host Windows, containers Linux; Compose project f05-integrated-20261130; web localhost:18093; PostgreSQL postgres:17.12-alpine; Redis 8.4.7-alpine; worker Celery e beat reais.
- Contrato F05: docs/features/F05-payment-processing/acceptance-contract.md; SHA-256 AA0FFA329D88244615198E33D3F622A16011B7F159FA8570488D7F85AE68BA1D.
- Escopo: snapshot integrado. Nenhum código, task, contrato ou estado foi alterado; nenhum commit foi criado. O relatório F05 anterior foi preservado.

## Itens

| ID | Comando/ação executada | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F05-C01 | Via urllib no container web, POST HTTP para /api/partner/events/<event>/purchases com cartão inválido de 15 dígitos; verificadas compras por e-mail, dump PostgreSQL, valores Redis e logs em memória. | Rejeição antes de Ticket/PaymentAttempt; nenhum PAN completo em banco, fila ou logs. | HTTP 422 {"error":"invalid_request"}; Ticket para o buyer inválido: 0. Varreduras: database_full_pan_match=False, redis full_pan_match=False (8 valores examinados), logs_full_pan_match=False. Os cartões completos não foram impressos nem registrados no relatório. | PASS |
| F05-C02 | Compras HTTP na API parceira em modo padrão, finais 0001 e 0002; consultados timestamps PostgreSQL e logs worker. | 0001 aprovado e 0002 recusado em 2–5 s. | 0001 202 pending; criado 13:35:49.367831Z, concluído 13:35:52.416726Z (~3.049 s), ticket confirmed. 0002 202 pending; criado 13:35:49.958652Z, concluído 13:35:52.982905Z (~3.024 s), ticket declined. Ambos attempts completed. | PASS |
| F05-C03 | Compras HTTP na API parceira em modo padrão, finais 0003 e 0004; worker consumiu pela fila Redis. | 0003 aprovado e 0004 recusado em 30–40 s. | 0003 202 pending; criado 13:35:49.977331Z, concluído 13:36:24.996200Z (~35.019 s), ticket confirmed. 0004 202 pending; criado 13:35:49.996830Z, concluído 13:36:25.044774Z (~35.048 s), ticket declined. Attempts completed. Logs do worker registraram execução real. | PASS |
| F05-C04 | Compra HTTP na API parceira com outro final válido (0005), modo padrão. | Declined em 2–5 s. | 202 pending; criado 13:35:50.028839Z, concluído 13:35:53.051415Z (~3.023 s); ticket declined, attempt completed. | PASS |
| F05-C05 | POST HTTP real (urllib no container) de cartão lento 0003; medidos resposta e listagem GET /api/partner/events imediatamente, antes de 30 s. | Resposta pending rápida; seat reservado enquanto processa. | POST respondeu 202, JSON status=pending, em 0.018 s (ticket tkt_2507c9e4afbb). Inventário da capacidade 10 caiu para availableSeats=5 após as cinco compras de timing; os cinco tickets ainda estavam pending na consulta. | PASS |
| F05-C06 | Consultas HTTP de tickets e estado/inventário PostgreSQL após resultados, incluindo compra confirmada recuperada após broker outage. | Approved→confirmed/ocupado; declined→declined e vaga liberada. | Evento de timing, capacidade 10: estados finais confirmed, declined, confirmed, declined, declined, confirmed; available_seats=7. As recusas não contam como ocupação; as três aprovações contam. GET de ticket retornou os status correspondentes. | PASS |
| F05-C07 | Parado Redis com docker compose stop redis; compra HTTP durante a interrupção; confirmado attempt queued sem dispatch; Redis restaurado; worker reiniciado; reconciliação de beat e tarefas Celery observadas. | Intent durável após commit e recuperação sem perder compra ou produzir efeito duplicado. | Durante outage, POST respondeu 202 pending (tkt_cbede21f0446); log web: Payment dispatch deferred; attempt_id=pay_62e67e8f0aa8 error_type=OperationalError; PostgreSQL: queued, dispatched_at=None, dispatch_count=0, Ticket pending. A interrupção do Redis fez o worker encerrar; após restaurar Redis e reiniciar worker, o outbox foi reconciliado. Resultado final: attempt completed, Ticket confirmed, exatamente um Ticket associado. A conclusão foi em 109.991 s após a criação; o reconciliador publicou múltiplas entregas concorrentes (dispatch_count=10), mas convergiram para uma transição e um ingresso; não houve duplicação de efeito. Worker respondeu pong após reinício. | PASS |
| F05-C08 | Duas chamadas process_payment_attempt.delay('pay_62e67e8f0aa8') com IDs Celery distintos após conclusão; observados logs e PostgreSQL. | Redelivery não produz transição/efeito duplicado. | Tasks 92ca08fc-b209-4297-99f7-82c468d74bfd e 4ac7b043-cb3c-4e42-a31b-58c8cc34492d terminaram completed; attempt permaneceu completed, Ticket confirmed, contagem de Ticket associado 1. | PASS |
| F05-C09 | Compra confirmada via API com final 0001; aguardada confirmação; compra lenta 0003 via API; login de organizador e POST de cancelamento por Chromium/Playwright sobre HTTP; observados painel, listagem/API e estado após vencimento e processamento tardio do worker. | Cancelamento rápido; confirmado→refunded, pendente→cancelled; resultado tardio não altera estados, painel ou receita. | Antes: página de gestão mostrou Confirmados=1, Pendentes=1, Receita=R$ 125, Vagas=1, Estornados=0. Cancelamento HTTP completou em 0.084 s. Depois: evento Cancelado, confirmados/pending 0, receita R$ 0, vagas 0, estornados 1. GET dos tickets: aprovado=refunded, lento=cancelled; evento ausente da listagem à venda; compra posterior respondeu 404 {"error":"event_not_available"}. A tentativa lenta foi criada às 13:36:27.663299Z, venceu às 13:37:02.663030Z e o worker a concluiu às 13:39:07.445254Z (resultado ignored); ticket permaneceu cancelled. GET de gestão via Chromium após a resposta tardia manteve Confirmados=0, Pendentes=0, Receita=R$ 0, Estornados=1. Serviço do painel confirmou revenue_cents=0, available_seats=0, refunded=1. | PASS |

## Evidência adicional e limitações

- docker compose ps mostrou PostgreSQL, Redis, web, worker e beat saudáveis; celery inspect ping respondeu pong após o restart exigido pelo broker outage.
- Compra e cancelamento foram exercitados em requisições HTTP reais pela rede Compose; cancelamento enviado pelo navegador Chromium/Playwright. Worker Celery consumiu tarefas; estados e timestamps vieram do PostgreSQL real.
- O teste de outage mostrou dispatch_count=10 após a recuperação, devido a entregas repetidas do reconciliador. Os efeitos de domínio permaneceram idempotentes: uma compra, um Ticket confirmado e uma transição terminal. Esse detalhe foi mantido no relatório.
- Gates/suíte automatizada não foram executados; os nove itens contratuais foram exercitados diretamente.

## Veredito final

- Resultado: PASS (F05-C01 a F05-C09 aprovados neste snapshot integrado).
- Limpeza: recursos do Compose f05-integrated-20261130 removidos após a avaliação; verificação final abaixo.
