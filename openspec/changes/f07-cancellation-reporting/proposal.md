# Proposal

## Why

Cancelamento, pagamento tardio e painel precisam compartilhar a mesma visão final dos tickets. Sem uma transição irreversível e indicadores calculados sobre estados/preço snapshot, evento cancelado pode vender/aceitar check-in e receita pode contar valores estornados.

## What Changes

- Permitir cancelamento de evento publicado por seu organizador, irreversível e sem novas vendas/edição/publicação.
- Resolver em até 10 segundos tickets pending→cancelled e confirmed→refunded.
- Garantir que resultados tardios do gateway não alterem estados terminais.
- Exibir indicadores e receita com definições exatas do brief, incluindo vendas dos dois canais.
- Formalizar a auditoria de avaliação/estado de F07 em duas fases, evitando autorreferência: pré-auditoria das features F01–F06 e reconciliação pós-commit de F01–F07.

## Capabilities

### New Capabilities
- `event-cancellation-reporting`: transição terminal de evento e painel consistente.

### Modified Capabilities
- None.

## Impact

Afeta estado do evento, tickets, integração de pagamento e página de gestão. Consome capacidades F03–F06; fornece estado terminal e métricas para web/API.
