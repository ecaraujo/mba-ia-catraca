# PRD — Catraca MVP

Fonte primária: [`docs/enunciado.md`](enunciado.md). Este PRD consolida o brief e os critérios obrigatórios; não amplia o escopo.

## Contexto e objetivo

Construir um MVP local de venda e gestão de ingressos para eventos pequenos. A qualidade é medida pelo comportamento integrado das features, especialmente lotação concorrente, pagamento tardio/cancelamento, autorização entre organizadores e paridade entre vitrine e API.

## Personas

- **Visitante:** consulta eventos publicados e disponíveis, sem autenticação.
- **Participante:** cria conta, autentica, compra um ingresso e consulta seus ingressos.
- **Organizador:** conta provisionada pela seed; opera somente eventos próprios.
- **Parceiro:** sistema externo autenticado por `X-Api-Key`, vende e consulta ingressos via API fixa.
- **Avaliador independente:** executa contrato da feature em contexto separado do implementador e registra evidência real.

## Escopo e fora de escopo

Inclui vitrine e gestão web, API fixa de parceiro, ingressos de unidade, gateway simulado, check-in, cancelamento, painel, Docker/harness e processo de entrega por waves e avaliação independente.

Fora de escopo conforme enunciado: deploy remoto; gateway real, e-mail e notificações; app mobile e qualidade visual; cadastro de organizadores; compras com vários ingressos, mapa de assentos, cancelamento/transferência pelo participante; atualização realtime; regra específica de fuso horário.

## Stack e arquitetura

Monólito modular Python 3.13, Django 5.2 LTS, Django REST Framework para API parceira, Django Templates/Bootstrap para interface, PostgreSQL em todos os testes transacionais, Celery/Redis para gateway simulado e processos assíncronos, Gunicorn, pytest, Playwright e Ruff. Docker Compose é o único runtime de app/dependências/testes; o host do avaliador precisa apenas Linux/macOS, Docker, Git e Node.js LTS. Dependências e imagens devem ser travadas após gates de compatibilidade.

Valores financeiros são inteiros em centavos. Um serviço de compra compartilhado atende vitrine e API. PostgreSQL é a autoridade para invariantes de lotação e transições; locks em memória não garantem consistência.

## Features, ownership e contratos

| ID / feature | Responsabilidade | Provides | Consumes | Wave | Dependências |
|---|---|---|---|---:|---|
| F01 — Foundation and Harness | Esqueleto, stack, contratos compartilhados, Docker, scripts, seed, gates, CI, AGENTS | Ambiente reprodutível; modelos e APIs internas compartilhadas; comandos; contrato de estados | — | 0 | — |
| F02 — Identity and Access | Conta/autenticação de participante, sessão e autorização de organizador | Principal autenticado, papel, escopo de propriedade e seed de identidades | Contratos e ambiente F01 | 1 | F01 |
| F03 — Event Management | Criar/editar/publicar eventos e página de gestão própria | Evento, estado draft/published, preço/lotação e consulta pública/gestão | Contratos e ambiente F01 | 1 | F01 |
| F04 — Ticketing, Seat Allocation and Check-in | Compra unitária, código, vagas, “Meus ingressos” e validação/check-in | Serviço de compra único; Ticket e disponibilidade; resultado exato de check-in | F01, principal F02, eventos F03 | 2 | F01, F02, F03 |
| F05 — Asynchronous Payment Processing | Gateway simulado, dispatch durável, aprovação/recusa e recuperação | Transições payment pending→confirmed/declined e eventos do resultado | Ticket/compra F04; ambiente F01 | 3 | F01, F04 |
| F06 — Partner API | Três rotas fixas, API key, validação/erros e acesso ao caso de uso comum | Contrato HTTP parceiro, listagem/compra/consulta de ticket | Eventos F03; compra e tickets F04; contratos F01 | 3 | F01, F03, F04 |
| F07 — Event Cancellation and Reporting | Cancelamento irreversível, resolução de tickets e painel | Evento cancelado; métricas e receita coerentes | Eventos F03; tickets F04; pagamentos F05; vendas API F06 | 4 | F01, F03, F04, F05, F06 |

