# Etapa 1 — Codex

## Resultado por item pedido

1. **Termos e API:** consultados o README oficial do repositório TabNews e os
   Termos de Uso. O repositório declara que APIs públicas podem ser usadas em
   projetos relacionados respeitando os termos; os termos consultados não
   proíbem leitura da API. Fontes: https://github.com/filipedeschamps/tabnews.com.br
   e https://www.tabnews.com.br/termos-de-uso. O endpoint público usado é
   `/api/v1/contents` com estratégia `relevant`; a documentação pública de
   parâmetros é comunitária e incompleta. A integração usa apenas GET, User-Agent
   identificando BomDiaDev, timeout e intervalo mínimo de 1 segundo.
2. **Coletor:** criado `ColetorTabNews`, que mapeia título, autor, data, URL,
   tabcoins como relevância e resumo limitado a 300 caracteres; só aceita HTTP/S.
3. **Filtro:** palavras-chave do banco são normalizadas sem acentos e escapadas
   para regex; correspondência é de palavra/frase inteira e retorna todas as
   categorias encontradas.
4. **Seleção:** artigos ordenados por relevância e limitados pela configuração;
   notícias selecionam o topo e até dois seguintes acima do corte relativo.
5. **Persistência:** `salvar_itens` cria via URL única, adiciona categorias em
   itens novos, atualiza no máximo a relevância em itens existentes e preserva
   sempre `publicado`.
6. **Fonte:** a rotina cria TabNews como API em `pt-BR`, inativa e com termos não
   verificados. O usuário deve revisar os termos no painel e habilitar a fonte.
   Dry-run não cria fonte nem grava conteúdo e ignora o estado da fonte.
7. **Comando:** `coletar --fonte tabnews [--dry-run]` implementado; erros de rede
   são reportados com mensagem clara.
8. **Testes:** respostas HTTP simuladas com `responses`; cobertura de mapeamento,
   filtro, seleção de uma a três notícias, preservação de despublicação e URLs.

## O que NÃO foi feito

- Não foram implementados Hacker News, Dev.to, tradução, GitHub Actions ou e-mail.
- Não alterei `conteudo/`, `config/` nem migrações.
- Não alterei `.github/`.
- Não foi habilitada a fonte TabNews; termos requerem conferência manual no admin.

## PEDIDOS

- Conferir os Termos de Uso e então marcar `termos_verificados=True` e `ativa=True`
  para a fonte TabNews no painel administrativo antes de uma coleta que grave dados.
- A documentação de parâmetros da API localizada é comunitária e declara estar
  incompleta; validar mudanças de formato caso a API evolua.
