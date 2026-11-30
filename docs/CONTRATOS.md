# Contratos entre áreas — atualizado na Etapa 3

Este documento registra as interfaces estáveis do projeto e as regras que as três áreas
(Claude, Codex e Antigravity) respeitam. Mudanças incompatíveis devem ser coordenadas entre as áreas.

## Áreas de cada agente

| Agente | Pode editar |
| --- | --- |
| Claude | `config/`, `conteudo/`, `requirements.txt`, `.env.example`, `docs/CONTRATOS.md`, arquivos de deploy |
| Codex | `coleta/`, `.github/` |
| Antigravity | `core/`, `templates/`, `static/` |

Cada agente escreve só o próprio relatório em `docs/progresso/`. Migrações, dependências e `config/` são
só do Claude.

## Aplicativos e modelos

### `conteudo`

- `Fonte`: `nome`, `url`, `tipo` (`rss`, `api`, `manual`), `idioma`, `termos_verificados`, `ativa`, `criada_em`.
- `Categoria`: `nome`, `slug`, `ordem`.
- `PalavraChave`: `palavra` única no catálogo e FK `categoria`.
- `ItemConteudo`: `tipo` (`noticia` ou `artigo`), `titulo_original`, `titulo_pt`, `resumo_original`,
  `resumo_pt`, `idioma_original`, `traduzido`, `autor`, `fonte`, `url_original` única, `publicado_em`,
  `coletado_em` (automático), `relevancia`, M2M `categorias` e `publicado`.
  - `publicado=False` significa rascunho (por exemplo, sem tradução) ou item despublicado por pedido de remoção.
  - `autor_exibicao` devolve “Não informado” quando `autor` é vazio. `titulo_exibicao` e `resumo_exibicao`
    devolvem o texto em português quando preenchido e, senão, o original.
  - **A URL só pode ser `http` ou `https`.** `save()` levanta `ValueError` e `clean()` levanta `ValidationError`
    para qualquer outro esquema (`javascript:`, `ftp:`, `data:`...).
  - Índice de listagem: `item_tipo_pub_data_idx` (`tipo`, `publicado`, `-publicado_em`).
- Painel de administração: busca por título, autor e endereço original; ações **Despublicar** (pedido de
  remoção) e **Publicar**. Ver `docs/REMOCAO.md`.
- Conteúdo integral de terceiros não deve ser guardado nem exibido. Use título, resumo curto (até 300
  caracteres), nome da fonte e link original.

### `core`

Home, Fale Conosco, Termos e Privacidade.

### `coleta`

Coletores, filtro de tema, seleção, tradução, busca segura de páginas e o comando `coletar`. Detalhes na
seção “Coleta”.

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

Páginas de erro: `templates/404.html` e `templates/500.html`. O Django os usa sozinho; não é preciso
configurar `handler404` nem `handler500`.

## Views, templates e contexto

- Home e páginas institucionais: views em `core/views.py`. Listas e detalhes: views em `conteudo/views.py`.
- Templates: `base.html`; `core/home.html`, `core/fale_conosco.html`, `core/termos.html`,
  `core/privacidade.html`; `conteudo/lista.html` e `conteudo/detalhe.html`; `404.html` e `500.html`.
- Estáticos: `static/css/tokens.css`, `static/css/base.css`, `static/css/componentes.css` e
  `static/js/menu.js` (menu recolhível no celular).
- Home recebe `noticias_recentes` e `artigos_recentes` (5 itens cada).
- Fale Conosco, Termos e Privacidade recebem `email_contato`.
- Detalhe recebe `item` e `tipo`.
- Listas (`/noticias/` e `/artigos/`) aceitam `?categoria=<slug>`, `?q=<texto>` e `?pagina=<n>`, que
  funcionam juntos. Recebem: `tipo`, `titulo_pagina`, `destaque` (item mais relevante dos últimos 7 dias,
  dentro da categoria escolhida; `None` se não houver ou se houver busca), `pagina` (paginador, 20 itens),
  `categorias` (todas, em ordem), `categoria_atual` (slug ou vazio; slug desconhecido é ignorado), `termo`
  (até 100 caracteres) e `parametros_url` (categoria e busca, **sem** a página, para os links de paginação).
