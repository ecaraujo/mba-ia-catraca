# Relatório de avaliação independente — F03

- Feature: F03 — Event Management
- Data/hora: 2026-12-01 17:49:32 -03:00
- Commit avaliado: 11b239b810d52b7726204116d85fc90f3a21f1e6
- Branch: main
- Ferramenta/modelo: OpenAI Codex, GPT-6; versão exata não exposta no contexto
- Ambiente: Windows 11/PowerShell 5.1, Git Bash e Docker Desktop Linux; clone limpo local; Python 3.13.14, PostgreSQL 17.12; Compose project catraca_eval_11b239b_clone_a77d, WEB_PORT=18764
- Contrato: acceptance-contract.md, SHA-256 258398847541B76C0A04FE9261E9A872B1CE4191A377B8D28B08FFBFA867C721
- Avaliador: subagente em contexto separado do implementador; sem correções nem commit

## Itens

| ID | Ação/comando | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F03-C01 | Testes test_event_management no gates.sh | Data passada, lotação inválida e preço <=0 rejeitados | Suite 91/91 passou e inclui casos de validação de evento. Não executei tentativa manual de data passada no fluxo HTTP 1–17. | PASS |
| F03-C02 | Como A, criar E1 futuro pela interface; gates de forms | Criar/editar evento futuro mantém dados | E1 criado pela interface para data futura, local Local evaluator, capacity 2 e preço 100; rota de gestão própria respondeu e evento foi publicado. Testes de edição passaram. | PASS |
| F03-C03 | Consultar GET /api/partner/events e vitrine após publicar E1 | Draft oculto; publicado disponível nas consultas | E1 publicado apareceu na API com id string, priceCents 10000 e availableSeats 2; E2 também publicado. Testes cobrindo draft/publicado passaram. | PASS |
| F03-C04 | Com tickets ocupando E1, POST de edição capacity=1; depois capacity=3 | Redução abaixo da ocupação rejeitada; aumento aceito | POST inválido retornou a página de gestão HTTP 200 sem redirect; edição posterior retornou 302. API reportou priceCents 15000 e 1 vaga antes de T4. | PASS |
| F03-C05 | Alterar preço de 100 para 150 entre compras; observar painel | Snapshots preservados; compras novas usam preço atual | E1 teve C1/T3 com preço antigo e T4 após mudança; painel exibiu 3 confirmados e receita R$ 350,00, correspondendo a 100+100+150 reais. | PASS |
| F03-C06 | Como B abrir URL de gestão E1 de A; testes de role | Só o proprietário acessa dados/controles | B recebeu HTTP 404 na URL direta; corpo não continha o nome de E1. Testes de autorização para participante/visitante passaram no gate. | PASS |
| F03-C07 | bash scripts/up.sh em clone limpo e APIs após seed | IDs/estado compatíveis com F01 | Up limpo e re-up passaram; eventos criados receberam IDs evt_…; API e serviços usaram o mesmo ID. | PASS |

## Veredito final

- Resultado: PASS — todos os itens têm evidência manual ou teste automatizado aprovado no gate deste commit.
- Limitações: não executei manualmente a data passada nem testei host Linux/macOS. O PR dedicado de F03 não existe, limitação de entrega registrada em README/state, não falha funcional deste contrato.
