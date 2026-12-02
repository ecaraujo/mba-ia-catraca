# F01 — Contrato de avaliação independente

Status: o relatório independente `reports/2026-12-01-2a25064-independent-subagent-final.md` registrou C01–C08 PASS no commit `2a25064e7b21ec52b9c250d371166adf804a4be7`. A pré-condição deste contrato — clone limpo em host Linux/macOS — não foi atendida nessa avaliação Windows; F01 permanece `in_progress` até validação nesse ambiente.

## Pré-requisitos

- Clone limpo em Linux/macOS com Docker, Compose e Git; sem Python/PostgreSQL/Redis instalados no host.
- Agente avaliador em contexto separado do implementador.
- Aplicar os comandos documentados no README quando estiverem implementados.

## Itens verificáveis

| ID | Critério PRD | Ação/evidência requerida | Resultado esperado |
|---|---|---|---|
| F01-C01 | PRD-HARNESS-01 | Subir clone limpo com o comando público; confirmar que o serviço web e o health check respondem | Serviço web e health check acessíveis, migrations e seed concluídas sem runtime Python no host; rotas da API parceira são verificadas na F06 |
| F01-C02 | PRD-HARNESS-02 | Executar seed duas vezes e autenticar nas três contas | Contas e chave local válidas, sem duplicação |
| F01-C03 | PRD-HARNESS-03 | Derrubar, inspecionar portas/containers e subir novamente | Nenhuma porta/container persiste após down; novo up e seed concluem sem erro |
| F01-C04 | PRD-HARNESS-04 | Rodar gates e forçar falha controlada em branch avaliativa | Sucesso no estado válido; código diferente de zero na falha |
| F01-C05 | PRD-CONTRACT-01 | Conferir contratos compartilhados e referências de F02–F07 | Campos, estados, valores monetários e comandos concordam com F01 |
| F01-C06 | PRD-HARNESS-05 | Ler AGENTS.md como novo implementador/avaliador | Responsabilidades, comandos, mapa e limites estão localizáveis |
| F01-C07 | PRD-HARNESS-05 | Conferir README contra seções Entregável e seguir comandos no clone limpo | Comandos/URLs/credenciais fictícias/mapa/decisões/PRs presentes; comandos realmente funcionam |
| F01-C08 | PRD-STATE-01 / PRD-EVAL-01 | Conferir project-state e template/relatórios por feature | Estado reflete evidências reais; campos sem avaliação permanecem vazios; relatórios têm metadados/evidência e não são alterados após commit |

## Evidência e veredito

Registrar commit, data/hora, ferramenta/modelo, ambiente, comando literal e saída/screenshot por item. Veredito por item PASS/FAIL; veredito da feature PASS somente se todos os itens passarem. Preservar cada relatório versionado, sem edição após o commit; correções geram novo relatório.
