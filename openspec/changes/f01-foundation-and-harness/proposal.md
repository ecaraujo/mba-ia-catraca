# Proposal

## Why

O desafio exige que qualquer implementador e avaliador consiga iniciar, parar e verificar o produto a partir de um clone limpo. Sem um harness comum e contratos compartilhados antes das waves, features implementadas em paralelo podem divergir em ambiente, interfaces e evidências.

## What Changes

- Definir os contratos transversais de aplicação, banco, serviços, identificadores, estados, dinheiro, eventos de domínio e comandos públicos.
- Criar o harness Docker, scripts de subir/derrubar/gates, health checks, migrations e seed idempotente.
- Estabelecer estrutura do repositório, convenções de teste, lint, documentação e limites de módulos.
- Fixar a stack e as versões de dependências após validar compatibilidade.

## Capabilities

### New Capabilities
- `project-harness`: execução repetível, configuração compartilhada e contratos técnicos base para desenvolvimento, avaliação e integração.

### Modified Capabilities
- None.

## Impact

Afeta raiz do repositório, Docker Compose, scripts, configuração Python, CI, documentação, schema inicial do banco e contratos consumidos pelas demais features. Não implementa regras de negócio de ingressos.
