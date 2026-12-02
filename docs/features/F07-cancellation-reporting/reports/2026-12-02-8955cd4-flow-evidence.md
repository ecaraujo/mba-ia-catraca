# Registro complementar — fluxo do avaliador em clone limpo

- Execução: 2026-12-02, clone isolado `catraca-fullflow-8955cd4` do commit local `8955cd4` na branch `fix/f07-evaluation-closeout-20261202`.
- Ambiente: Windows 11 + Docker Desktop Linux Engine; containers Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7, worker e beat saudáveis. Navegador Playwright executado no container web. Isto não é evidência de host Linux/macOS.
- Escopo deste registro: observações de fluxo UI/API e harness; não é o relatório independente final de F07 e não aprova o passo 18.
- Segredos e números completos de cartão foram omitidos. As compras usaram os cartões de simulação do brief; a aplicação só persistiu os últimos quatro dígitos.

## Passos 1–17

| Passo | Ação | Resultado observado |
|---|---|---|
| 1 | Clone local limpo do candidato; `bash scripts/up.sh`; health | Exit 0; db, Redis, web, worker e beat saudáveis; `/health/` respondeu 200; migrations e seed concluídas. |
| 2 | Criar E1 draft; consultar vitrine e API | `evt_mztt7i0wnz3s`; draft ausente nos dois canais. |
| 3 | Criar evento com data passada | Form rejeitou a data e mostrou erro de data futura. |
| 4 | Publicar E1 | Listagem API: lotação disponível 2 e `priceCents=10000`. |
| 5 | Cadastro de novo participante e compra pela vitrine | O ticket apareceu inicialmente como `pending`; código omitido aqui. A confirmação rápida foi cronometrada numa compra UI isolada no evento E7 abaixo. |
| 6 | Compra API lenta de recusa | HTTP 202/pending; E1 passou a 0 vagas disponíveis. |
| 7 | Nova tentativa enquanto E1 estava ocupado | HTTP 409 `sold_out`; a vitrine mostrou `Ingressos esgotados`. |
| 8 | Aguardar resultado de T2 e criar T3 | T2 ficou `declined` 38,17 s após o início observado; E1 recuperou 1 vaga. T3 ficou `confirmed` em 3,06 s. |
| 9 | Reduzir capacidade e depois aumentar/alterar preço | Redução para 1 foi rejeitada; capacidade 3 e preço R$ 150 aceitos. T4 confirmou em 3,41 s. Painel: Confirmados 3, Pendentes 0, Check-ins 0, Vagas 0, Receita R$ 350,00, Estornados 0. |
| 10 | Check-in C1, repetição, C2 e código inválido | Mensagens observadas, nessa ordem: `Entrada liberada`, `Ingresso já utilizado`, `Ingresso não confirmado`, `Ingresso inválido para este evento`; Check-ins passou a 1. |
| 11 | Organizador B, participante seed e visitante tentam URL/lista de A; usar código de E2 em E1 | Lista de B e URL direta não expuseram E1; participante e visitante não expuseram E1; código cross-event foi rejeitado como inválido para E1. B publicou E2 e a compra API confirmou. |
| 12 | Criar E3; compra lenta T5 e rápida T6; cancelar | T6 confirmou em 3,09 s e foi estornado no cancelamento; T5 estava pendente e foi cancelado. |
| 13 | Consultar evento após cancelar | E3 saiu da listagem API; nova compra retornou 404 `event_not_available`; formulário de edição ausente. |
| 14 | Aguardar 45 s e conferir E3 | Após 45,12 s T5 continuou `cancelled`; check-in bloqueado. Painel: Confirmados 0, Pendentes 0, Check-ins 0, Vagas 0, Receita R$ 0,00, Estornados 1. |
| 15 | 30 compras concorrentes em E4 e E5, cada um com capacidade 5 | E4: 5 HTTP 202, 25 HTTP 409 `sold_out`; E5: 5 HTTP 202, 25 HTTP 409 `sold_out`. Cada painel chegou a Confirmados 5 e Vagas 0. |
| 16 | Sem chave/chave errada nas três rotas; body inválido e ticket inexistente | As três rotas responderam 401 `unauthorized` para ambas as chaves. Cartão inválido: 422 `invalid_request`; ticket desconhecido: 404 `ticket_not_found`. |
| 17 | `bash scripts/gates.sh`, down, re-up, seed e down final | Ruff passou, 178 arquivos formatados, 96 testes passaram em 80,30 s. Down removeu containers e liberou a porta. Re-up ficou saudável; seed reaplicada; organizadores A/B e participante seed autenticaram. Teardown final deixou zero containers do projeto e porta sem resposta. |

## Medição adicional do cartão rápido na vitrine

No mesmo clone e stack, uma sessão de organizador criou/publicou E7 e uma sessão de participante separada comprou pela vitrine. Playwright observou o status do ticket de E7 (sem confundir tickets anteriores do participante): `confirmed` em **3,26 s**. Os serviços foram encerrados após a medição.

## Passo 18 e conclusão

O passo 18 não passou e não foi contado como aprovado. No candidato, o `project-state.json` ainda aponta F07 para uma avaliação anterior FAIL, não inclui este registro, e a reconciliação C11 pós-commit ainda não ocorreu. A execução foi feita em branch local, não em `main` integrado; a branch remota ainda não foi publicada. Portanto, este artefato comprova os comportamentos e o harness dos passos 1–17, mas não prova C10 completo, C11 nem a aprovação global.
