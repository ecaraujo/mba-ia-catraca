# F07 — Contrato de avaliação independente

Status: avaliação independente do commit `5ae9ec79f273fc3f40f095e3bbc644a0ee7c5e06`: C01–C10 e C12 PASS; C11 FAIL, pois o relatório mais recente F07 ainda não PASS e falta evidência F01 em host Linux/macOS. Ver relatório `reports/2026-12-01-5ae9ec7-independent-final.md`.

## Pré-requisitos

F01–F06 integradas na branch em avaliação; gateway padrão; Docker/PostgreSQL/Redis/worker saudáveis; eventos e cartões da seed/brief; avaliador em contexto independente.

## Itens verificáveis

| ID | Critério PRD | Verificação | Resultado esperado |
|---|---|---|---|
| F07-C01 | PRD-CANCEL-01 / PRD-X09 | Dono cancela evento publicado; consultar storefront e API | Evento some dos dois; compra API retorna 404 `event_not_available` |
| F07-C02 | PRD-CANCEL-01 | Tentar editar, publicar e cancelar novamente; tentar como outro organizador | Estado não reverte; edição/republicação negadas; não-proprietário negado sem vazamento |
| F07-C03 | PRD-CANCEL-02 / PRD-X10 | Evento com pending e confirmed, cancelar e consultar em até 10s | pending→cancelled e confirmed→refunded dentro do SLA |
| F07-C04 | PRD-CANCEL-02 / PRD-X11 | Final 0003 pendente, outro ticket confirmado, cancelar antes de 30s, aguardar 45s e consultar | Pending permanece cancelled após approval tardia; confirmed é refunded; sem reversal |
| F07-C05 | PRD-CANCEL-03 | Consultar disponibilidade/vagas do evento cancelado | Zero vagas e nenhuma venda aceita |
| F07-C06 | PRD-REPORT-01 | Reproduzir dataset do fluxo com web + API e comparar painel | Confirmados/Pendentes/Check-ins/Vagas/Receita/Estornados batem exatamente com estado persistido |
| F07-C07 | PRD-REPORT-02 | Conferir preço alterado entre compras, pending, confirmed, checked-in e refunded | Receita somente confirmed pelo preço snapshot; check-in não altera estado; refunded fora da receita |
| F07-C08 | PRD-X12 | Criar venda de parceiro, cancelar evento e conferir API/check-in/painel | Ticket parceiro segue mesmos estados e agrega nos indicadores |
| F07-C09 | PRD-IAM-03 | Abrir painel de outro organizador por URL direta | Sem números, tickets ou nome do evento |
| F07-C10 | PRD-HARNESS-04 | Rodar fluxo cross-feature completo em clone limpo na main | Todos os critérios aplicáveis passam com saída real preservada no relatório |
| F07-C11 | PRD-EVAL-01 / PRD-STATE-01 | Auditar relatório mais recente de cada feature e project-state contra commits/arquivos | Cada feature tem PASS independente por item, relatório imutável existente, commit e estado coerentes; nada é autodeclarado |
| F07-C12 | PRD-WAVE-01 | Inspecionar PRs reais da wave paralela e datas dos commits no GitHub/README | PRs mergeados listados e comprovam sobreposição: primeiro commit de cada PR antecede o último commit dos demais |

## Evidência e veredito

Anexar comandos HTTP/UI, respostas, timestamps, consulta de estado e painel/screenshot reais; incluir commit, data/hora, ferramenta/modelo e ambiente. PASS requer todos os itens e SLA medido; avaliador não corrige. Relatórios ficam imutáveis após commit e reprovação gera novo arquivo.
