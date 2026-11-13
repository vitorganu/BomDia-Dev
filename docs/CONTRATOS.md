# Contratos entre áreas — Etapa 0

Este documento registra as interfaces estáveis entregues nesta etapa. Mudanças
incompatíveis devem ser coordenadas entre as áreas.

## Aplicativos e modelos

### `conteudo`

- `Fonte`: `nome`, `url`, `tipo` (`rss`, `api`, `manual`), `idioma`,
  `termos_verificados`, `ativa`, `criada_em`.
- `Categoria`: `nome`, `slug`, `ordem`.
- `PalavraChave`: `palavra` única no catálogo e FK `categoria`.
- `ItemConteudo`: `tipo` (`noticia` ou `artigo`), `titulo_original`, `titulo_pt`,
  `resumo_original`, `resumo_pt`, `idioma_original`, `traduzido`, `autor`, `fonte`,
  `url_original` única, `publicado_em`, `coletado_em`, `relevancia`, M2M `categorias`
  e `publicado`. `autor_exibicao` fornece “Não informado” quando autor é vazio.
- Conteúdo integral de terceiros não deve ser guardado nem exibido. Use título,
  resumo curto, nome da fonte e link original.
- Coletores devem usar `url_original` como identificador para evitar duplicidade.

### `core` e `coleta`

- `core` mantém páginas institucionais e Home.
- `coleta` mantém contratos e orquestração futura. Esta etapa não implementa rede,
  tradução ou persistência de coletas reais.

## URLs

| Nome | Caminho |
| --- | --- |
| `home` | `/` |
| `noticias` | `/noticias/` |
| `noticia_detalhe` | `/noticias/<int:pk>/` |
| `artigos` | `/artigos/` |
| `artigo_detalhe` | `/artigos/<int:pk>/` |
| `fale_conosco` | `/fale-conosco/` |
| `termos` | `/termos/` |
| `privacidade` | `/privacidade/` |

## Views, templates e contexto

- Home e páginas institucionais: views em `core/views.py`; templates
  `core/home.html`, `core/fale_conosco.html`, `core/termos.html`,
  `core/privacidade.html`.
- Listas e detalhes: views em `conteudo/views.py`; templates
  `conteudo/lista.html` e `conteudo/detalhe.html`.
- `base.html` é o template comum em `templates/base.html`.
- Home recebe `noticias_recentes` e `artigos_recentes` (5 itens por lista).
- Listas recebem `tipo`, `titulo_pagina`, `destaque` (None nesta etapa), `pagina`
  (Django paginator, 20 itens), `categorias`, `categoria_atual` e `termo`.
- Detalhe recebe `item` e `tipo`. Contato recebe `email_contato`.
- Arquivos CSS: `static/css/tokens.css`, `static/css/base.css` e
  `static/css/componentes.css`.

## Selectors e coleta

- `conteudo.selectors.recentes(tipo, n)`: queryset limitado aos itens publicados,
  ordenado por `-publicado_em, -id`.
- `coleta.coletores.base.ItemColetado`: dataclass com título, URL, data, autor,
  resumo e relevância.
- `coleta.coletores.base.ColetorBase.coletar() -> list[ItemColetado]` é o método
  de extensão para coletores por fonte.
- `coleta.servicos.coletar(fonte="todas", dry_run=False)` é o ponto de orquestração.
- `python manage.py coletar --fonte todas --dry-run` aceita esses argumentos,
  mas ainda não consulta fontes nem grava itens.

## Categorias iniciais

`conteudo/fixtures/categorias_iniciais.json` e `docs/CATEGORIAS.md` contêm a
proposta de IA, Engenharia e Dados. A lista requer aprovação do autor antes de
ser considerada definitiva. `seed_demo` carrega esse fixture se o catálogo estiver vazio.

## Configuração e ambiente

`config/settings.py` lê `.env` via python-dotenv e permite variáveis de ambiente:
`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DATABASE_URL`, `DATABASE_SSL` (padrão
false), `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`,
`EMAIL_USE_TLS`, `EMAIL_CONTATO`, `ALERTA_EMAIL`, `GOOGLE_APPLICATION_CREDENTIALS`,
`LIMITE_DIARIO_NOTICIAS` (3), `LIMITE_DIARIO_ARTIGOS` (10 por fonte),
`NOTICIA_CORTE_RELATIVO` (0.5) e `DIAS_PRIMEIRA_COLETA` (7). Sem `DATABASE_URL`,
usa SQLite; SSL só é configurado quando `DATABASE_SSL=true`. `.env.example` não
contém credenciais reais. Não versionar `.env`.

## Comandos e testes

- `python -m pip install -r requirements.txt`
- `python manage.py migrate`
- `python manage.py seed_demo` — cria 30 registros fictícios idempotentes.
- `python manage.py runserver`
- `python manage.py coletar --fonte todas --dry-run` — esqueleto sem rede.
- `pytest` e `python manage.py check`.
- Testes não acessam a internet; quando necessário, usar `responses` para simular HTTP.

## Fora da Etapa 0

Não implementados nesta fundação: coleta real, tradução, filtros e busca funcionais,
login, vagas, eventos, favoritos, comunidade e telas finais. As definições de fontes,
termos de uso e categorias que seguem pendentes no projeto continuam sujeitas à
aprovação do autor.
