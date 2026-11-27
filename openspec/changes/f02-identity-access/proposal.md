# Proposal

## Why

Participantes e organizadores têm capacidades distintas. Sem autenticação de participantes e autorização por proprietário aplicada no servidor, acessos diretos podem expor ou alterar eventos alheios.

## What Changes

- Criar conta, autenticar e sair como participante.
- Usar organizadores vindos somente da seed, sem cadastro público de organizador.
- Aplicar autorização deny-by-default e least-privilege no backend e escopar consultas de gestão ao organizador autenticado.
- Preservar sessões seguras e CSRF na interface web.

## Capabilities

### New Capabilities
- `identity-access`: identidade de participantes e organizadores, sessões e autorização de área de gestão.

### Modified Capabilities
- None.

## Impact

Afeta o modelo de usuário definido em F01, formulários e views web, permissões de gestão e testes de segurança. Consome o contrato comum de principal e proprietário de evento; não cria gestão de eventos ou compras.
