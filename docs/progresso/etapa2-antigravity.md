# Etapa 2 — Antigravity

## Resultado item por item

1. **Chips de categoria em `lista.html` — Feito:**
   - Adicionada barra de chips de categoria acima da lista com a opção "Todos" e as categorias dinâmicas vindas de `categorias`.
   - Links preservam a busca ativa (`?categoria=<slug>&q=<termo>`), e a busca preserva a categoria selecionada através de input oculto.
   - O chip ativo recebe a classe `chip--ativo` e o atributo acessível `aria-current="true"` (sem usar `aria-current="page"`, reservado exclusivamente para o menu lateral).
   - Estilizado com flex-wrap para quebrar linha fluidamente em telas estreitas e celulares.

2. **Campo de busca — Feito:**
   - Formulário GET com atributo `role="search"` e label acessível (`.sr-only`), exibindo dinamicamente o texto "Pesquisa por Notícia ou Autor" ou "Pesquisa por Artigo ou Autor", conforme `tipo`.
   - Campo oculto preserva `categoria_atual`.
   - Exibe o `termo` atual no campo e botão com ícone SVG de lupa.
   - Quando há busca ativa (`termo`), exibe o link "Limpar busca".

3. **Cartão Destaque — Feito:**
   - Exibido no topo da lista apenas quando `destaque` existe (automaticamente omitido pelo backend durante buscas ativas).
   - Apresenta selo verde "Destaque", título ligado ao detalhe do item, resumo, autor (`autor_exibicao`), data formatada e nome da fonte.
   - Apenas texto e tipografia sem imagens externas, alinhado aos rascunhos.

4. **Selo "Traduzido" e propriedades de exibição — Feito:**
   - Cada cartão da lista exibe o selo discreto "Traduzido" quando `item.traduzido` for verdadeiro.
   - Utilizadas consistentemente as propriedades `item.titulo_exibicao`, `item.resumo_exibicao` e `item.autor_exibicao`.

5. **Paginação e estado vazio — Feito:**
   - Paginação preserva parâmetros via `parametros_url` (categoria e busca).
   - Mensagem de estado vazio personalizada para buscas sem retorno ("Nenhum resultado para ...") acompanhada do link para limpar a busca, e mensagem padrão quando a categoria/lista estiver vazia.

6. **Página de detalhe (`detalhe.html`) — Feito:**
   - Hierarquia visual revisada com espaçamento adequado, link de retorno ("← Voltar para Notícias/Artigos"), selos de tipo e tradução.
   - Tag `<title>` atualizada dinamicamente com o título do item (`{{ item.titulo_exibicao }} — Bom Dia, Dev`).
   - Resumo em bloco destacado e aviso de tradução automática legível.
   - Botão de ação "Ler na fonte original" em verde de alto contraste, com ícone de link externo (`rel="noopener noreferrer"` e `target="_blank"`).

7. **Limpeza de blocos de navegação obsoletos — Feito:**
   - Removidos os blocos legados `nav_home`, `nav_noticias` e `nav_artigos` dos templates filhos (`home.html`, `fale_conosco.html`, `termos.html` e `privacidade.html`). O menu lateral em `base.html` resolve o estado ativo via `request.resolver_match.url_name`.

8. **Execução de `seed_demo` e validação visual — Feito:**
   - `seed_demo` executado com sucesso carregando os 30 registros de demonstração (15 notícias e 15 artigos) e categorias.
   - Capturas de tela geradas em resolução desktop (1280x900) e mobile (390x844).

---

## O que NÃO foi feito (fora do escopo da etapa)

- Não foi implementado ícone de salvar/favoritos (funcionalidade pendente de decisão de produto).
- Não foram adicionadas imagens de terceiros (fontes sem cessão de direitos).
- Não foram implementados login, perfil de usuário, vagas, eventos ou comunidade.
- Nenhum código JavaScript adicional foi inserido (mantido apenas o script acessível de toggle do menu mobile).
- Nenhuma alteração foi realizada em views, models, regras de negócio ou contratos.
- Os textos legais de Termos de Uso e Política de Privacidade foram preservados integralmente.

---

## Validações e Testes

- `uv run --python 3.13 --with-requirements requirements.txt pytest`: **70 testes passaram** (100% de sucesso).
- `uv run --python 3.13 --with-requirements requirements.txt python manage.py check`: 0 problemas identificados.
- Navegação por teclado: testada a acessibilidade com foco visível (`:focus-visible`) e link "Pular para o conteúdo".

---

## Capturas de Tela

As capturas de tela foram geradas e estão arquivadas no diretório `docs/progresso/capturas_etapa2/`:

1. **Home (Desktop - 1280px):** `capturas_etapa2/home_desktop.png`
2. **Home (Mobile - 390px):** `capturas_etapa2/home_mobile.png`
3. **Notícias com Destaque e Chips (Desktop):** `capturas_etapa2/noticias_desktop.png`
4. **Notícias (Mobile - 390px):** `capturas_etapa2/noticias_mobile.png`
5. **Notícias com Filtro de Categoria (Desktop):** `capturas_etapa2/noticias_filtro_desktop.png`
6. **Notícias com Busca Ativa (Desktop):** `capturas_etapa2/noticias_busca_desktop.png`
7. **Artigos com Destaque e Chips (Desktop):** `capturas_etapa2/artigos_desktop.png`
8. **Artigos (Mobile - 390px):** `capturas_etapa2/artigos_mobile.png`
9. **Detalhe de Notícia (Desktop):** `capturas_etapa2/detalhe_desktop.png`
10. **Detalhe de Notícia (Mobile - 390px):** `capturas_etapa2/detalhe_mobile.png`

---

## PEDIDOS

- Nenhum pedido de alteração de models ou views nesta etapa. Todos os contratos foram cumpridos e atendidos.
