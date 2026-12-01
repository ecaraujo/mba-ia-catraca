# Relatório de avaliação independente — F02

- Feature: F02 — Identity and Access
- Data/hora: 2026-12-01 17:49:32 -03:00
- Commit avaliado: 11b239b810d52b7726204116d85fc90f3a21f1e6
- Branch: main
- Ferramenta/modelo: OpenAI Codex, GPT-6; versão exata não exposta no contexto
- Ambiente: Windows 11/PowerShell 5.1, Git Bash e Docker Desktop Linux; clone limpo local; Python 3.13.14, PostgreSQL 17.12; Compose project catraca_eval_11b239b_clone_a77d, WEB_PORT=18764
- Contrato: acceptance-contract.md, SHA-256 7AC68EC8138CE4BC30EF4816F83B6517718DABA55369F4EE71E38BE1B28F2796
- Avaliador: subagente em contexto separado do implementador; sem correções nem commit

## Itens

| ID | Ação/comando | Esperado | Obtido / evidência real | Veredito |
|---|---|---|---|---|
| F02-C01 | Formulário /accounts/register/, registro de evaluator-new@example.test, login e testes do gate | Participante cria conta, autentica e encerra sessão | Registro pela interface retornou ao login; novo usuário autenticou; 91 testes passaram, incluindo fluxos de autenticação/CSRF/logout em tests/test_identity_access.py. | PASS |
| F02-C02 | Revisão do formulário e execução dos testes de identidade no gate | Dados inválidos/duplicados negados; senha hash | Gate 91/91 passou; tests/test_identity_access.py cobre e passa registro inválido/duplicado e hash de senha. | PASS |
| F02-C03 | Formulário /accounts/register/ e testes de identidade | Não há cadastro público de organizador | Formulário não apresenta campo de role; testes de identidade passaram. | PASS |
| F02-C04 | Login como B; GET /organizer/events/evt_4vap1ex50jep/ pertencente a A | Sem dados e sem mutação para evento alheio | HTTP 404; corpo não continha “Evaluator E1”. Testes de ownership passaram no gate. | PASS |
| F02-C05 | Testes de autorização no gate | Visitante e participante não acessam área de organizador | tests/test_identity_access.py passou (inclui negação de visitante/participante); o fluxo HTTP manual utilizou A e B. | PASS |
| F02-C06 | Testes de autorização backend e revisão das views/rotas | Controle server-side em leitura e mutação | Gate completo passou; helper organizer_owned e views aplicam role/owner no backend. | PASS |
| F02-C07 | Testes de privacidade de tickets no gate | Participante não obtém tickets de outro usuário | tests/test_identity_access.py e tests/test_ticketing.py passaram; consulta /tickets/ feita pela conta criada mostrou somente o próprio ticket. | PASS |
| F02-C08 | Subida limpa, seed repetida duas vezes e logins A/B/participante seed | Seed F01 fornece identidades/roles estáveis | seed_local imprimiu “Local seed is ready.” duas vezes; contas A, B e participante seed autenticaram com credenciais documentadas. | PASS |

## Veredito final

- Resultado: PASS — todos os itens aprovados por fluxo manual ou testes do gate executado no commit avaliado.
- Limitação: host Linux/macOS indisponível; evidência de ownership baseada em Windows + containers Linux.
