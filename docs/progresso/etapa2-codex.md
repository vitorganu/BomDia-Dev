# Etapa 2 — Codex

## Resultado item por item

1. **Hacker News — concluído:** `coleta/coletores/hackernews.py` lê a lista
   `topstories` e no máximo 30 histórias via API Firebase oficial para coleta
   diária. Histórias `story` com URL viram notícia, com score, data, autor vazio
   e idioma `en`. Dados dos últimos sete dias usam a busca pública HN/Algolia,
   limitada a 3 páginas de 100 hits. Documentação consultada:
   https://github.com/HackerNews/API e https://hn.algolia.com/api. A API Firebase
   declara não ter rate limit; a interface de busca é servida publicamente por
   Algolia. Não encontrei proibição de leitura nas fontes consultadas; sua página
   de termos geral trata de serviços contratados e não descreve especificamente
   o endpoint HN. A atribuição “Search by Algolia” deve ser mantida onde a busca
   histórica for usada.
2. **Resumo de origem — concluído:** `coleta/pagina.py` busca apenas após seleção;
   confere HTTP/S e DNS público, revalida redirecionamentos, recusa destinos
   locais/privados/reservados, limita redirects a 3, timeout curto, sem cookies,
   User-Agent do projeto, só `text/html` e leitura até 200 KB. Extrai `og:description`
   antes da meta description e limita a 300 caracteres; sem descrição fica vazio.
3. **Janela de dias — concluído com teto:** `--dias` padrão 1, máximo processado 7.
   Dia atual usa a API Firebase oficial; janela histórica usa até 3 páginas de 100
   resultados da busca pública. A seleção de notícias ocorre separadamente por dia.
4. **Dev.to — NÃO implementado por restrição dos termos:** a API pública de leitura
   está documentada em https://developers.forem.com/api, mas os Termos atuais
   concedem licença de visualização pessoal, não comercial e transitória, e vedam
   cópia, espelhamento e exibição pública dos materiais. Fonte consultada:
   https://dev.to/terms (seção 2). O uso pretendido republicaria metadados/resumos
   no site público. Por isso não criei `devto.py` nem habilitei sua coleta; o
   comando retorna erro claro para `--fonte devto` e continua processando as
   outras fontes em `--fonte todas` antes de retornar status não zero.
5. **Tradução — concluído:** `coleta/traducao.py` usa `google.cloud.translate_v2`
   Basic, modelo `nmt`, `format_="text"`, destino `pt`. Sem credenciais retorna
   os textos originais e `traduzido=False`. O contador respeita
   `LIMITE_CARACTERES_TRADUCAO_DIA` (fallback 20.000); cache em memória evita
   enviar texto repetido à API. Documentação oficial consultada:
   https://docs.cloud.google.com/translate/docs/advanced/nmt e
   https://docs.cloud.google.com/translate/docs/reference/rest/v2/translate.
6. **Orquestração e comando — concluído para Hacker News e TabNews:** itens já
   persistidos são removidos dos candidatos antes da seleção; fontes são criadas
   inativas e com termos não verificados; dry-run não cria Fonte, traduz nem grava.
   Falhas por fonte são registradas, as demais fontes continuam, e o comando
   encerra com erro se alguma fonte falhou. Resumo informa buscados, filtrados,
   existentes, escolhidos, traduzidos e salvos.
7. **Testes — concluído para os componentes implementados:** respostas HTTP
   simuladas com `responses`, incluindo filtros, seleção diária, URLs, SSRF,
   redirecionamento privado, corpo grande, tipo não HTML, fonte existente,
   preservação de publicação, cache/teto de tradução, paginação limitada e
   continuidade após falha de fonte.

## Validações

- `uv run --python 3.13 --with-requirements requirements.txt pytest`: **63 passaram**.
- `uv run --python 3.13 --with-requirements requirements.txt python manage.py check`:
  nenhum problema.
- Hacker News, coleta diária em `--dry-run`: consultou API e exibiu um item elegível;
  nenhum registro foi gravado.
- Hacker News, `--dias 7 --dry-run`: buscou 290 resultados em 3 páginas, filtrou
  50, selecionou 2 após agrupar por dia; nenhum registro foi gravado.
- Tradução real com credenciais do autor: **não executada**, pois não havia
  credenciais disponíveis neste ambiente. A implementação foi validada com cliente
  simulado.
- Dev.to: **não executado**, em respeito à restrição dos termos descrita acima.

## O que NÃO foi feito

- Não criei coletor Dev.to nem publiquei conteúdo dessa fonte sem autorização.
- Não implementei GitHub Actions, envio de e-mail, vagas ou eventos.
- Não alterei `conteudo/`, `config/`, migrações ou `.github/`.
- Não fiz commit nem push.

## PEDIDOS

- Solicitar autorização explícita ao DEV Community para exibir seus títulos e
  resumos em um agregador público antes de implementar/ativar esse coletor.
- Confirmar com o autor a política de atribuição da busca histórica HN/Algolia e
  manter o crédito “Search by Algolia”. A página de API não expõe termos
  específicos do endpoint além dos termos gerais dos serviços Algolia.
- Configurar as credenciais Google Cloud no ambiente local para validar a
  tradução real em um item novo selecionado.
