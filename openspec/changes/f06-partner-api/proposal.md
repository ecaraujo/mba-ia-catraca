# Proposal

## Why

Parceiros precisam listar eventos e vender/consultar ingressos por um contrato fixo exercitado pelo avaliador via CLI. A API deve compartilhar regras de compra, inventário e estado com a vitrine.

## What Changes

- Implementar as três rotas e formatos do brief sem alteração.
- Autenticar todas as rotas com `X-Api-Key`.
- Aplicar a ordem exata de validação e códigos de erro.
- Usar as consultas de eventos e o caso de uso de compra compartilhados com web.
- Incluir compras de parceiro em inventário, gateway, check-in, cancelamento e painel.

## Capabilities

### New Capabilities
- `partner-api`: contrato HTTP de parceiros para listagem, compra e consulta de ingressos.

### Modified Capabilities
- None.

## Impact

Afeta endpoints REST, autenticação por chave e serialização. Consome os módulos de evento F03, ticket/compra F04 e os contratos F01. Não altera domínio de preço, estoque ou pagamento.
