# Etapa 0 — Codex

## Feito

- Criada a base do projeto Django com configurações por ambiente, SQLite local e opção PostgreSQL por `DATABASE_URL`.
- Criados os modelos iniciais de fonte, tag e item de conteúdo, com URL original única, campos de tradução e referência à fonte.
- Incluídos migração inicial, cadastro no admin, contrato entre áreas, testes iniciais e comando idempotente `seed_demo` com conteúdo fictício.
- Criado `requirements.txt` com Django, driver PostgreSQL e ferramentas de teste.

## Pendente

- Conferência adicional: `python manage.py makemigrations --check --dry-run` retornou `No changes detected`; `git diff --check` não apontou problemas.
- Confirmar as decisões de tecnologia e hospedagem ainda marcadas como pendentes em `docs/PROJETO.md`.
- Criar as telas e os coletores nas etapas responsáveis.

## Dúvidas

- Nenhuma decisão pendente foi assumida como resolvida. `ItemConteudo` representa os tipos notícia e artigo em uma tabela comum para garantir unicidade global de URL.
- O comando `seed_demo` executa `migrate` antes de inserir amostras, para funcionar em uma instalação limpa; a segunda execução confirmou que não duplica os itens.

## Saídas solicitadas

Comandos executados por `uv run --with-requirements requirements.txt`:

### `pytest`

```text
============================= test session starts =============================
platform win32 -- Python 3.15.2, pytest-8.4.2, pluggy-1.7.0
django: version: 5.2.19, settings: config.settings (from ini)
rootdir: D:\projetos\BomDiaDev
configfile: pytest.ini
plugins: django-4.14.0
collected 2 items

conteudo\tests.py ..                                                     [100%]

============================== 2 passed in 0.25s ==============================
```

### `python manage.py check`

```text
System check identified no issues (0 silenced).
```

### `python manage.py seed_demo`

```text
criado: Exemplo: novidades em Python
criado: Exemplo: introdução a bancos de dados
Dados de demonstração prontos.
```

Na segunda execução:

```text
já existia: Exemplo: novidades em Python
já existia: Exemplo: introdução a bancos de dados
Dados de demonstração prontos.
```

## PEDIDOS

- Nenhum.
