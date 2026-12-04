# Matriz de rastreabilidade

Fonte: `docs/enunciado.md`; critérios completos e fora de escopo em [`PRD.md`](PRD.md). Cada contrato de avaliação está em `docs/features/<feature>/acceptance-contract.md`; OpenSpec specs/plans estão em `openspec/changes/<change>/`.

| Regra | Critério PRD | Feature / requirement OpenSpec | Contrato |
|---|---|---|---|
| R01 | PRD-EVENT-01 | F03 `Event data validation` | F03-C01, C02 |
| R02 | PRD-EVENT-02, PRD-API-03 | F03 `Draft and publication lifecycle`; F06 `List sellable partner events` | F03-C03; F06-C02 |
| R03 | PRD-EVENT-03, PRD-REPORT-02 | F03 `Capacity changes preserve occupied inventory`, `Price changes preserve prior purchase price`; F07 `Dashboard counts...` | F03-C04/C05; F07-C07 |
| R04 | PRD-EVENT-04 | F03 `Event management page` | F03-C06 |
| R05 | PRD-TICKET-01/03, PRD-CANCEL-03, PRD-REPORT-01 | F04 `Occupancy and availability`; F07 dashboard | F04-C01/C03; F07-C05/C06 |
| R06 | PRD-TICKET-01/02, PRD-PAYMENT-01 | F04 `Purchase creates one pending ticket`; F05 card validation | F04-C01/C02; F05-C01 |
| R07 | PRD-TICKET-03/06 | F04 `Concurrent sales never exceed capacity`, `Storefront communicates sold-out state` | F04-C03/C04/C10 |
| R08 | PRD-PAYMENT-01/02 | F05 `Gateway outcomes transition tickets idempotently` | F05-C02–C06 |
| R09 | PRD-TICKET-02 | F04 `Participant ticket list` | F04-C02 |
| R10 | PRD-TICKET-04/05 | F04 `Check-in validation order and messages` | F04-C07/C08 |
| R11 | PRD-CANCEL-01/02/03 | F07 cancellation and terminal state; F05 late gateway guard | F07-C01–C05; F05-C09 |
| R12 | PRD-REPORT-01/02 | F07 dashboard; F04 independent check-in; F06 channel parity | F07-C06/C07/C08; F06-C09 |
| R13 | PRD-IAM-02/03, PRD-EVENT-04 | F02 role/ownership authorization; F03 organizer event list and management page; F07 dashboard | F02-C03–C08; F03-C06/C08; F07-C09 |

## Dependências e critérios cross-feature

| Aresta | Critério cross | Contratos que verificam |
|---|---|---|
| F01→F02 | PRD-X01 | F02-C08 |
| F01→F03 | PRD-X02 | F03-C07 |
| F01→F04 | PRD-X03 | F04-C04 |
| F02→F04 | PRD-X04 | F04-C05 |
| F03→F04 | PRD-X05 | F04-C06 |
| F04→F05 | PRD-X06 | F04-C09, F05-C05 |
| F03→F06 | PRD-X07 | F06-C02 |
| F04→F06 | PRD-X08 | F06-C07/C08 |
| F03→F07 | PRD-X09 | F07-C01 |
| F04→F07 | PRD-X10 | F07-C03 |
| F05→F07 | PRD-X11 | F05-C09, F07-C04 |
| F06→F07 | PRD-X12 | F06-C09, F07-C08 |
| F01→F05 | PRD-X13 | F01-C01/C03; F05-C02/C03 |
| F01→F06 | PRD-X14 | F01-C01/C02; F06-C01/C02/C03/C08 |
| F01→F07 | PRD-X15 | F01-C01/C03; F07-C10 |

## Fluxo do avaliador — cobertura 1–18

| Passo | Cobertura PRD | Contratos de avaliação |
|---:|---|---|
| 1 | PRD-HARNESS-01/02 | F01-C01/C02 |
| 2 | PRD-EVENT-02, PRD-API-01 | F03-C03, F06-C02 |
| 3 | PRD-EVENT-01 | F03-C01 |
| 4 | PRD-EVENT-02, PRD-API-01 | F03-C03, F06-C02 |
| 5 | PRD-IAM-01, PRD-TICKET-01/02, PRD-PAYMENT-01/02 | F02-C01, F04-C01/C02, F05-C02/C05/C06 |
| 6 | PRD-API-02/03 | F06-C03/C07 |
| 7 | PRD-TICKET-03/06, PRD-API-02 | F04-C03/C10, F06-C06 |
| 8 | PRD-PAYMENT-01/02, PRD-API-04 | F05-C03/C04/C06, F06-C08 |
| 9 | PRD-EVENT-03, PRD-REPORT-01/02 | F03-C04/C05, F07-C06/C07 |
| 10 | PRD-TICKET-04/05, PRD-REPORT-01 | F04-C07/C08, F07-C06 |
| 11 | PRD-IAM-03, PRD-EVENT-04, PRD-TICKET-04 | F02-C04/C05, F03-C06, F04-C07 |
| 12 | PRD-PAYMENT-01/02, PRD-CANCEL-02 | F05-C03/C05, F07-C03/C04 |
| 13 | PRD-CANCEL-01/02 | F07-C01/C02/C03 |
| 14 | PRD-CANCEL-02, PRD-TICKET-04, PRD-REPORT-01/02 | F05-C09, F04-C07, F07-C04/C06/C07 |
| 15 | PRD-TICKET-03, PRD-REPORT-01 | F04-C03, F07-C06 |
| 16 | PRD-API-01/02/04 | F06-C01/C04/C08 |
| 17 | PRD-HARNESS-01–04 | F01-C01–C04 |
| 18 | PRD-HARNESS-05, PRD-STATE-01, PRD-EVAL-01, PRD-WAVE-01 | F01-C07/C08, F07-C11/C12 |

O mapeamento cobre os critérios de aceitação agrupados no enunciado e os 18 passos executáveis. A avaliação final deve rodar todos os passos, não apenas os testes individuais citados por feature.