F03 pode ser implementada em paralelo com F02 porque F01 fixa o modelo de principal/custom user, papel e propriedade antes da wave; a integração F02/F03 é verificada em F04. F05 e F06 também podem ser implementadas em paralelo: F04 fixa o serviço compartilhado de compra e o contrato de dispatch antes da wave.

## Grafo de dependências

```text
                         +--> F02 --+
F01 --------------------|           +--> F04 --> +--> F05 --+
                         +--> F03 --+             +--> F06 --+--> F07
```

## Waves

- **Wave 0:** F01 — contrato e harness; gate de base obrigatório antes de branches paralelas.
- **Wave 1 (paralela):** F02 + F03 em branches/worktrees separados, usando o modelo de identidade e contratos de F01.
- **Wave 2:** F04 — após integração dos contratos de identidade e evento.
- **Wave 3 (paralela):** F05 + F06 em branches/worktrees separados, consumindo contratos congelados de F04.
- **Wave 4:** F07 integra cancelamento e indicadores sobre todos os canais.
- Após cada wave: PRs reais para `main`, gates da wave, resolução de conflitos; no fim, executar o Fluxo do avaliador integral contra `main` e clone limpo. Paralelismo só conta com sobreposição temporal comprovada nos commits dos PRs.
- **PRD-WAVE-01:** ao menos uma wave paralela integrada por PRs reais; primeiro commit de cada PR da wave é anterior ao último commit dos demais PRs da wave, verificável no histórico GitHub.

## Critérios de aceite por feature

### F01
- **PRD-HARNESS-01:** clone limpo inicia produto, migrations e seed com um comando documentado e sem runtime Python/serviços no host.
- **PRD-HARNESS-02:** seed rerun mantém dois organizadores, participante e chave de parceiro utilizáveis, sem duplicação.
- **PRD-HARNESS-03:** stop encerra containers e libera portas do projeto; start subsequente funciona.
- **PRD-HARNESS-04:** gates incluem lint, testes automatizados e verificações necessárias, retornando código não zero em falha.
- **PRD-CONTRACT-01:** modelos/campos/estados e interfaces internas consumidas nas waves estão documentados, sem contratos duplicados.
- **PRD-HARNESS-05:** AGENTS.md e README mapeiam comandos, endereços, credenciais fictícias da seed, artefatos por feature, decisões e PRs paralelos conforme o brief.
- **PRD-STATE-01:** arquivo de estado lista todas as features e reflete estado real, PR, commit avaliado, veredito e caminho do relatório mais recente sem reportar trabalho não feito.
- **PRD-EVAL-01:** cada feature recebe avaliação por agente/contexto independente, relatório por item com evidência real e relatório imutável após commit; reprovação cria novo relatório. A avaliação independente de F07 é bifásica para evitar autorreferência: antes de emitir o relatório F07, C11 audita F01–F06 integradas e aprovadas; o resultado/relatório F07 desta execução não é pré-requisito dessa auditoria. Depois do commit do relatório F07, o integrador atualiza o estado do projeto e executa uma reconciliação somente de leitura de F01–F07, verificando resultados mais recentes PASS, relatórios rastreáveis e imutáveis, commits avaliados integrados em `main` e coerência do estado. `completed` depende dessa reconciliação e de todos os demais critérios do enunciado; falha em F07 mantém a feature aberta para correção e nova avaliação.

### F02
- **PRD-IAM-01:** participante cria conta com nome, e-mail e senha; entra/sai e acessa apenas seus próprios ingressos.
- **PRD-IAM-02:** organizadores existem via seed, não por cadastro público; visitante/participante não acessam área de organizador.
- **PRD-IAM-03:** autorização no backend impede listar, ler ou alterar evento de outro organizador por lista, URL direta ou ID manipulado (R13).

