# Contratos entre áreas — atualizado na Etapa 2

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
  e `publicado`. `autor_exibicao` fornece “Não informado” quando autor é vazio;
  `titulo_exibicao` e `resumo_exibicao` devolvem o texto em português quando
  preenchido e, senão, o original.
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
| `saude` | `/saude/` (responde `ok`; usada pela hospedagem) |

## Views, templates e contexto

- Home e páginas institucionais: views em `core/views.py`; templates
  `core/home.html`, `core/fale_conosco.html`, `core/termos.html`,
  `core/privacidade.html`.
- Listas e detalhes: views em `conteudo/views.py`; templates
  `conteudo/lista.html` e `conteudo/detalhe.html`.
- `base.html` é o template comum em `templates/base.html`.
- Home recebe `noticias_recentes` e `artigos_recentes` (5 itens por lista).
- Listas (`/noticias/` e `/artigos/`) aceitam os parâmetros `?categoria=<slug>`,
  `?q=<texto>` e `?pagina=<n>`, que funcionam juntos. Recebem: `tipo`,
  `titulo_pagina`, `destaque` (item mais relevante dos últimos 7 dias, dentro da
  categoria escolhida; `None` se não houver ou se houver busca), `pagina` (Django
  paginator, 20 itens), `categorias` (todas, em ordem), `categoria_atual` (slug ou
  vazio; slug desconhecido é ignorado), `termo` (texto da busca, até 100 caracteres)
  e `parametros_url` (querystring com categoria e busca, **sem** a página, para os
  links de paginação: `?{{ parametros_url }}&pagina=2`; pode vir vazia).
- A busca procura o texto (sem diferenciar maiúsculas) no título, no resumo e no autor.
  A busca sem diferenciar acentos não é suportada nesta etapa.
- Detalhe recebe `item` e `tipo`. Contato recebe `email_contato`.
- Arquivos CSS: `static/css/tokens.css`, `static/css/base.css` e
  `static/css/componentes.css`.

## Selectors e coleta

- `conteudo.selectors.recentes(tipo, n)`: queryset limitado aos itens publicados,
  ordenado por `-publicado_em, -id`.
- `conteudo.selectors.listar(tipo, categoria_slug="", termo="")`: itens publicados
  filtrados por categoria e por busca de texto.
- `conteudo.selectors.destaque(tipo, categoria_slug="", dias=7)`: item de maior
  relevância entre os publicados nos últimos `dias` dias, ou `None`.
- `coleta.coletores.base.ItemColetado`: dataclass com título, URL, data, autor,
  resumo e relevância.
- `coleta.coletores.base.ColetorBase.coletar() -> list[ItemColetado]` é o método
  de extensão para coletores por fonte.
- `coleta.servicos.coletar(fonte="todas", dry_run=False)` é o ponto de orquestração.
- `python manage.py coletar --fonte todas --dry-run` aceita esses argumentos,
  mas ainda não consulta fontes nem grava itens.

## Regras para coletores

- Aceitar só URLs `http` e `https` em `url_original`. Qualquer outro esquema
  (por exemplo `javascript:`) descarta o item, porque a URL vira um link no site.
- Respeitar os limites dos campos: título até 300 caracteres, resumo até 300,
  autor até 160 e URL até 1000. Truncar o resumo em vez de recusar o item.
- Criar itens com `get_or_create(url_original=...)`. Para um item que já existe,
  atualizar no máximo `relevancia`. **Nunca alterar `publicado`**: o autor pode ter
  despublicado o item por um pedido de remoção, e a coleta do dia seguinte não pode
  publicá-lo de novo.
- Coletar só de `Fonte` com `ativa=True` e `termos_verificados=True`. Em
  `--dry-run` essa regra não se aplica.
- Palavras-chave: busca de palavra inteira (não casar “java” dentro de “javascript”),
  sem diferenciar maiúsculas nem acentos, escapando caracteres especiais como em
  `C++`, `Node.js` e `CI/CD`. Um item entra em todas as categorias que casarem.

## Categorias iniciais

`conteudo/fixtures/categorias_iniciais.json` e `docs/CATEGORIAS.md` contêm a
proposta ampliada de 8 categorias (IA, Engenharia, Dados, Segurança, Web e Mobile,
Nuvem e DevOps, Hardware e Mercado). Para carregar ou atualizar no banco local:
`python manage.py loaddata categorias_iniciais`. A lista requer aprovação do autor antes de
ser considerada definitiva. `seed_demo` carrega esse fixture se o catálogo estiver vazio.

## Configuração e ambiente

`config/settings.py` lê `.env` via python-dotenv. **Valor vazio equivale a variável
não definida.** Variáveis: `DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`,
`CSRF_TRUSTED_ORIGINS`, `DATABASE_URL`, `DATABASE_SSL`, `SECURE_SSL_REDIRECT`,
`SECURE_HSTS_SECONDS`, `LOG_LEVEL`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`,
`EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL`, `EMAIL_CONTATO`,
`ALERTA_EMAIL`, `GOOGLE_APPLICATION_CREDENTIALS`, `LIMITE_DIARIO_NOTICIAS` (3),
`LIMITE_DIARIO_ARTIGOS` (10 por fonte), `NOTICIA_CORTE_RELATIVO` (0.5),
`DIAS_PRIMEIRA_COLETA` (7) e `LIMITE_CARACTERES_TRADUCAO_DIA` (20000).

- **`DEBUG` é falso por padrão.** Em desenvolvimento, copie `.env.example` para `.env`
  (ele traz `DEBUG=true`). Sem `DEBUG=true`, o projeto assume produção: exige
  `SECRET_KEY`, redireciona para HTTPS, usa cookies seguros e WhiteNoise.
  Os testes (`pytest`) sempre rodam em modo de desenvolvimento.
- `DATABASE_URL` vazio usa SQLite. Em produção, `DATABASE_SSL` liga sozinho.
  Processos de coleta (GitHub Actions) também rodam em modo produção:
  precisam de `SECRET_KEY` e `DATABASE_URL`.
- Sem `EMAIL_HOST`, e-mails são impressos no terminal (backend de console).
- Variáveis de ambiente já definidas no sistema têm prioridade sobre o `.env`.
- `.env.example` não contém credenciais reais. Não versionar `.env`.
- Hospedagem: `render.yaml`, `build.sh` e `docs/DEPLOY.md`.

## Comandos e testes

- O projeto usa **Python 3.13** (o 3.15 ainda não compila uma dependência de teste).
  O arquivo `.python-version` fixa a versão para o `uv`.
- Sem ativar ambiente: `uv run --python 3.13 --with-requirements requirements.txt <comando>`,
  por exemplo `... python manage.py runserver` ou `... pytest`.
- Com ambiente: `uv venv --python 3.13`, `uv pip install -r requirements.txt` e
  `.venv/Scripts/Activate.ps1`.
- `python manage.py migrate`
- `python manage.py seed_demo` — cria 30 registros fictícios idempotentes.
- `python manage.py carregar_categorias` — cria as categorias e palavras-chave da fixture
  sem sobrescrever o que o autor editou (usa o `get_or_create`; roda em todo deploy).
- `python manage.py runserver`
- `python manage.py coletar --fonte todas --dry-run` — esqueleto sem rede.
- `pytest` e `python manage.py check`.
- Testes não acessam a internet; quando necessário, usar `responses` para simular HTTP.

## Fora do escopo da Fase 1

Não implementados: login, vagas, eventos, favoritos e comunidade. As definições de fontes,
termos de uso e categorias que seguem pendentes no projeto continuam sujeitas à
aprovação do autor.
