# F05 — Contrato de avaliação independente

Status: pronto para avaliação independente. Os testes automatizados de implementação passaram; nenhum veredito independente ou relatório foi produzido.

## Pré-requisitos

F01/F04 integradas, Docker/PostgreSQL/Redis ativos, worker saudável, avaliador separado. Usar modo padrão para SLA/timing; modo acelerado só em testes explicitamente isolados.

## Itens verificáveis

| ID | Critério PRD | Verificação | Resultado esperado |
|---|---|---|---|
| F05-C01 | PRD-PAYMENT-01 | Comprar com cartão inválido e conferir Ticket/PaymentAttempt/logs | Rejeição antes do Ticket; PAN ausente de banco, fila e logs |
| F05-C02 | PRD-PAYMENT-01 / PRD-X13 | No harness Docker F01, com worker/Redis reais, cronometrar final 0001 e 0002 em modo padrão | 0001 approved, 0002 declined, ambos 2–5 segundos |
| F05-C03 | PRD-PAYMENT-01 / PRD-X13 | No harness Docker F01, com worker/Redis reais, cronometrar final 0003 e 0004 em modo padrão | 0003 approved, 0004 declined, ambos 30–40 segundos |
| F05-C04 | PRD-PAYMENT-01 | Comprar outro final válido em modo padrão | Declined em 2–5 segundos |
| F05-C05 | PRD-PAYMENT-02 / PRD-X06 | Enviar compra lenta e capturar resposta + inventário antes de 30s | HTTP retorna pending rapidamente; seat ocupado até resultado |
| F05-C06 | PRD-PAYMENT-02 | Aguardar aprovação/recusa de compra e consultar inventory | Approved→confirmed/ocupado; declined→vaga liberada |
| F05-C07 | PRD-PAYMENT-03 | Interromper broker/worker após commit; restaurar e aguardar reconciliação | Tentativa pendente recuperada sem perder compra ou criar efeito duplicado |
| F05-C08 | PRD-PAYMENT-03 | Reentregar a mesma tentativa e inspecionar estado/efeitos | Uma transição/efeito idempotente |
| F05-C09 | PRD-CANCEL-02 / PRD-X11 | Cancelar evento com cartão lento e observar depois da resposta tardia | Ticket mantém cancelled/refunded; painel/receita não revertem |

## Evidência e veredito

Guardar timestamps, requests/responses, logs redigidos e queries de estado como saída real, commit, data/hora, ferramenta/modelo e ambiente. Relatório independente imutável por commit; nenhum timing acelerado serve como evidência do SLA padrão.
