# Relatório de avaliação independente — F05

- Feature: F05 — Asynchronous Payment Processing
- Data/hora: 2026-12-01 17:49:32 -03:00
- Commit avaliado: 11b239b810d52b7726204116d85fc90f3a21f1e6
- Branch: main
- Ferramenta/modelo: OpenAI Codex, GPT-6; versão exata não exposta no contexto
- Ambiente: Windows 11/PowerShell 5.1, Git Bash e Docker Desktop Linux; clone limpo local; Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7, Celery worker/beat; Compose project catraca_eval_11b239b_clone_a77d, WEB_PORT=18764
- Contrato: acceptance-contract.md, SHA-256 AA0FFA329D88244615198E33D3F622A16011B7F159FA8570488D7F85AE68BA1D
- Avaliador: subagente em contexto separado do implementador; sem correções nem commit

## Itens

| ID | Ação/comando | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F05-C01 | Gate Docker, tests/test_payments.py | Cartão inválido não cria Ticket/Attempt; PAN ausente de persistência/logs | Suite completa 91/91 passou; test_invalid_card_is_rejected_before_ticket_or_attempt e teste de dados seguros passaram. Nenhum PAN foi registrado neste relatório. | PASS |
| F05-C02 | Compra web/API com final 0001; gate padrão com worker/Redis real | 0001 aprova em 2–5s; 0002 recusa em 2–5s | C1 final 0001 apareceu Confirmado em até 5s. tests/test_standard_delays_with_real_celery_worker_and_redis passou no gate e valida finals 0001/0002 em modo padrão. | PASS |
| F05-C03 | Compra lenta 0003/0004 e test padrão de atraso | 0003 aprova e 0004 recusa em 30–40s | T5 final 0003 foi pending antes do cancelamento; após o prazo (>45s desde a compra), seu ticket permaneceu cancelled. T2 final 0004 acabou declined. Teste padrão de worker/Redis passou. A rodada manual não observou 0003 aprovar sem cancelamento; o resultado esperado foi coberto pelo teste automatizado aprovado. | PASS |
| F05-C04 | Teste padrão de finais válidos fora de 0001–0004 | Demais finais recusam em 2–5s | tests/test_standard_delays_with_real_celery_worker_and_redis e mapeamento de gateway passaram no gate. | PASS |
| F05-C05 | T5 API final 0003; registro da resposta/status antes do cancelamento | HTTP rápido, pending e vaga ocupada antes de 30s | POST retornou HTTP 202/pending; foi observado pending antes do cancelamento feito ~3.4s após o início do polling de T6, muito antes de 30s. | PASS |
| F05-C06 | T2 final 0004 e T3/T4 final 0001; consulta de tickets/estoque/painel | Aprovação confirma; recusa libera vaga | T2 ficou declined e E1 voltou a ter uma vaga; T3/T4 ficaram confirmed. E1 painel exibiu 3 confirmados e receita R$350. | PASS |
| F05-C07 | tests/test_payments.py no gate | Outbox recupera tentativa após interrupção do broker | Suite 91/91 passou, incluindo test_real_broker_interruption_recovers_from_database_outbox; Redis e worker eram serviços reais do Compose. | PASS |
| F05-C08 | tests/test_payments.py no gate | Reentrega idempotente sem efeito duplicado | Testes de transição idempotente e entrega repetida passaram no gate. | PASS |
| F05-C09 | E3 retry: final 0003 T5 pending, final 0001 T6 confirmed; cancelar; reconsultar após gateway | T5 continua cancelled, T6 refunded; receita não reverte | Antes do cancel: T5 pending e T6 confirmed. Cancel HTTP 302; depois T5 cancelled/T6 refunded. Consulta após >45s do T5 manteve ambos em terminal; painel do evento cancelado marcou confirmed=0 e refunded=2 no primeiro cenário E3. | PASS |

## Veredito final

- Resultado: PASS — 9 itens aprovados por fluxo manual e/ou suite do commit avaliado.
- Suite Docker: Ruff passou, formatação 140 arquivos, 91 testes passaram em 53.34s.
- Limitação: timing padrão 0003 sem cancelamento foi validado pelo teste de worker aprovado; a observação manual desse cartão ocorreu no cenário de cancelamento.