- A busca procura o texto (sem diferenciar maiúsculas) no título, no resumo e no autor. Não diferencia
  acentos apenas se o banco permitir; no SQLite, não.
- O destaque também aparece na lista de itens (decisão de design atual).

### Convenções de HTML e acessibilidade

- O menu lateral marca o item atual pela rota (`request.resolver_match.url_name`); não há blocos `nav_*`.
- `aria-current="page"` só vale no menu lateral (há teste). Os chips de categoria usam `aria-current="true"`.
- Uma página tem exatamente um `h1` (na Home ele é visível só para leitores de tela, com `.sr-only`),
  `lang="pt-BR"`, o link “Pular para o conteúdo” e `aria-label` em todo `<nav>`.
- `500.html` é independente: HTML completo, sem `extends`, sem tags de template e sem banco.
- Alvos de toque de pelo menos 44 px, foco visível e `prefers-reduced-motion` respeitado.

## Selectors

- `conteudo.selectors.recentes(tipo, n)`: itens publicados, ordenados por `-publicado_em, -id`.
- `conteudo.selectors.listar(tipo, categoria_slug="", termo="")`: filtrados por categoria e busca.
- `conteudo.selectors.destaque(tipo, categoria_slug="", dias=7)`: o de maior relevância, ou `None`.

## Coleta

### Estruturas

- `coleta.coletores.base.ItemColetado` (dataclass): `titulo_original`, `url_original`, `publicado_em`, `autor`,
  `resumo_original`, `relevancia`, `tipo` (`artigo` por padrão), `idioma_original` (`pt-BR` por padrão),
  `titulo_pt`, `resumo_pt`, `traduzido`, `categorias` e `publicado` (`True` por padrão).
- `ColetorBase.coletar() -> list[ItemColetado]`.

### Coletores

- **Hacker News** (`ColetorHackerNews.coletar(dias=1)`): tipo `noticia`, idioma `en`, autor vazio (quem
  posta o link não é o autor do texto), relevância = pontos.
  - Modo diário (`dias=1`): as 30 primeiras de `topstories`, só histórias com URL, das últimas 24 horas.
  - Histórico (`dias>1`, no máximo 7): **uma consulta por dia** (calendário de Brasília) ao HN Search da
    Algolia, até 40 resultados por dia.
  - O resumo vem da meta description da página de origem (`coleta.pagina.buscar_resumo`).
- **TabNews** (`ColetorTabNews.coletar()`): tipo `artigo`, idioma `pt-BR`, API `/api/v1/contents` com
  estratégia `relevant`, 100 por página, no máximo 3 páginas, 1 requisição por segundo.
  - A lista **não traz o texto**. `completar(item)` busca o conteúdo completo só dos itens escolhidos e monta
    o resumo (até 300 caracteres, sem markdown, imagens, links soltos nem blocos de código).
- **Dev.to: não é usado.** Os termos de uso proíbem a exibição pública. `--fonte devto` dá erro de propósito
  e `todas` não o inclui.

### Etapas do processamento (`coleta.servicos`)

`processar_fonte(nome, dry_run=False, dias=1, coletor=None, buscar_pagina=None)` devolve
`(stats, selecionados)` e executa, na ordem:

1. coletar da fonte;
2. filtro de tema (`coleta.filtros`): título e resumo, palavra inteira, sem diferenciar maiúsculas nem
   acentos; item sem nenhuma palavra-chave é descartado e os restantes recebem todas as categorias que casam;
