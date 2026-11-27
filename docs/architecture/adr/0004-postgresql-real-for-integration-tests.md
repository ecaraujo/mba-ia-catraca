# ADR-0004: PostgreSQL real em testes transacionais

- **Status:** Aceito para o MVP
- **Contexto:** SQLite e mocks não reproduzem os locks e semântica do banco usados para R07.
- **Decisão:** unit tests podem isolar lógica, mas integração/concorrência roda no PostgreSQL via container; concorrência usa conexões independentes e HTTP simultâneo.
- **Alternativas:** SQLite in-memory, mocks de ORM, lock local.
- **Consequências:** gates exigem Docker, levam mais tempo e são representativos; todos os testes continuam executáveis sem Python host.
