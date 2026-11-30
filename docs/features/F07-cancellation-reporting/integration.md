# F07 — Cancelamento e painel

## Cancelamento

- `POST /organizer/events/{eventId}/cancel/` é acessível somente ao organizador proprietário e protegido por CSRF.
- `cancel_event` trava primeiro a linha do evento, exige status `published`, marca `cancelled` e, na mesma transação, atualiza tickets pendentes para `cancelled` e confirmados para `refunded`.
- A resposta é emitida depois do commit. Repetir cancelamento, editar ou republicar estado terminal resulta em erro e não reverte o evento.
- Compra, resultado do gateway e cancelamento serializam pelo lock do evento; o worker F05 ignora ingressos terminais.

## Indicadores do painel

O painel da página de gestão agrega a tabela canônica `ticketing.Ticket`, sem filtrar canal:

- `confirmed`: todos os tickets `confirmed`, inclusive os já utilizados;
- `pending`: tickets `pending`;
- `check_ins`: apenas `confirmed AND checked_in`;
- `available_seats`: capacidade menos pending/confirmed; zero se o evento foi cancelado;
- `revenue_cents`: soma do snapshot `price_cents` apenas para `confirmed`;
- `refunded`: tickets `refunded`.

Valores continuam em centavos inteiros no domínio. A apresentação usa `Decimal` para exibir reais em pt-BR.

## Validações executadas

- `tests/test_cancellation_reporting.py`: SLA, estados terminais, approval/refusal tardios pelo task Celery, corrida compra/cancelamento em PostgreSQL, métricas de todos os estados, ownership e ciclo de ticket parceiro por inventário, check-in, cancelamento e painel.
- `test_playwright_cancellation_updates_panel_storefront_and_partner_api`: navegador Chromium autentica o organizador, lê os indicadores, cancela pela interface, confere os estados terminais e valida vitrine/listagem/compra na API parceira.
- `tests/test_partner_api.py`: contrato da API, integrado ao mesmo gate.
- `bash scripts/gates.sh`: lint, formatação e suíte automatizada em containers.
- `bash scripts/up.sh` / `bash scripts/down.sh`: ciclo completo do ambiente.

No commit `e731826` da branch `fix/f07-cancellation-e2e`, os gates foram executados em projeto Docker isolado `catraca-f07-commit-validation`, com `WEB_PORT=18089`: Ruff passou, 140 arquivos já estavam formatados e pytest concluiu **91 passed in 45.75s**. Essa execução inclui o novo teste Playwright, mas ocorreu no branch de correção, não na `main`.

O teste de navegador cobre o percurso integrado de cancelamento e painel, mas não substitui a execução manual dos passos 1–17 do Fluxo do avaliador em clone limpo na `main`. Os relatórios independentes, PRs reais e a prova da wave paralela são acompanhados separadamente em `docs/project-state.json` e no README.