3. descartar itens cuja `url_original` já está no banco (**antes** da seleção);
4. escolher (`coleta.selecao.selecionar(itens, tipo, limite=None)`): artigos, os de maior relevância até
   `LIMITE_DIARIO_ARTIGOS` por fonte; notícias, a mais relevante e, se tiverem relevância >=
   `NOTICIA_CORTE_RELATIVO` x a da primeira, a 2ª e a 3ª (máximo `LIMITE_DIARIO_NOTICIAS`). O limite desconta o
   que a fonte já coletou no dia (rodar duas vezes não ultrapassa o limite). No modo diário, a janela de 24 h
   conta como um dia; no histórico, a regra vale por dia de Brasília;
5. completar o resumo dos itens escolhidos (TabNews: conteúdo completo; Hacker News: meta description);
6. traduzir título e resumo, se `idioma_original` não for português;
7. gravar (`salvar_itens`), a menos que seja `--dry-run`.

`stats`: `fonte`, `buscados`, `filtrados`, `ja_existentes`, `escolhidos`, `traduzidos`, `sem_traducao`,
`falhas_traducao`, `salvos`.

`coleta.servicos.coletar(fonte="todas", dry_run=False, dias=1)` devolve `(resultados, erros)`. Uma fonte que
falha não impede as outras. `todas` = Hacker News e TabNews.

### Tradução (`coleta.traducao.traduzir(textos, idioma_origem) -> (lista, bool)`)

- Dois provedores, escolhidos por `coleta.traducao.provedor_ativo()`: **Gemini** (nível gratuito, chamada REST
  com `GEMINI_API_KEY`, modelo `GEMINI_MODELO` ou `gemini-3.1-flash-lite`) e **Google Cloud Translation** v2
  (NMT, destino `pt`, texto puro, `GOOGLE_APPLICATION_CREDENTIALS`). `TRADUCAO_PROVEDOR` força um deles; vazio
  usa o Gemini se houver chave e, senão, o Google. Sem nenhum, devolve o texto original e `False`.
- O Gemini recebe um array JSON de textos e deve devolver um array JSON com a mesma quantidade (validado). O
  prompt trata os textos de terceiros como dados, nunca como instruções.
- Nos testes (`pytest`), as credenciais do `.env` são ignoradas.
- Teto de `LIMITE_CARACTERES_TRADUCAO_DIA` caracteres por execução; cache de textos já traduzidos no processo.
- **Em lote:** os itens escolhidos de um idioma vão numa só chamada (título e resumo de cada um). Se o modelo
  devolver uma resposta inválida, tenta item a item. `GEMINI_MODELO` aceita vários modelos separados por
  vírgula (o próximo é usado se o anterior ficar indisponível). Limite atingido ou servidor ocupado (429, 5xx):
  até 5 tentativas, com espera crescente ou o `Retry-After` do serviço.
- **Sem tradução, sem publicação:**
  - **Sem nenhum provedor configurado:** o item de outro idioma é salvo com `publicado=False` (rascunho) e conta
    em `sem_traducao`; o autor traduz no painel.
  - **Com provedor configurado e falha na tradução** (serviço ocupado, limite, teto diário): o item **não é
    salvo** e conta em `falhas_traducao`. A próxima coleta tenta de novo, e nada fica preso como rascunho.

### Busca segura de páginas (`coleta.pagina.buscar_resumo(url, session=None)`)

Só `http` e `https`; resolve o nome e recusa endereços privados, locais, de loopback e reservados, também a
cada redirecionamento; no máximo 3 redirecionamentos; timeout (2 s de conexão, 4 s de leitura); lê no máximo
200 KB e só se o conteúdo for `text/html`; sem cookies. Levanta `PaginaInsegura` (subclasse de `ValueError`).

### Comando `python manage.py coletar`

- Argumentos: `--fonte hackernews|tabnews|todas` (`devto` existe só para recusar), `--dry-run` e `--dias N`
  (padrão 1; use 7 na primeira coleta).