### F03
- **PRD-EVENT-01:** criar/editar exige nome, início futuro, local, lotação inteira >=1 e preço >0 em reais; início passado é rejeitado inclusive ao editar (R01).
- **PRD-EVENT-02:** evento nasce draft e não aparece na vitrine nem API; published não cancelado aparece em ambas e aceita compra (R02).
- **PRD-EVENT-03:** lotação não reduz abaixo das vagas ocupadas e pode aumentar; preço novo afeta apenas compras futuras (R03).
- **PRD-EVENT-04:** organizador lista somente eventos próprios na área de gestão e cada evento tem URL própria de gestão, limitada ao organizador proprietário (R04, R13).

### F04
- **PRD-TICKET-01:** compra unitária web/API cria ticket pending, ocupa vaga imediatamente e responde sem aguardar gateway (R05–R07).
- **PRD-TICKET-02:** compra é um ticket, com código único; participante vê evento, status e código dos próprios tickets (R06, R09).
- **PRD-TICKET-03:** lotação nunca é excedida; por duas rodadas em eventos novos, 30 compras simultâneas via API para capacidade 5 resultam exatamente em 5 respostas 202 e 25 respostas 409/sold_out (R05, R07).
- **PRD-TICKET-04:** check-in verifica na ordem exata: ticket ausente/outro evento; evento cancelado; status diferente de confirmed; já usado; liberar entrada, exibindo mensagens literais (R10).
- **PRD-TICKET-05:** checked-in é dado separado do status; ingresso confirmado continua contando como confirmado e checked-in (R10, R12).
- **PRD-TICKET-06:** quando não há vaga, a vitrine exibe exatamente “Ingressos esgotados” no lugar da compra ou como resposta à tentativa (R07).

### F05
- **PRD-PAYMENT-01:** cartão precisa ter 16 dígitos antes de criar ticket; final 0001 aprova e 0002 recusa em 2–5 s; 0003 aprova e 0004 recusa em 30–40 s; demais finais recusam em 2–5 s (R06, R08).
- **PRD-PAYMENT-02:** gateway é simulado por padrão, compra não espera resposta; sucesso confirma ticket e recusa muda para declined e libera vaga (R05, R08).
- **PRD-PAYMENT-03:** dispatch durável, retry/reconciliação e tratamento idempotente não perdem compra nem duplicam efeitos.

### F06
- **PRD-API-01:** `GET /api/partner/events`, `POST /api/partner/events/{eventId}/purchases`, `GET /api/partner/tickets/{ticketId}` seguem campos, tipos, statuses e erros do enunciado.
- **PRD-API-02:** as três rotas sem chave ou com chave errada retornam HTTP 401 `{"error":"unauthorized"}`; compra aplica validação na ordem especificada: body inválido 422 `invalid_request`, evento indisponível 404 `event_not_available`, sem vagas 409 `sold_out`.
- **PRD-API-03:** compra via API usa o mesmo serviço do site e conta para lotação, pagamentos, check-in, cancelamento e painel; consulta retorna qualquer ticket com `checkedIn` independente do status (R02, R05–R12).
- **PRD-API-04:** ticket inexistente retorna 404 `ticket_not_found`; IDs são strings e respostas seguem exemplos do brief.

### F07
- **PRD-CANCEL-01:** organizador cancela evento publicado; operação é irreversível, remove evento de vitrine/API, impede novas compras, edição e republicação (R11).
- **PRD-CANCEL-02:** em até 10 s, tickets confirmed tornam-se refunded e pending tornam-se cancelled; resposta gateway posterior não muda esses estados (R11).
- **PRD-REPORT-01:** painel combina vendas web/API e mostra exatamente Confirmados, Pendentes, Check-ins, Vagas disponíveis, Receita e Estornados segundo R05/R12.
- **PRD-REPORT-02:** receita soma preço congelado na compra somente de confirmed; pending/refunded não geram receita. Check-in não altera status (R03, R12).
- **PRD-CANCEL-03:** evento cancelado mostra zero vagas disponíveis, inclusive no painel/API quando aplicável (R05, R11).

## Critérios cross-feature e integração

