# Relatório de avaliação independente — F05

- Feature: F05 — Asynchronous Payment Processing
- Data/hora: 2026-11-30 10:33 BRT (2026-11-30 13:33 UTC)
- Commit avaliado: `2bf3de376bab95cea7240f865d994630e0b17111`
- Branch: `feature/f05-payment-processing`
- Ferramenta/modelo: Codex, GPT-6
- Ambiente: avaliador em contexto separado do implementador; host Windows, containers Linux; Compose project `f05-eval-20261130`; web `localhost:18085`; PostgreSQL `postgres:17.12-alpine`; Redis `8.4.7-alpine`; worker e beat Celery saudáveis.
- Contrato: `docs/features/F05-payment-processing/acceptance-contract.md`; SHA-256 `AA0FFA329D88244615198E33D3F622A16011B7F159FA8570488D7F85AE68BA1D`.
- Escopo: somente relatório novo. Nenhum código, tarefa, estado ou contrato foi alterado. Nenhum commit foi criado.

## Itens

| ID | Comando/ação executada | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F05-C01 | `docker compose exec -T web uv run python manage.py shell -c "... Client().post('/events/<event>/purchase/', invalid 15-digit simulated card) ..."`; também `create_pending_ticket(...)` com cartão inválido; dump SQL e logs varridos em memória por PANs completos de teste. | Rejeição antes de Ticket/PaymentAttempt; PAN ausente do banco e logs. | Cliente da rota web retornou `302 /`; deltas `Ticket=0`, `PaymentAttempt=0`. Serviço lançou `InvalidPurchase`, deltas também zero. Busca no dump completo do banco e logs web/worker/beat: `database_full_pan_match=False logs_full_pan_match=False`. O request foi feito por `django.test.Client`, não por socket. A rota parceira `/api/partner/events/<id>/purchases` retornou `404`; a API parceira não está incluída neste commit. | PASS |
| F05-C02 | Criadas tentativas por `create_pending_ticket` no PostgreSQL com finais 0001 e 0002; worker Celery real consumiu tarefas via Redis; consultados `created_at`, `due_at`, `completed_at`, estado e logs. | 0001 aprovado e 0002 recusado em 2–5 s. | `0001`: `delay_seconds=3`, created `13:24:06.569289Z`, completed `13:24:09.602575Z` (~3.033 s), ticket `confirmed`, attempt `completed`. `0002`: `delay_seconds=3`, created `13:24:06.989018Z`, completed `13:24:10.060998Z` (~3.072 s), ticket `declined`, attempt `completed`. Logs do worker registraram as tasks concluídas. | PASS |
| F05-C03 | Mesma ação com finais 0003 e 0004 em modo padrão, sem perfil de teste acelerado. | 0003 aprovado e 0004 recusado em 30–40 s. | `0003`: `delay_seconds=35`, created `13:24:06.999994Z`, completed `13:24:42.019273Z` (~35.019 s), ticket `confirmed`. `0004`: `delay_seconds=35`, created `13:24:07.009604Z`, completed `13:24:42.030075Z` (~35.020 s), ticket `declined`. Ambos `PaymentAttempt=completed`; worker registrou execução às `10:24:42` BRT. | PASS |
| F05-C04 | Criada tentativa válida com final 0005 em modo padrão; worker Celery real. | Recusa em 2–5 s. | `delay_seconds=3`, created `13:24:07.020114Z`, completed `13:24:10.101411Z` (~3.081 s); ticket `declined`, attempt `completed`. | PASS |
| F05-C05 | `django.test.Client.login(...)`; POST da rota web `/events/<id>/purchase/` com cartão lento final 0003; cronômetro e consulta imediata de Ticket/PaymentAttempt/inventário. | Resposta rápida, compra pendente e vaga ocupada antes de 30 s. | Retorno `302`, redirect `/tickets/`, duração `0.699 s`; ticket `pending`; `available=1` de capacidade 2; attempt com atraso de 35 s, `dispatched=True`, `dispatch_count=1`. Depois ficou `confirmed`. O request percorreu middleware/view/serviço Django e PostgreSQL reais pelo cliente WSGI de teste, não por socket. A rota de API parceira retornou `404`; esse caminho não tem evidência neste commit. | PASS |
| F05-C06 | Consultas PostgreSQL após o processamento dos cinco cartões de timing. | Aprovação confirma e mantém ocupação; recusa libera a vaga. | Evento de timing: capacidade 20, `available_seats=18`; tickets `confirmed, declined, confirmed, declined, declined`. Duas aprovações ocupam; três recusas estão fora da ocupação. Evento do POST lento terminou confirmado com uma vaga disponível de duas. | PASS |
| F05-C07 | `docker compose stop redis`; com Redis indisponível, criada compra lenta; `docker compose start redis`; enfileirada `reconcile_pending_payments.delay()` no broker restaurado; aguardado worker. | Intenção durável após commit; recuperação sem perda/duplicação. | Durante a indisponibilidade: log web `Payment dispatch deferred; attempt_id=pay_6b179099eacf error_type=OperationalError`; PostgreSQL: attempt `queued`, `dispatched_at=None`, `dispatch_count=0`. Após restaurar Redis e executar reconciliação Celery: attempt `completed`, `dispatch_count=1`, `dispatched_at` preenchido, ticket `confirmed`; task do worker `completed`; um Ticket associado. | PASS |
| F05-C08 | Duas chamadas `process_payment_attempt.delay('pay_6b179099eacf')` separadas via Celery/Redis após término; consultado PostgreSQL. | Entrega repetida não duplica transição/efeito. | IDs das entregas `f69ff939-5534-485c-8f3d-17a2f07988bb` e `0df07959-2851-4631-9674-042b19c5b242`. Estado posterior: attempt `completed`, ticket `confirmed`, exatamente um Ticket associado, mesmo `completed_at` (`2026-11-30T13:27:37.224240Z`). | PASS |
| F05-C09 | Criada tentativa lenta real; estado de evento e ticket foi mudado diretamente no PostgreSQL para `cancelled` antes do vencimento; aguardado worker real. | Após cancelamento, resposta tardia não reverte ticket nem painel/receita. | Worker encerrou task como `ignored`; PostgreSQL mostrou evento `cancelled`, ticket `cancelled`, attempt `ignored`, conclusão `13:29:36.263570Z`; estado terminal preservado. Não há operação de cancelamento F07 nem painel neste commit; estado terminal foi preparado no banco. A integração de cancelamento e a invariância de painel/receita não foram exercitadas pelo fluxo da aplicação. | BLOCKED |

## Evidência adicional e limitações

- `docker compose ps`: `db`, `redis`, `web`, `worker` e `beat` saudáveis. `docker compose exec -T worker uv run celery -A config inspect ping --timeout=3` respondeu `pong`.
- Inspeção do modelo `PaymentAttempt` mostrou campos simulados (`card_final`, decisão, atraso e IDs), sem campo para PAN. Dump de dados PostgreSQL e logs completos do projeto foram varridos sem imprimir dados brutos.
- A API parceira não está conectada em `config/urls.py` neste commit; o POST observado em sua rota fixa retornou `404`. F06 não foi integrada aqui.
- C05 usou cliente Django em memória, sem conexão HTTP externa; C09 não pôde validar cancelamento nem painel porque F07 não está integrada.
- Gates/testes automatizados não foram executados. Não alterei arquivos de implementação.

## Veredito final

- Resultado: **FAIL** (um item bloqueado).
- Pendente: F05-C09 requer integração de F07 para exercitar cancelamento pela aplicação e confirmar painel/receita após resposta tardia.
- Limpeza: containers, rede e volumes do Compose isolado foram removidos após a avaliação; verificação final abaixo.
