# Regras para agentes — Bom Dia, Dev

Projeto: site de notícias, artigos, vagas e eventos de tecnologia em português do Brasil, feito com Django. Antes de começar, leia docs/PROJETO.md, docs/CONTRATOS.md (depois da Etapa 0) e os rascunhos em docs/telas/.

## Regras gerais
- Responda e comente em português do Brasil. Nomes de modelos, funções e variáveis do domínio em português sem acento (Noticia, Fonte, coletar).
- Trabalhe só na branch e na pasta que o prompt indicar. Nunca faça commit na main.
- Edite só os arquivos da sua área (tabela abaixo). Se precisar mudar algo fora dela, NÃO mude: anote um PEDIDO no seu relatório e continue com o resto.
- Não crie migrações, não adicione dependências e não mude config/. Isso é só do Claude. As dependências já estão em requirements.txt.
- Não implemente nada fora do escopo da etapa (login, comunidade, vagas, eventos, favoritos). Não “melhore” o que não foi pedido.
- Nunca coloque senhas, chaves ou e-mails reais no código ou nos testes. Use variáveis de ambiente e o arquivo .env (que não vai para o Git).
- Testes não podem acessar a internet. Use respostas simuladas.
- Antes de terminar, rode `pytest` e `python manage.py check`. Faça commits pequenos, com mensagem em português.
- Ao terminar, escreva docs/progresso/etapaN-<agente>.md com: o que foi feito, o que ficou pendente, dúvidas e PEDIDOS.
- Na dúvida, pare e pergunte. Não adivinhe.

## Áreas de cada agente
- Claude: config/, conteudo/, requirements.txt, .env.example, docs/CONTRATOS.md, arquivos de deploy
- Codex: coleta/, .github/
- Antigravity: core/, templates/, static/
- Todos: apenas o próprio relatório em docs/progresso/