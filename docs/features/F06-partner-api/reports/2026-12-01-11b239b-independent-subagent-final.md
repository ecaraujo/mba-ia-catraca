# Relatório de avaliação independente — F06

- Feature: F06 — Partner API
- Data/hora: 2026-12-01 17:49:32 -03:00
- Commit avaliado: 11b239b810d52b7726204116d85fc90f3a21f1e6
- Branch: main
- Ferramenta/modelo: OpenAI Codex, GPT-6; versão exata não exposta no contexto
- Ambiente: Windows 11/PowerShell 5.1, Git Bash, Docker Desktop Linux; clone limpo local; PostgreSQL 17.12, Redis 8.4.7; Compose project catraca_eval_11b239b_clone_a77d, WEB_PORT=18764
- Contrato: acceptance-contract.md, SHA-256 A22B5A53C12941C7CDBFB7A6670403642CFA3C8A4031C1940FF525EF0FE2D81D
- Avaliador: subagente em contexto separado do implementador; sem correções nem commit

## Itens

| ID | Ação/comando | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F06-C01 | GET events sem chave; GET ticket com chave inválida; gate de contratos API | Todas as 3 rotas respondem 401 unauthorized antes de validar body | Chamadas manuais: GET events sem chave e GET ticket bad key deram 401/error=unauthorized. Gate 91/91 passou, incluindo test_all_routes_reject_missing_or_invalid_key para as três rotas. | PASS |
| F06-C02 | GET /api/partner/events após publicar E1/E2; cancelamento E3; testes de contrato | Apenas published não cancelados; shape/tipos/preço/vagas exatos | E1 apareceu com id string, priceCents 10000 e availableSeats 2; após E1 ocupada, seats 0; eventos E3 cancelados sumiram da lista. Teste de listagem/shape passou. | PASS |
| F06-C03 | POST válido para E1/E2 e E3; guardar resposta | HTTP 202, ticketId/code/status pending, não aguarda gateway | API respondeu 202/pending para compras de T2/T3/T4/T5/T6; depois GET mostrou declined/confirmed/refunded conforme gateway/cancelamento. | PASS |
| F06-C04 | POST body inválido a eventId inexistente | 422 invalid_request precede lookup | Corpo malformado com e-mail/cartão inválidos e evento ausente respondeu HTTP 422/error=invalid_request. | PASS |
| F06-C05 | POST válido após cancelar E3 | 404 event_not_available | Após cancelamento, API respondeu 404/error=event_not_available; evento não apareceu na listagem. | PASS |
| F06-C06 | Terceira compra em E1 com capacidade já ocupada; 30 chamadas concorrentes E4/E5 | 409 sold_out; contagem simultânea conforme vagas | E1/E4/E5 retornaram 409 quando sem vaga. Cada carga R07 produziu 25 HTTP 409 e 5 HTTP 202. | PASS |
| F06-C07 | Comprar por web e API no E1; comparar painel/inventário | Uma regra comum e impacto nos totais | Compra web C1 e compras API T3/T4 compartilharam E1; painel totalizou 3 confirmados, receita R$350,00, 2 check-ins e zero vagas depois de T4. | PASS |
| F06-C08 | GET de ticket parceiro e ticket inexistente; testes de contrato | Shape estável, boolean checkedIn e erro de inexistente | GET de tickets foi exercitado para transições de E1/E3; unknown ticket respondeu 404/ticket_not_found. Gate de shape e checkedIn passou. | PASS |
| F06-C09 | Compras API em E3; check-in/cancelamento/painel | Mesmo ciclo de vida e métricas para tickets de parceiro | T5/T6 criados pela API; após cancelar, T5 cancelled/T6 refunded, consulta API mostrou terminal. Painel E3 cancelado exibiu Confirmados 0 e Estornados 2 no primeiro cenário. | PASS |

## Veredito final

- Resultado: PASS — 9 itens aprovados por fluxos reais e testes de contrato no commit avaliado.
- Gates: Ruff e formatação passaram; 91 testes passaram em 53.34s.
- Limitação: chamada auth HTTP manual cobriu duas das três rotas; teste automatizado do gate cobriu todas.
