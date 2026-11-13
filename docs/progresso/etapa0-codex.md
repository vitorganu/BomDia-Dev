# Etapa 0 — Codex

## Revisão item a item

1. **Concluído:** criados e registrados `core` e `coleta`; todas as URLs pedidas
   estão declaradas em `config/urls.py`.
2. **Concluído:** mantido `ItemConteudo` único com `tipo`, `titulo_pt` e
   `resumo_pt`; `Tag` removida e substituída por `Categoria` (`nome`, `slug`,
   `ordem`) e `PalavraChave`; M2M `categorias`; admin, seed e testes atualizados.
   A migração inicial foi removida e regenerada pelo comando Django. Banco local
   anterior removido.
3. **Concluído:** settings reorganizadas por blocos, dotenv, variáveis requeridas,
   SSL opt-in e `STATICFILES_DIRS`; `.env.example` sem valores reais.
4. **Concluído:** requirements inclui Django, psycopg, python-dotenv, whitenoise,
   gunicorn, requests, beautifulsoup4, google-cloud-translate, pytest,
   pytest-django e responses, todos com limites superiores.
5. **Concluído:** `recentes(tipo, n)` filtra publicados e ordena por data decrescente.
6. **Concluído:** rotas, views, templates e CSS provisórios disponíveis para as
   páginas solicitadas.
7. **Concluído:** contextos Home, lista, detalhe e contato seguem os nomes e valores
   especificados; listas paginam 20 itens.
8. **Concluído:** seed cria 30 amostras fictícias `[DEMO]`, com tipos equilibrados,
   datas nos últimos dez dias, relevâncias variadas e categorias; é idempotente.
9. **Concluído:** fixture e `docs/CATEGORIAS.md` propõem três categorias com 15
   palavras-chave cada, em português e inglês.
10. **Concluído:** esqueletos documentados de coleta aceitam `--fonte` e `--dry-run`,
    sem coleta real.
11. **Concluído:** `docs/CONTRATOS.md` descreve modelos, rotas, templates, contexto,
    CSS, selectors, coleta, comandos e ambiente.
12. **Concluído:** testes cobrem modelos, unicidade, selectors, idempotência e HTTP
    200 nas rotas pedidas. Resultados finais abaixo.
13. **Concluído:** este relatório discrimina entrega e pendências.

## O que NÃO foi feito

- Nenhum coletor real, acesso de rede ou tradução.
- Nenhum login, vaga, evento, favorito ou comunidade.
- Nenhuma busca ou filtro funcional e nenhuma tela final de produção.
- A proposta de categorias não foi aprovada pelo autor.
- Não houve commit ou push.

## Dúvidas

- Categorias/palavras-chave são propostas; precisam de aprovação antes da coleta
  real depender delas.
- Configuração de serviços de e-mail e credenciais de tradução permanece a cargo
  do autor por variáveis de ambiente.

## PEDIDOS

- Aprovar ou ajustar a lista inicial em `docs/CATEGORIAS.md`.
- Conferir termos de uso das fontes antes de ativar qualquer fonte.
- Escolher e preencher localmente as configurações de banco, e-mail e tradução
  quando a etapa correspondente for iniciada.

## Verificações finais

- `pytest`: 11 passaram.
- `python manage.py check`: nenhum problema identificado.
- `python manage.py makemigrations --check --dry-run`: nenhuma mudança detectada.
- `seed_demo`, primeira execução: 30 itens criados; segunda execução: os mesmos
  30 já existiam, sem duplicação.
- `git status`: branch `etapa0/fundacao`; alterações locais listadas pelo comando,
  sem commit ou push.
