# F07 — Contrato de avaliação independente

Status: a reavaliação independente mais recente, `reports/2026-12-04-e1eb1c1-independent.md`, registrou C01–C12 PASS no commit `e1eb1c1cf12ea3a02b1f68cb7dbffb0719c6cd63`, incluindo C11 pré-veredito F01–F06. O relatório anterior FAIL C11 de `reports/2026-12-04-e9a7725-independent.md` permanece imutável. O relatório #30 foi integrado; a reconciliação C11 pré-closeout consta em `docs/reconciliations/2026-12-04-postcommit-c11.md`. O fluxo cross-feature em clone limpo passou nos passos 1–17 e os gates passaram no commit `2e291c13e757b54e34e54e8d99a8694753ccbbf1`; F07 passa a `completed` no closeout que registra esses resultados. A checagem do passo 18 e a reconciliação C11 após o estado `completed` serão registradas separadamente antes do encerramento da change.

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
| F07-C10 | PRD-HARNESS-04 / PRD-X15 | No harness Docker F01, rodar fluxo cross-feature completo em clone limpo na main, down e restart com seed | Todos os critérios aplicáveis passam com saída real preservada no relatório; teardown/restart funcionam |
| F07-C11 | PRD-EVAL-01 / PRD-STATE-01 | Em duas fases: antes do veredito F07, auditar F01–F06; depois do commit do relatório F07 e da atualização do estado, reconciliar F01–F07 sem alterar arquivos | Auditoria prévia: F01–F06 têm relatório independente mais recente PASS por item, relatório rastreável/imutável, commit integrado em `main` e estado coerente. O relatório corrente de F07 não é pré-requisito; um resultado anterior FAIL ou estado in_progress de F07 permite reavaliação. Reconciliação pós-commit: todas F01–F07 têm resultado mais recente PASS, relatórios rastreáveis/imóveis, commits avaliados ancestrais de `main` e estado coerente; o gate de imutabilidade passa. F07 só fica completed depois dessa reconciliação e dos demais critérios do brief. |
| F07-C12 | PRD-WAVE-01 | Inspecionar PRs reais da wave paralela e datas dos commits no GitHub/README | PRs mergeados listados e comprovam sobreposição: primeiro commit de cada PR antecede o último commit dos demais |

## Evidência e veredito

Anexar comandos HTTP/UI, respostas, timestamps, consulta de estado e painel/screenshot reais; incluir commit, data/hora, ferramenta/modelo e ambiente. PASS requer todos os itens e SLA medido; avaliador não corrige. Relatórios ficam imutáveis após commit e reprovação gera novo arquivo. Para C11, guardar a evidência da auditoria prévia F01–F06 no relatório F07; a reconciliação pós-commit é um registro separado, somente após o relatório e a atualização do estado, sem reescrever o relatório do avaliador. Falha em qualquer fase impede `completed`.
