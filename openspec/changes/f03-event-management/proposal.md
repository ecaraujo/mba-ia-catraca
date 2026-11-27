# Proposal

## Why

Eventos precisam ter um ciclo seguro de criação, edição e publicação para aparecerem somente quando vendáveis. O proprietário e as regras de lotação/preço precisam estar consistentes com compra, painel e API.

## What Changes

- Criar e editar evento com validação do brief, incluindo início futuro.
- Iniciar todo evento em draft; permitir publish explícito.
- Expor eventos published não cancelados para a vitrine e consultas públicas.
- Criar página de gestão por evento com autorização de propriedade fornecida por F02.
- Impedir redução de lotação abaixo de vagas ocupadas e preservar preço histórico nos tickets.

## Capabilities

### New Capabilities
- `event-management`: ciclo de vida, validações, lotação/preço e consultas de eventos.

### Modified Capabilities
- None.

## Impact

Afeta módulo de eventos, rotas web, consultas públicas, contrato de inventário consumido por ticketing/API e futura integração de gestão. Consome modelo compartilhado de F01 e principal de F02; cancelamento é delegado à F07.
