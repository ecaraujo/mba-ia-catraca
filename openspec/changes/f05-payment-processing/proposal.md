# Proposal

## Why

O fluxo de compra precisa responder rapidamente enquanto o gateway simulado processa os cartões, incluindo respostas lentas de 30–40 segundos. Falhas de publicação, retries e cancelamento durante o pagamento não podem perder transições nem reabrir vagas.

## What Changes

- Simular aprovação/recusa conforme os quatro finais de cartão e tempos do brief.
- Processar pagamentos fora da requisição HTTP, mantendo ticket pending e vaga ocupada até decisão.
- Tornar dispatch e consumo recuperáveis/idempotentes.
- Permitir mudança pending→confirmed/declined somente quando ticket e evento ainda permitem a transição.
- Não armazenar números completos de cartão em banco, filas ou logs.

## Capabilities

### New Capabilities
- `payment-processing`: submissão assíncrona, simulação, retries seguros e transições de resultado.

### Modified Capabilities
- None.

## Impact

Afeta worker Celery, Redis, gateway simulado, persistência de tentativas/outbox e estado Ticket de F04. Consome o evento de compra; F07 coordena cancelamento e estados terminais.
