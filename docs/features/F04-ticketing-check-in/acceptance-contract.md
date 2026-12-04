# F04 — Contrato de avaliação independente

Status: implementação local realizada; avaliação independente pendente. Nenhum relatório de avaliação foi criado.

## Pré-requisitos

Docker/Compose; PostgreSQL real; clone com F01–F03 integradas; participante e organizadores via seed; avaliador sem contexto de implementação; gateway ainda pode estar controlado por cenário de teste.

## Itens verificáveis

| ID | Critério PRD | Verificação | Resultado esperado |
|---|---|---|---|
| F04-C01 | PRD-TICKET-01 | Comprar um evento disponível pela vitrine e observar antes da resposta do gateway | HTTP/UX confirma criação pending e a vaga cai imediatamente |
| F04-C02 | PRD-TICKET-02 | Conferir “Meus ingressos” e repetir compra via serviço de integração | Um ticket por compra, code único, preço snapshot; ticket parceiro não aparece na lista de participante |
| F04-C03 | PRD-TICKET-03 | Rodar comando concorrente com 30 requests para evento novo lotação 5, duas rodadas em eventos distintos | Cada rodada: exatamente 5 HTTP 202, 25 HTTP 409 `sold_out`; occupied <= capacity |
| F04-C04 | PRD-TICKET-03 / PRD-X03 | Inspecionar configuração do teste e infraestrutura | PostgreSQL real, múltiplas conexões/requests HTTP; nenhum lock in-memory ou SQLite como prova |
| F04-C05 | PRD-X04 | Comprar como participante; tentar abrir área organizador; conferir lista de outro usuário | Compra é permitida como participante; área e tickets alheios permanecem protegidos |
| F04-C06 | PRD-X05 | Criar draft e publicado, comprar de cada, editar preço entre compras | Draft não vende; published vende; snapshot antigo e novo corretos |
| F04-C07 | PRD-TICKET-04 | Rodar casos ordered: código inválido/outro evento, evento cancelado, pending/declined, usado, válido; repetir estados com código em minúsculas e espaços ao redor | Código é normalizado; mensagens R10 seguem byte a byte e na precedência definida |
| F04-C08 | PRD-TICKET-05 | Dar check-in em confirmado e consultar status/painel | `checkedIn=true`; status continua confirmed e ticket continua ocupado |
| F04-C09 | PRD-X06 | Com gateway controlado, observar criação e transição de ticket | Ticket começa pending/ocupando vaga; contrato permite F05 confirmar/recusar e refletir vaga |
| F04-C10 | PRD-TICKET-06 | Esvaziar disponibilidade e abrir/tentar comprar pela vitrine | Interface exibe literalmente `Ingressos esgotados` e não cria ticket |

## Evidência e veredito

Anexar saídas reais de cada execução, comando literal, commit, data/hora, ferramenta/modelo e ambiente. Teste R07 deve registrar duas rodadas separadas. PASS requer todos os itens. Avaliador não altera código; cada nova avaliação gera novo arquivo imutável depois do commit.
