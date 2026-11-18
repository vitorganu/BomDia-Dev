# Etapa 3 — Codex

## 1. Workflows do GitHub Actions

- Criado `.github/workflows/coleta-diaria.yml` com execução diária às 05:40 em
  `America/Sao_Paulo`. A documentação oficial atual do GitHub confirma suporte
  ao campo `timezone`, então não foi necessário usar 08:40 UTC.
- Incluídos disparo manual com `fonte`, `dias` e `dry_run`; concorrência sem
  cancelamento; timeout de 20 minutos; permissão somente de leitura; secrets
  vindos do contexto `secrets.*` no ambiente; credencial Google gravada em arquivo
  temporário sem imprimir o conteúdo; e comando de coleta sem `migrate`.
- Criado `.github/workflows/testes.yml` para pull requests e push na `main`, sem
  secrets.
- Usadas as ações oficiais `actions/checkout@v7` e `actions/setup-python@v7`,
  versões principais mais recentes confirmadas na documentação consultada.

## 2. Alertas por e-mail

- O comando `coletar` envia o erro por fonte, o resumo de todas as fontes e a data
  e hora para `ALERTA_EMAIL` quando há falha. Uma exceção geral também gera aviso.
- Falha no envio SMTP fica no log e não substitui o erro original da coleta.
- Sem destinatário, o aviso é registrado no log. Coletas bem-sucedidas e dry-run
  não enviam aviso de falha.
- Itens salvos como rascunho por falta de tradução geram uma mensagem separada,
  com a quantidade e a orientação para decisão no painel de administração.

## 3. Tentativas de rede

- Hacker News e TabNews repetem até duas vezes falhas de conexão, timeout, HTTP
  429 e HTTP 5xx, com espera crescente.
- A limitação de uma requisição por segundo do TabNews é aplicada em cada
  tentativa. `coleta/pagina.py` não recebeu tentativas adicionais.

## 4. Documentação

- Criado `docs/COLETA.md` com secrets, credencial Google, exemplo de SMTP Gmail,
  execução manual e primeira coleta com sete dias, leitura dos logs e resposta a
  avisos. Também registra o desligamento de agendamentos públicos após 60 dias
  sem atividade.

## 5. Testes e verificações

- `uv run --python 3.13 --with-requirements requirements.txt pytest`: **92 testes
  passaram**. As chamadas de rede dos novos testes foram simuladas e as mensagens
  verificadas com `mail.outbox`.
- `uv run --python 3.13 --with-requirements requirements.txt python manage.py check`:
  sem problemas.
- Os dois workflows foram lidos por um parser YAML independente (PyYAML usado
  apenas no comando de validação; não foi adicionado ao projeto).
- `git diff --check` e compilação sintática de `coleta/` passaram.
- O comando real `coletar --dry-run` foi tentado, mas as APIs externas não
  resolveram por DNS neste ambiente. A execução simulada do comando e os testes
  existentes de dry-run passaram. Não foram usados secrets reais, portanto SMTP,
  conexão ao banco remoto, Google Translation e execução dentro do GitHub Actions
  não puderam ser validados com credenciais de produção.

## 6. Não feito, pendências, dúvidas e PEDIDOS

- Não alterei `conteudo/`, `config/`, migrações, horários, limites nem lógica de
  seleção; não adicionei dependências ao projeto nem incluí segredos reais.
- Não há PEDIDO de alteração fora da área do Codex nesta etapa.
- Para operação, ainda é necessário cadastrar os secrets reais no repositório e
  fazer a primeira coleta manual com `dias=7`.
- Nenhuma dúvida bloqueante identificada.
