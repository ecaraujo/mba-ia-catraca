# F06 — Contrato de avaliação independente

Status: implementação e integração local testadas, inclusive venda parceira em check-in/cancelamento/painel F07. Avaliação independente e relatório permanecem pendentes.

## Pré-requisitos

F01/F03/F04 integradas; F05 para lifecycle; Docker ativo; chave local da seed conforme README; avaliador independente. Use `curl`/cliente HTTP e preserve status/body.

## Itens verificáveis

| ID | Critério PRD | Verificação | Resultado esperado |
|---|---|---|---|
| F06-C01 | PRD-API-01 / PRD-X14 | Com a chave local ativa provisionada pela seed F01, chamar cada rota; repetir sem chave e com chave inválida | Chamadas autenticadas usam o harness F01; ausente/inválida retorna HTTP 401 `{"error":"unauthorized"}` em todas |
| F06-C02 | PRD-API-01 / PRD-X07 | Consultar listagem com eventos draft, published e cancelled; comparar `startsAt` com o mesmo instante no fuso configurado | 200 array; só published não cancelados; fields/types exatos; seats coerentes; timestamp tem offset local e preserva o instante |
| F06-C03 | PRD-API-02 | POST válido com campos obrigatórios e extras desconhecidos; capturar response antes do gateway | 202 com ticketId, code e pending; extras ignorados; sem esperar gateway |
| F06-C04 | PRD-API-02 | Enviar body inválido ou sem campo obrigatório, inclusive com campos extras, usando ID de evento inexistente | 422 `invalid_request`, provando validação do body antes da consulta do evento |
| F06-C05 | PRD-API-02 | Body válido para ID inexistente/draft/cancelled | 404 `event_not_available` |
| F06-C06 | PRD-API-02 | Comprar em evento sem vaga | 409 `sold_out` |
| F06-C07 | PRD-API-03 / PRD-X08 | Comparar compra web e API para mesmo evento; consultar listagem e painel | Ambos usam regra única e reduzem disponibilidade corretamente |
| F06-C08 | PRD-API-04 | Consultar tickets web e API, incluindo unknown ID | 200 shape exato e `checkedIn` boolean independente; inexistente 404 `ticket_not_found` |
| F06-C09 | PRD-API-03 / PRD-X12 | Criar ticket via API e validá-lo em check-in/cancelamento/painel | Ticket tem mesma participação e transições que venda web |

## Evidência e veredito

Guardar comando literal, status HTTP, headers relevantes sem segredo, body, commit, data/hora, ferramenta/modelo e ambiente. Não publicar chave além da chave local explicitamente exigida. PASS somente com evidência de todos os itens; relatório independente versionado e imutável após commit.
