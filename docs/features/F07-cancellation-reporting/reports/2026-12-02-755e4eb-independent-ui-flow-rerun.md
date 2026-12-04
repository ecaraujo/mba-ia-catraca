# Suplemento independente F07 — fluxo UI/API completo (C10)

- Feature: F07 — Event Cancellation and Reporting
- Data/hora: 2026-12-02 16:01 UTC (13:01 America/Sao_Paulo)
- Commit avaliado: `755e4eba14f57b7bd7b583fe94f77da6f3024c76`
- Clone: `C:\Users\ti-edson\AppData\Local\Temp\catraca-f07-755e4eb-ui-rerun`; detached HEAD no SHA solicitado; clone limpo confirmado antes da execução.
- Ambiente: Windows/PowerShell, Docker Desktop Linux; Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7; projeto Compose `f07uirerun755e4eb`, porta 18090.
- Ferramenta/modelo: Codex, GPT-6.2; versão exata não exposta.
- Contrato: `docs/features/F07-cancellation-reporting/acceptance-contract.md` no commit avaliado.
- Nenhum código, spec, contrato, state ou relatório anterior foi alterado. A sessão da aplicação e banco permaneceram no mesmo clone/Compose durante a sequência. A automação foi retomada após um erro de payload do próprio gerador de carga (descrito abaixo); as tentativas 1–14 não foram refeitas nem contaminadas.

## Comandos de ambiente

`git clone --no-hardlinks --local . <temp>`; `git checkout --detach 755e4eba14f57b7bd7b583fe94f77da6f3024c76`; `COMPOSE_PROJECT_NAME=f07uirerun755e4eb WEB_PORT=18090 bash scripts/up.sh`. Os serviços `db`, `redis`, `web`, `worker`, `beat` ficaram saudáveis. O fluxo browser/API foi executado no container `web` com Playwright Chromium e HTTP ao mesmo servidor. A página/contexto A foi autenticada no início e reutilizada após o cenário B, sem tentar relogar A; B foi aberto em contexto/página separada.

## Evidência do fluxo público 1–16

1. **Clone e subida:** clone detached no commit indicado; `up.sh` completou e health respondeu 200.
2. **E1 rascunho:** A criou E1 na UI, lotação 2 e preço R$100. A vitrine não mostrou o evento e `/api/partner/events` não o listou.
3. **Data passada:** tentativa pela UI foi rejeitada com mensagem contendo `futuro`.
4. **Publicação:** E1 apareceu na API com `availableSeats=2`, `priceCents=10000`.
5. **Cadastro e compra web:** cadastro de participante pela UI, login, compra web com cartão final 0001. Página de ingressos mostrou pending e, após polling/reload abaixo de 5 segundos, confirmed; código C1 capturado para check-in.
6. **Compra T2 final 0004:** API respondeu 202/pending; listagem mostrou zero vagas.
7. **Sold out:** compra API adicional retornou 409 `{"error":"sold_out"}`; vitrine mostrou `Ingressos esgotados`.
8. **Recusa tardia:** aguardei 45 segundos reais. T2 ficou declined e API voltou a mostrar uma vaga. Compra T3 com final 0001 foi confirmada.
9. **Edição e receita:** reduzir a capacidade abaixo das duas vagas ocupadas foi rejeitado; elevar para 3 e preço para R$150 foi aceito. T4 com final 0001 confirmou. Painel conferido: Confirmados 3, Pendentes 0, Check-ins 0 antes do check-in, Vagas disponíveis 0, Receita R$350,00, Estornados 0.
10. **Check-in:** na UI de gestão, C1 mostrou `Entrada liberada`; repetição mostrou `Ingresso já utilizado`; C2 mostrou `Ingresso não confirmado`; `ZZZZZZZZ` mostrou `Ingresso inválido para este evento`. Painel após check-in mostrou Check-ins 1.
11. **Owner scope e E2:** como B, lista não mostrou E1 e GET direto da URL de gestão retornou 404 sem o nome de E1. B criou/publicou E2 (capacidade 1, R$20) e comprou via API; o ticket confirmou. Participante autenticado não viu E1 pela URL direta; visitante foi redirecionado para login com `next=/organizer/events/<id>/`, sem nome/dados de E1. Retornei à página A já autenticada; código do ticket de B no check-in de E1 retornou `Ingresso inválido para este evento`.
12. **E3 e cancelamento:** A criou/publicou E3, capacidade 5/R$50. T5 com final 0003 nasceu pending; T6 com final 0001 confirmou. Cancelei pelo botão da UI antes de 30 segundos do T5.
13. **E3 indisponível:** cancelamento retornou à gestão; E3 sumiu da vitrine/API e compra API respondeu 404 `event_not_available`. T5 tornou-se cancelled e T6 refunded; formulário de edição e ação de cancelamento não apareceram.
14. **Resultado tardio/painel:** esperei 45 segundos reais. T5 permaneceu cancelled e T6 refunded. Recarreguei gestão: mensagem `Evento cancelado`, sem campo de check-in; painel: Confirmados 0, Pendentes 0, Check-ins 0, Vagas disponíveis 0, Receita R$0,00, Estornados 1.
15. **Duas rajadas:** primeira tentativa do script montou e-mails `Flow E4-<n>@example.com` com espaços. A API devolveu 422 para as 30 requisições; PostgreSQL confirmou E4 publicado, cinco vagas e nenhum ticket. Isso foi erro nos dados do avaliador, não resposta de venda. Repeti no mesmo E4 vazio usando e-mails normalizados: exatamente 5 respostas 202 e 25 respostas 409; os cinco tickets confirmaram e gestão mostrou Confirmados 5/Vagas disponíveis 0. Criei E5 novo e repeti: também 5x202/25x409, cinco confirmados e zero vagas. Um ensaio concorrente separado dos e-mails malformados registrou `{'422': 30}`.
16. **Auth/erros API:** nas três rotas, sem chave e com chave errada, status `[401,401,401]` com corpo `{"error":"unauthorized"}`. Compra com cartão `123` retornou 422 `invalid_request`; ticket inexistente retornou 404 `ticket_not_found`.

## Gates, teardown e re-up

`bash scripts/gates.sh`: Ruff `All checks passed!`; formatter `169 files already formatted`; pytest `96 passed in 46.56s`.

`bash scripts/down.sh`: exit 0; `docker ps --filter name=f07uirerun755e4eb` vazio; porta 18090 fechada. `bash scripts/up.sh` novamente: db/redis/web/worker/beat saudáveis, health `200 {"status":"ok"}`. `python manage.py seed_local` repetido imprimiu `Local seed is ready.`. Shell Django observou `SEED_USERS 4` (três seed e participante do fluxo) e autenticação do organizador A `True`. Finalizei com outro `down.sh`: nenhum container do projeto e porta 18090 fechada.

## Veredito C10

**PASS.** Os passos públicos funcionais 1–16 foram exercitados em sequência no mesmo clone/banco, com retomada apenas após o erro diagnosticado de e-mails inválidos no gerador de carga. As duas rajadas corrigidas satisfizeram a contagem exigida; gates e ciclo down/re-up também passaram.
