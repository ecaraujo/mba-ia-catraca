# F03 — Contrato de avaliação independente

Status: F03-C01–C08 passaram na avaliação independente do commit `09129cfe69a825cb65a47ca57a956cf536518915`; gates Docker completos e suíte específica também passaram.

## Pré-requisitos

Clone e serviços via harness F01; organizadores A/B da seed; avaliador independente; após integração F02, sessões próprias para A e B; executar comandos/scripts do README.

## Itens verificáveis

| ID | Critério PRD | Verificação | Resultado esperado |
|---|---|---|---|
| F03-C01 | PRD-EVENT-01 | Criar evento com início passado; tentar capacidade 0, decimal ou preço <=0 | Cada entrada inválida é rejeitada; nenhum registro inválido persiste |
| F03-C02 | PRD-EVENT-01 | Criar e editar evento para início futuro válido | Aceito; evento mantém data/hora/local/capacidade/preço corretamente |
| F03-C03 | PRD-EVENT-02 | Consultar storefront e `GET /api/partner/events` antes/depois de publicar | Draft ausente; published disponível nas duas consultas |
| F03-C04 | PRD-EVENT-03 | Com tickets ocupando vagas, reduzir lotação abaixo deles e depois aumentar | Redução rejeitada; aumento aceito e disponibilidade coerente |
| F03-C05 | PRD-EVENT-03 / PRD-REPORT-02 | Alterar preço entre duas compras e comparar valores congelados | Ticket antigo preserva preço anterior; ticket novo usa novo preço |
| F03-C06 | PRD-EVENT-04 / PRD-IAM-03 | Acessar a URL própria como A, depois como B/participante/visitante | Apenas A vê controles e dados; acesso não autorizado sem vazamento |
| F03-C07 | PRD-X02 | Subir ambiente limpo e validar evento contra contrato de IDs/estado F01 | Migração, seed e identificadores compatíveis sem redefinição |
| F03-C08 | Enunciado, passo 11 / PRD-EVENT-04 / PRD-IAM-03 | Após login, navegar pela barra para Meus eventos; A/B consultam a lista; participante e visitante tentam acessar a área pela URL | Organizador é encaminhado para a gestão e encontra navegação para Meus eventos/Criar evento/Sair; cada um vê só os próprios eventos; não-organizadores não recebem dados |

## Evidência e veredito

Registrar request/response, screenshots ou saídas de comandos, commit, data/hora, ferramenta/modelo e ambiente. PASS exige evidência por item; o avaliador não corrige código. Relatórios de rodadas distintas são arquivos separados e imutáveis após commit.