- `--dry-run` não grava nada nem envia e-mail, e ignora a regra de fonte ativa.
- Imprime um resumo por fonte e termina com código diferente de zero se alguma fonte falhou.
- **Avisos por e-mail** para `ALERTA_EMAIL` (sem ele, só registra no log; falha no envio não esconde o erro
  da coleta):
  - “Falha na coleta diária — Bom Dia, Dev”: quais fontes falharam, o erro, o resumo e a data e hora;
  - “Itens aguardando revisão no Bom Dia, Dev”: quantos itens ficaram como rascunho por falta de tradução;
  - “Tradução indisponível — Bom Dia, Dev”: quantos itens não foram traduzidos nem salvos (a próxima coleta repete).
- Falhas anteriores ao comando (instalação de dependências, `SECRET_KEY` ausente) não geram esse e-mail; valem
  as notificações de falha do próprio GitHub.

## Regras para coletores

- Aceitar só URLs `http` e `https` em `url_original`; qualquer outro esquema descarta o item.
- Respeitar os limites dos campos: título até 300 caracteres, resumo até 300, autor até 160 e URL até 1000.
  Truncar o resumo em vez de recusar o item.
- Criar itens com `get_or_create(url_original=...)`. Para um item que já existe, atualizar no máximo
  `relevancia`. **Nunca alterar `publicado`**: o autor pode ter despublicado o item por pedido de remoção.
- Coletar só de `Fonte` com `ativa=True` e `termos_verificados=True` (em `--dry-run` não vale). Uma `Fonte` criada
  pelo código nasce com as duas marcações desligadas.
- Itens que já estão no banco saem antes da seleção do dia.
- Toda chamada de API tem limite de páginas ou de itens. Nunca percorrer uma lista inteira.
- Até 2 novas tentativas, com espera crescente, em falhas de rede, HTTP 429 e 5xx nas chamadas de API (não na
  busca segura de páginas). TabNews: no máximo 1 requisição por segundo.
- Todo coletor identifica o projeto no `User-Agent`.
- Toda fonte nova precisa ter os termos de uso conferidos antes de entrar.

## Automação (GitHub Actions)

- `.github/workflows/coleta-diaria.yml`: agendado para 05:40 em `America/Sao_Paulo` (campo `timezone` do cron);
  execução manual com as entradas `fonte`, `dias` e `dry_run`; uma coleta por vez (`concurrency`), limite de
  20 minutos e permissão só de leitura. Não roda `migrate` (a Render migra no deploy). Agendamentos só rodam na
  branch padrão e o GitHub os desativa depois de 60 dias sem atividade no repositório público.
