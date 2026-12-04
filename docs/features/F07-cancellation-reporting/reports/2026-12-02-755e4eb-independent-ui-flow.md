# Suplemento independente F07 — fluxo UI/API para C10

- Commit avaliado: `755e4eba14f57b7bd7b583fe94f77da6f3024c76`.
- Data/hora: 2026-12-02 15:51 UTC (12:51 America/Sao_Paulo).
- Ambiente: clone local limpo detached; host Windows/PowerShell, Docker Desktop Linux; projeto Compose `f07ui2755e4eb`, porta 18089; Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7. Clone em `C:\Users\ti-edson\AppData\Local\Temp\catraca-f07-755e4eb-ui-flow`.
- Ferramenta/modelo: Codex, GPT-6.2; versão exata não exposta.
- Avaliador: independente. Nenhum código, spec, contrato ou state foi alterado. Este suplemento é novo e sem commit; o relatório principal `2026-12-02-755e4eb-independent-rerun.md` permaneceu intacto.

## Execução observada

Criei um clone novo com `git clone --no-hardlinks --local . <temp>`, fiz checkout detached do commit solicitado e confirmei `git status --short --branch` como `## HEAD (no branch)`. Subi um primeiro projeto Compose isolado. Uma primeira tentativa descartável da automação parou antes de criar E1 porque usou o rótulo inexistente `Nome`; o HTML real do formulário mostrou os campos `name`, `starts_at`, `location`, `capacity` e `price`, e corrigi a automação. Outra tentativa parcial parou ao esperar status HTTP 302 no objeto de navegação anônima: Playwright reportou a resposta final 200 da página de login. Inspecionei a resposta real, que foi URL `/accounts/login/?next=/organizer/events/<id>/`, sem nome nem dados do evento.

Para a tentativa válida, iniciei um segundo projeto/volume Compose, no mesmo clone limpo, com `COMPOSE_PROJECT_NAME=f07ui2755e4eb` e `WEB_PORT=18089`; `scripts/up.sh` deixou db, redis, web, worker e beat saudáveis. Executei um único script Playwright com chamadas HTTP reais ao servidor e API local, iniciado com `docker compose exec -T web uv run python /tmp/catraca-f07-ui-flow.py`. A sessão passou pelas asserções abaixo antes de parar:

- Como organizador A, acessei a lista, criei E1 pela UI como rascunho e confirmei que E1 não apareceu na vitrine nem na listagem parceira. Uma tentativa de criar evento com data no passado exibiu validação e não criou evento.
- Publiquei E1. A API mostrou `availableSeats=2` e `priceCents=10000`.
- Cadastrei participante novo pela UI, fiz login, comprei E1 pela vitrine com final 0001. A página mostrou o estado pending, e a recarga em até 5 segundos mostrou confirmed; o código C1 foi guardado pela automação.
- Comprei pela API com final 0004; a resposta foi 202/pending, disponibilidade tornou-se 0, compra seguinte recebeu 409 `sold_out` e a vitrine mostrou `Ingressos esgotados`. Esperei 45 segundos reais; o ticket passou a declined e a API mostrou uma vaga disponível.
- Comprei T3 pela API com final 0001 e esperei confirmação. Pela UI, reduzir capacidade a 1 foi rejeitado. Alterei capacidade a 3 e preço a R$150 pela mesma tela; a alteração foi aceita. Comprei T4 pela API e esperei confirmação.
- Pela UI de gestão, check-in de C1 exibiu `Entrada liberada`; repetir C1 exibiu `Ingresso já utilizado`; C2 recusado exibiu `Ingresso não confirmado`; um código inexistente exibiu `Ingresso inválido para este evento`. Asserções do painel passaram para Confirmados 3, Pendentes 0, Check-ins 1, Vagas disponíveis 0, Receita R$350,00 e Estornados 0.
- Como organizador B, a lista não mostrou E1 e a URL direta de E1 retornou 404 sem o nome do evento. B criou e publicou E2 pela UI e comprou pela API; o ticket ficou confirmed. Participante e visitante abriram a URL de gestão de E1 sem receber o nome/dados; o visitante foi redirecionado à tela de login com parâmetro `next`.

A automação então tentou abrir `/accounts/login/` para autenticar novamente A, embora a sessão A continuasse autenticada. A view redirecionou a página e o seletor `[name=username]` não estava presente; Playwright terminou com timeout. Esse é um erro de controle da automação, não evidência de rejeição pelo produto. Por isso, não considero verificados nesta sessão o check-in de C3 por A nem os passos seguintes (E3/cancelamento/painel, E4/E5, autenticação por chaves ausente/inválida e erros de validação). Os testes e a reprodução independente de gateway/rajadas registrados no relatório principal continuam sendo evidência separada; não os apresento como parte desta única sessão UI.

Antes do cleanup, consulta read-only no PostgreSQL registrou:

```text
EVENTS [('Flow E1', 'published', 3, 15000), ('Flow E2', 'published', 1, 2000)]
TICKETS [('Flow E1', 'flow-participant2@example.test', 'confirmed', 10000, True),
('Flow E1', 't2@example.com', 'declined', 10000, False),
('Flow E1', 't3@example.com', 'confirmed', 10000, False),
('Flow E1', 't4@example.com', 'confirmed', 15000, False),
('Flow E2', 'b-ticket@example.com', 'confirmed', 2000, False)]
```

Derrubei ambos os projetos com `scripts/down.sh`, cada um com seu `COMPOSE_PROJECT_NAME`. `docker ps --filter name=f07ui` não listou containers; portas 18088 e 18089 não responderam.

## Resultado C10

**FAIL — fluxo integral não completado.** A sessão verificou publicamente até a criação/compra de E2 e os checks de autorização parcial, mas terminou por timeout do script ao tentar relogar A já autenticado. Não confirmei nesta sessão os passos 11–16 completos. O resultado principal de F07 permanece **FAIL**; C11 também continua falhando conforme o relatório principal e o `project-state.json` do commit.
