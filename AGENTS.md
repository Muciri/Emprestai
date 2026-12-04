# Emprestaí

Sistema web para controlar o empréstimo de equipamentos compartilhados. Há três perfis: solicitante, gestor do acervo e administrador. As dez histórias de usuário estão no README e definem o escopo.

## Tecnologia

- Django 5.2 ou mais recente e Python 3.12 ou mais recente
- Dependências com `uv`, com `pyproject.toml` e `uv.lock` versionados
- PostgreSQL no Docker Compose e SQLite fora dele
- Telas com templates do Django
- Idioma `pt-br` e fuso `America/Fortaleza`
- O sistema precisa subir só com `docker compose up`

## Comandos

```sh
uv sync
uv run manage.py test --shuffle
uv run pre-commit run --all-files
docker compose up
```

## Código

- Simples e direto, sem abstrações que o projeto não pede
- Poucos comentários, só quando o motivo não é óbvio
- Não usar travessão nem traço médio
- Regras de negócio nos models, não nas views

## Testes

- Runner padrão do Django, sem pytest
- Separados em `tests/unit/` e `tests/integration/`
- Cobertura acima de 95%
- Cada recusa (histórias 2, 5 e 6) é testada no caminho aceito e no recusado
- Testes de autorização conferem a resposta e o estado do banco
- Nenhum teste pulado

## Commits

- Conventional Commits, em português
- Assinados, de autoria de quem os fez, sem linha de coautoria
- Commits pequenos, de preferência por pull request com revisão

## Como o assistente trabalha

- Passos pequenos, um assunto por vez
- Explicar o que mudou, para quem pediu conseguir explicar depois
- Não fazer commit nem push sem pedido
- Registrar no `PROMPTS.md` o que produzir regra de negócio, models, telas, testes ou esteira, com o pedido como foi enviado e o resultado informado por quem pediu
- Planos e especificações ficam em `docs/`
