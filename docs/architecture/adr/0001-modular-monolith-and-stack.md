# ADR-0001: Monólito modular e stack Python containerizada

- **Status:** Aceito para o MVP
- **Contexto:** avaliador opera clone local em Linux/macOS, com Docker/Git/Node no host; produto deve usar Python, interface web e API fixa sem deploy.
- **Decisão:** um monólito modular em Python 3.13/Django 5.2 LTS, DRF, Django Templates/Bootstrap, PostgreSQL, Celery/Redis, Gunicorn, pytest, Playwright e Ruff. Dependências e imagens serão travadas após compatibilidade testada.
- **Alternativas:** serviços separados (mais operação e consistência distribuída), API/frontend SPA (mais stack e esforço sem benefício aceito), SQLite (não adequado para garantia de concorrência exigida).
- **Consequências:** módulos compartilham processo e banco, mas possuem ownership/contratos explícitos; transações locais mais simples; execução e ferramentas ocorrem via Docker.
- **Referências de compatibilidade consultadas:** Django lista 5.2 LTS com suporte estendido até abril de 2028; DRF declara suporte a Django 5.2 e Python 3.13. Validar pins reais em F01 antes da implementação. [Django supported versions](https://www.djangoproject.com/download/), [DRF requirements](https://www.django-rest-framework.org/).