- `.github/workflows/testes.yml`: `pytest` em cada pull request e em push para a `main`, sem secrets.
- Secrets do repositório: `SECRET_KEY`, `DATABASE_URL`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`,
  `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL`, `EMAIL_CONTATO`, `ALERTA_EMAIL` e
  `GEMINI_API_KEY`, `GEMINI_MODELO` (opcional) e `GOOGLE_CREDENTIALS_JSON` (opcional; conteúdo do JSON; o workflow o grava num arquivo temporário e define
  `GOOGLE_APPLICATION_CREDENTIALS`). Guia completo em `docs/COLETA.md`.

## Categorias

`conteudo/fixtures/categorias_iniciais.json` e `docs/CATEGORIAS.md` definem 8 categorias (IA, Engenharia,
Dados, Segurança, Web e Mobile, Nuvem e DevOps, Hardware e Mercado) e 143 palavras-chave.
`python manage.py carregar_categorias` cria o que falta sem sobrescrever o que o autor editou (roda em todo
deploy). `seed_demo` carrega o catálogo se ele estiver vazio.

## Configuração e ambiente

`config/settings.py` lê `.env` via python-dotenv. **Valor vazio equivale a variável não definida.**
Variáveis: `DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL`, `DATABASE_SSL`,
`SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS`, `LOG_LEVEL`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`,
`EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `EMAIL_TIMEOUT`, `DEFAULT_FROM_EMAIL`, `EMAIL_CONTATO`, `ALERTA_EMAIL`,
`GOOGLE_APPLICATION_CREDENTIALS`, `GEMINI_API_KEY`, `GEMINI_MODELO`, `TRADUCAO_PROVEDOR`,
`LIMITE_DIARIO_NOTICIAS` (3), `LIMITE_DIARIO_ARTIGOS` (10 por fonte),
`NOTICIA_CORTE_RELATIVO` (0.5), `DIAS_PRIMEIRA_COLETA` (7) e `LIMITE_CARACTERES_TRADUCAO_DIA` (20000).

- **`DEBUG` é falso por padrão.** Em desenvolvimento, copie `.env.example` para `.env` (ele traz
  `DEBUG=true`). Sem `DEBUG=true`, o projeto assume produção: exige `SECRET_KEY`, redireciona para HTTPS,
  usa cookies seguros e WhiteNoise. Os testes (`pytest`) sempre rodam em modo de desenvolvimento.
- `DATABASE_URL` vazio usa SQLite. Em produção, `DATABASE_SSL` liga sozinho. A coleta no GitHub Actions também
  roda em modo produção: precisa de `SECRET_KEY` e `DATABASE_URL`.
- Sem `EMAIL_HOST`, os e-mails são impressos no terminal (backend de console).
- Variáveis já definidas no sistema têm prioridade sobre o `.env`.
- **`.env.example` é versionado e não pode estar no `.gitignore`.** O `.env` real nunca vai para o Git.
- Hospedagem: `render.yaml`, `build.sh` e `docs/DEPLOY.md`.

## Comandos e testes

- O projeto usa **Python 3.13** (`.python-version`; o 3.15 ainda não compila uma dependência de teste).
- Sem ativar ambiente: `uv run --python 3.13 --with-requirements requirements.txt <comando>`.
  Com ambiente: `uv venv --python 3.13`, `uv pip install -r requirements.txt` e `.venv/Scripts/Activate.ps1`.
- `python manage.py migrate`, `carregar_categorias`, `seed_demo` (30 registros fictícios idempotentes),
  `runserver`, `createsuperuser`, `coletar --fonte todas --dry-run`, `check` e `pytest`.
- Testes em `conteudo/` (listas, produção, segurança), `coleta/` (coletores, filtros, seleção, tradução, e-mails)
  e `core/` (acessibilidade e páginas de erro). Não acessam a internet; usar `responses` para simular HTTP.

## Documentos do repositório

`docs/PROJETO.md` (decisões e requisitos), `docs/CATEGORIAS.md`, `docs/COLETA.md` (automação),
`docs/DEPLOY.md` (publicação), `docs/REMOCAO.md` (pedidos de remoção), `docs/telas/` (rascunhos),
`docs/legal/` (textos legais em rascunho) e `docs/progresso/` (relatório de cada agente em cada etapa).

## Limitações conhecidas

- A busca não ignora acentos no SQLite.
- A seleção por pontuação não detecta notícias repetidas sobre o mesmo assunto.
- No Hacker News, o filtro de tema olha só o título (o resumo vem depois, só dos itens escolhidos).
- A busca segura de páginas valida o endereço antes de conectar, mas não fixa o IP da conexão (risco residual
  de troca de DNS).
- O teto de tradução vale por execução, não por dia de calendário.
- A tradução por IA pode errar, e o texto de terceiros vai ao modelo como dado. O prompt manda ignorar
  ordens contidas no texto, mas não há garantia absoluta. Revise as traduções nos primeiros dias.
- No nível gratuito do Gemini, o Google pode usar o conteúdo enviado para melhorar os produtos dele.

## Fora do escopo da Fase 1

Login, vagas, eventos, favoritos e comunidade.
