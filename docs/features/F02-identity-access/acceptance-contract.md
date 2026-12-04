# F02 — Contrato de avaliação independente

Status: implementação local testada na suíte integrada Docker (90 testes aprovados); avaliação independente e relatório permanecem pendentes.

## Pré-requisitos

Clone limpo, Docker/Compose; seed F01 com organizer A/B e participante; usuário avaliador independente do implementador; executar web por comandos do README.

## Itens verificáveis

| ID | Critério PRD | Verificação/evidência | Resultado esperado |
|---|---|---|---|
| F02-C01 | PRD-IAM-01 | A partir da vitrine, localizar Entrar/Criar conta; criar participante com nome/e-mail/senha; autenticar e sair pela navegação | Conta criada; login participante redireciona à vitrine; links de Meus ingressos/Sair aparecem; logout encerra sessão |
| F02-C02 | PRD-IAM-01 | Tentar cadastro inválido e e-mail duplicado; conferir senha armazenada | Erros seguros, sem duplicação e senha não armazenada em texto claro |
| F02-C03 | PRD-IAM-02 | Tentar fluxo/rota de cadastro organizador e revisar contas após tentativa | Nenhum organizador criado pelo produto; seed continua fonte dos organizadores |
| F02-C04 | PRD-IAM-03 | Como B, abrir URL de gestão de evento de A e tentar mutação; conferir lista | Nenhum dado de A exposto e nenhuma mutação efetivada |
| F02-C05 | PRD-IAM-03 | Como visitante e participante da seed, abrir área de organizador por URL | Acesso negado sem dados de gestão |
| F02-C06 | PRD-IAM-03 | Inspecionar views/rotas de mutação e rodar testes de autorização | Checagem no backend; não depende de ocultação de interface |
| F02-C07 | PRD-IAM-01 | Como participante P1 tentar consultar ingressos de P2 por URL/ID alterado | Sem dados de P2; negação verificável (integração com F04) |
| F02-C08 | PRD-X01 | Conferir usuários provisionados por F01 e autenticar organizer A/B e participante; validar papéis | Seed F01 fornece identidades/roles estáveis que F02 autentica sem duplicar contas |

## Evidência e veredito

Para cada item, registrar comando/passo, resposta ou screenshot real, commit, data/hora, ferramenta/modelo e ambiente. PASS só com evidência; relatório é novo por rodada e imutável após commit. O avaliador não corrige código.
