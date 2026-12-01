# Relatório de avaliação independente — F04

- Feature: F04 — Ticketing, Seat Allocation and Check-in
- Data/hora: 2026-12-01 17:49:32 -03:00
- Commit avaliado: 11b239b810d52b7726204116d85fc90f3a21f1e6
- Branch: main
- Ferramenta/modelo: OpenAI Codex, GPT-6; versão exata não exposta no contexto
- Ambiente: Windows 11/PowerShell 5.1, Git Bash e Docker Desktop Linux; clone limpo local; Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7; Compose project catraca_eval_11b239b_clone_a77d, WEB_PORT=18764
- Contrato: acceptance-contract.md, SHA-256 B12913752FB5D3F52AA3A9D5D0525188C4E5599122FEF3FA39FEDB457B267413
- Avaliador: subagente em contexto separado do implementador; sem correções nem commit

## Itens

| ID | Ação/comando | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F04-C01 | Compra E1 pela vitrine e observação do ciclo; tests de ticketing/payments no gates.sh | Pending síncrono, vaga cai imediatamente | Compra web redirecionou a /tickets/; C1 apareceu Confirmado após 5s. T5 lento por API apareceu pending no retorno; os testes de compra/ocupação passaram com PostgreSQL. | PASS |
| F04-C02 | Página Meus ingressos e compras web/API | Um ticket/código por compra; ticket de parceiro não aparece na conta participante | Página mostrou E1, Confirmado e código DYCTW8W2; compras de parceiro consultadas pela API tinham IDs/códigos próprios. Testes de privacidade e snapshot passaram. | PASS |
| F04-C03 | Duas rodadas no container web: 30 threads HTTP simultâneas em E4 e E5, lotação 5, PostgreSQL | Em cada evento, 5 HTTP 202 e 25 HTTP 409 sold_out | E4: Counter {202: 5, 409: 25}; E5: Counter {202: 5, 409: 25}. Ambos eram eventos recém-criados, em requests HTTP independentes ao Gunicorn e banco PostgreSQL do Compose. | PASS |
| F04-C04 | Inspeção compose.yaml/config/settings/test.py e gate Docker | PostgreSQL real e conexões concorrentes; sem SQLite/lock in-memory como prova | db é postgres:17.12-alpine; settings/test usa PostgreSQL; containers testes executaram contra DB real. Carga R07 acima foi por 30 threads HTTP. Suite: 91 passed. | PASS |
| F04-C05 | Compra por participante; ownership direto e tests de privacidade | Participante compra, não acessa gestão ou tickets alheios | Compra web observada; autorização/privacidade em tests/test_identity_access.py e test_ticketing.py passaram. B em URL de gestão E1 recebeu 404 sem nome. | PASS |
| F04-C06 | E1 criado como draft e publicado; compras antes/depois da edição de preço/capacidade; gates | Draft não vende; published vende; snapshot antigo preservado | E1 foi publicado pela interface; preço passou de 100 para 150 reais após compras. Painel marcou receita R$350 para três tickets confirmados. Casos de draft/snapshot também passaram na suite. | PASS |
| F04-C07 | Check-in web com códigos de E1 | Mensagens R10 exatas e precedência | Observadas as cinco respostas: APAZKPDM “Entrada liberada”; repetição “Ingresso já utilizado”; FHVPU2AX declined “Ingresso não confirmado”; ZZZZZZZZ e código de E2 “Ingresso inválido para este evento”. E3 cancelado não renderizou o campo de check-in. | PASS |
| F04-C08 | Consultar painel antes/depois de check-in | checkedIn independente; status confirmed e vaga ocupada | E1: antes, Confirmados 3, receita R$350; após dois check-ins, Confirmados 3, Check-ins 2 e receita R$350. | PASS |
| F04-C09 | Compra lenta E3; acompanhar antes de gateway/cancelamento | Pending ocupa vaga até resultado | T5 (final 0003) retornou 202/pending antes do cancelamento; lotação de E3 era 5 e T6 foi outra compra aceita. Gate também cobre pending/ocupação com worker. | PASS |
| F04-C10 | Consultar storefront/API quando E1/E4/E5 sem vagas; tests de interface | Texto literal “Ingressos esgotados” e sem novo ticket | API retornou 409 sold_out nos eventos lotados; test_storefront_purchase_and_sold_out_ui passou no gates.sh e verifica o texto literal. A captura manual da vitrine ocorreu antes de T2 ocupar a última vaga, portanto a prova UI é o teste aprovado. | PASS |

## Veredito final

- Resultado: PASS — 10 itens aprovados.
- Evidência R07 foi executada duas vezes com resultados HTTP exigidos em PostgreSQL real, não inferida da suite.
- Limitação: host Windows, sem execução do harness em Linux/macOS.
