# Proposal

## Why

Vagas precisam ser reservadas no momento da compra e protegidas contra rajadas simultâneas. A vitrine e a futura API parceira devem compartilhar exatamente o mesmo caso de uso, enquanto códigos de ingresso e check-in precisam respeitar estados e mensagens do brief.

## What Changes

- Criar ticket unitário pending com preço snapshot e código único.
- Calcular ocupação por pending + confirmed e impedir sobrelotação usando PostgreSQL.
- Expor compra e “Meus ingressos” na web; fornecer o mesmo serviço para a API.
- Implementar check-in com mensagens e precedência exatas do R10.

## Capabilities

### New Capabilities
- `ticketing-checkin`: compra, inventário, tickets, códigos e check-in.

### Modified Capabilities
- None.

## Impact

Afeta app de tickets, serviço de compra, banco PostgreSQL, web views, interface de pagamento consumida por F05 e contrato de compra consumido por F06. Depende de identidade F02 e eventos F03.
