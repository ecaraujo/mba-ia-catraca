# ADR-0002: PostgreSQL como autoridade de lotação

- **Status:** Aceito para o MVP
- **Contexto:** R07 exige que 30 compras simultâneas para cinco vagas nunca vendam mais que a lotação; vitrine e API concorrem sobre o mesmo evento.
- **Decisão:** `transaction.atomic` + `SELECT FOR UPDATE` sobre a linha Event; dentro do lock revalidar estado e capacidade, contar pending+confirmed e criar no máximo um pending ticket. Edição de lotação usa o mesmo lock.
- **Alternativas:** lock em memória (não cobre processos), optimistic version sem retry (mais complexidade e risco de resposta indevida), update condicional agregado (viável mas exige contador materializado consistente). Constraints continuam como defesa adicional.
- **Consequências:** hot event serializa brevemente por evento; não aguardar gateway na transação; testes devem usar PostgreSQL real, conexões separadas e repetir o caso obrigatório duas vezes.
