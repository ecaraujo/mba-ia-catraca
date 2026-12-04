# Proposal

## Why

A revisão independente de conformidade identificou lacunas de navegação e documentação, ambiguidades na rastreabilidade e pequenos desvios de usabilidade/consistência. Corrigi-los contra o brief e registrar evidência atualizada evita falhas no fluxo do avaliador e deixa o estado final comprovável.

## What Changes

- Adicionar navegação por papel em todas as páginas web, redirecionamento seguro após login, normalização de código de check-in e feedback que preserve os valores persistidos após edição rejeitada.
- Alinhar a validação de corpo da API ao brief, ignorando campos extras válidos, e serializar `startsAt` com o offset do fuso configurado.
- Centralizar a contagem de inventário em F04 e remover helpers não usados, sem alterar o lock PostgreSQL nem a regra de capacidade.
- Completar o README e corrigir a tabela de PRs usando o histórico real; documentar os limites locais de `DEBUG` e o worker único sem mudar a configuração do runtime.
- Acrescentar os três critérios cross-feature faltantes e mapear apenas em itens de contrato cuja evidência existente cobre o comportamento.
- Produzir novas avaliações independentes para os sete contratos após a integração, resolver a ambiguidade cronológica de F04/F05/F06 com relatórios novos, reconciliar o estado e só então marcar as sete features como `completed`.
- Manter os relatórios já commitados imutáveis e manter as changes OpenSpec atuais abertas, conforme RV-13.

## Capabilities

### New Capabilities

- `role-based-web-navigation`: Navegação visível e destinos de login/logout compatíveis com os papéis existentes.
- `rejected-event-edit-feedback`: A gestão continua apresentando o estado salvo quando uma edição é rejeitada.
- `case-insensitive-checkin`: O código informado para check-in é aparado e normalizado sem alterar as precedências e mensagens de R10.
- `partner-api-compatibility`: Campos extras no body não invalidam uma compra válida e `startsAt` usa ISO 8601 no fuso configurado.

### Modified Capabilities

Nenhuma: `openspec/specs/` ainda não contém capacidades sincronizadas. As quatro regras acima tornam explícitos comportamentos de conformidade que hoje estão descritos no brief/contratos de feature.

## Impact

Afeta templates e autenticação de F02/F03, feedback de edição em F03, inventário/check-in de F04, validação e serialização da F06, contratos das features, `docs/PRD.md`, `docs/traceability.md`, README e estado do projeto. Não altera rotas, campos/respostas existentes, erros, ordem de validação, tempos do gateway, pagamentos reais ou qualquer item fora de escopo. Testes Python e fluxo browser serão executados em Docker com PostgreSQL real.