Cada aresta do grafo tem pelo menos um critério; estes itens também aparecem no contrato de ao menos uma feature envolvida.

| ID | Dependência | Critério verificável |
|---|---|---|
| PRD-X01 | F01 → F02 | Seed de F01 provisiona organizer A/B e participante; F02 autentica e aplica seus papéis. |
| PRD-X02 | F01 → F03 | Subida F01 aplica migrations/seed e F03 cria evento com identificadores definidos pelo contrato. |
| PRD-X03 | F01 → F04 | Teste de concorrência usa PostgreSQL real, múltiplas conexões e gates containerizados. |
| PRD-X04 | F02 → F04 | Participante autenticado compra e vê seu ticket; participante não acessa gestão/check-in. |
| PRD-X05 | F03 → F04 | Compra só referencia evento published, com snapshot de preço e capacidade configurados em F03. |
| PRD-X06 | F04 → F05 | Ticket pending já ocupa vaga antes do gateway; aprovação/recusa altera estado e disponibilidade via contrato comum. |
| PRD-X07 | F03 → F06 | Listagem API só expõe published não cancelados, com `availableSeats` conforme inventário comum. |
| PRD-X08 | F04 → F06 | Compra API chama o mesmo caso de uso que web e consulta ticket devolve estado/código/checkedIn corretos. |
| PRD-X09 | F03 → F07 | Cancelar evento o remove imediatamente das consultas públicas e impede edição/republicação. |
| PRD-X10 | F04 → F07 | Cancelamento transforma estados conforme regra e painel recalcula tickets/vagas sem confundir check-in. |
| PRD-X11 | F05 → F07 | Gateway lento concluído após cancelamento não reverte refunded/cancelled; receita só considera confirmed. |
| PRD-X12 | F06 → F07 | Tickets API participam dos mesmos números e transições de cancelamento que tickets web. |
| PRD-X13 | F01 → F05 | O harness F01 inicia os serviços de fila reais usados por F05, que executa aprovações/recusas nos tempos padrão e lento sem runtime Python ou broker no host. |
| PRD-X14 | F01 → F06 | O ambiente/seed local de F01 fornece a chave de parceiro ativa e o harness Docker; F06 autentica as três rotas, rejeita chaves ausentes/inválidas e atende chamadas válidas. |
| PRD-X15 | F01 → F07 | O clone limpo e os comandos Docker de F01 iniciam o sistema integrado exercitado pelo fluxo F07 e permitem teardown/restart com seed funcional. |

## Rastreabilidade R01–R13

| Regra | Critérios PRD |
|---|---|
| R01 | PRD-EVENT-01 |
| R02 | PRD-EVENT-02, PRD-API-03 |
| R03 | PRD-EVENT-03, PRD-REPORT-02 |
| R04 | PRD-EVENT-04 |
| R05 | PRD-TICKET-01, PRD-TICKET-03, PRD-CANCEL-03, PRD-REPORT-01 |
| R06 | PRD-TICKET-01, PRD-TICKET-02, PRD-PAYMENT-01 |
| R07 | PRD-TICKET-03 |
| R08 | PRD-PAYMENT-01, PRD-PAYMENT-02 |
| R09 | PRD-TICKET-02 |
| R10 | PRD-TICKET-04, PRD-TICKET-05 |
| R11 | PRD-CANCEL-01, PRD-CANCEL-02, PRD-CANCEL-03 |
| R12 | PRD-TICKET-05, PRD-API-03, PRD-REPORT-01, PRD-REPORT-02 |
| R13 | PRD-IAM-02, PRD-IAM-03, PRD-EVENT-04 |

## Definition of Done

Uma feature só fica `completed` após implementação no commit indicado, contrato integralmente aprovado por avaliador independente com evidência real e relatório imutável, integração via PR em `main`, gates cross-feature aplicáveis aprovados e estado atualizado. O projeto só conclui após fluxo avaliador 1–18 em clone limpo, todos R01–R13 rastreados, duas rodadas de concorrência com resultado exigido, wave paralela comprovada em PRs e documentação consistente.
