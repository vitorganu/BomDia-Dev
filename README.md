# Bom Dia, Dev

[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green.svg)](LICENSE)

Notícias, artigos, vagas e eventos do mundo da tecnologia, em português do Brasil, atualizados todo dia de manhã. Projeto de código aberto, gratuito, sem assinatura e sem anúncios.

> **Status: em planejamento.** O projeto ainda não tem código. A Fase 1 está dividida em etapas (0 a 4) e a Etapa 0, que cria a base do projeto, ainda não começou. Este README será atualizado conforme cada etapa terminar.

## A ideia

Boa parte do melhor conteúdo de tecnologia está em inglês e espalhada em muitas fontes. O Bom Dia, Dev coleta o que há de mais relevante, traduz o título e o resumo para o português e leva você ao conteúdo original. Todo dia, até as 06:59 (horário de Brasília), há conteúdo novo no ar.

O site **não republica textos de terceiros**. Para cada item ele mostra só o título, um resumo curto, o autor (ou “Não informado”), a data, a fonte e o link para o original.

## O que o site terá

| Módulo | O que mostra | Fase |
| --- | --- | --- |
| Home | Artigos e notícias recentes | 1 |
| Notícias | De 1 a 3 por dia, com destaque, filtro por categoria e busca | 1 |
| Artigos | Até 10 por dia por fonte, com destaque, filtro por categoria e busca | 1 |
| Fale Conosco, Termos e Privacidade | Contato (inclui pedidos de remoção) e páginas legais | 1 |
| Vagas | Vagas de tecnologia, com filtro por nível e busca | 2 |
| Eventos | Eventos online e presenciais, com filtro e busca | 2 |
| Comunidade | Mensagens, respostas e curtidas, com login obrigatório e moderação | 3 |

## De onde vem o conteúdo

| Conteúdo | Fonte | Observação |
| --- | --- | --- |
| Notícias | [Hacker News](https://github.com/HackerNews/API) | API oficial. O resumo vem da descrição declarada na página de origem. |
| Artigos | [TabNews](https://github.com/filipedeschamps/tabnews.com.br) e [Dev.to](https://dev.to/api) | Usados conforme os termos de cada site. |
| Vagas | Repositórios comunitários de vagas no GitHub | Como `frontendbr/vagas` e `backend-br/vagas`. |
| Eventos | Listas comunitárias no GitHub e cadastro manual | Cada lista é conferida antes de entrar. |

Os itens são escolhidos por relevância (pontos ou reações na fonte) e passam por um filtro de tema, para o site continuar só com tecnologia. Textos em outros idiomas são traduzidos automaticamente e trazem o aviso “Traduzido automaticamente”.

## Tecnologia prevista

- **Python com Django** (a confirmar na Etapa 0, que funciona como protótipo).
- **PostgreSQL** em produção e SQLite no desenvolvimento local.
- **Google Cloud Translation** para a tradução de títulos e resumos.
- **GitHub Actions** para a coleta diária, programada para as 05:40 (horário de Brasília).
- **Render** para a hospedagem, no plano gratuito.

## Estrutura do repositório

Hoje existem apenas os documentos:

```
AGENTS.md        regras para os agentes de IA que ajudam a construir o projeto
CLAUDE.md        aponta para o AGENTS.md
LICENSE          licença MIT
docs/
  PROJETO.md     documento completo do projeto: decisões, requisitos e telas
  telas/         rascunhos das telas (Home.pdf e Comunidade.png)
  legal/         rascunho de Termos de Uso, Política de Privacidade e Regras da Comunidade
```

A Etapa 0 cria as pastas de código previstas: `config/`, `core/`, `conteudo/`, `coleta/`, `templates/` e `static/`.

## Como rodar

As instruções serão escritas na Etapa 0, junto com o código. Os comandos previstos são:

```
python manage.py runserver                          # abre o site
python manage.py seed_demo                          # cria itens de exemplo
python manage.py coletar --fonte todas --dry-run    # testa a coleta sem gravar
pytest                                              # roda os testes
```

## Roadmap

- [ ] **Etapa 0:** fundação do projeto Django, modelos e contrato entre as áreas.
- [ ] **Etapa 1:** coletor do TabNews, lógica das listas e base visual com Home e páginas legais.
- [ ] **Etapa 2:** coletores do Hacker News e do Dev.to, tradução, telas de Notícias e Artigos e preparação para produção.
- [ ] **Etapa 3:** coleta diária automática com aviso de falha por e-mail, acessibilidade e integração.
- [ ] **Etapa 4:** fechamento e publicação da Fase 1.
- [ ] **Fase 2:** Vagas e Eventos.
- [ ] **Fase 3:** Comunidade.

## Como contribuir

O projeto é construído em etapas pequenas, por agentes de IA e pelo autor, cada um com sua área de arquivos para não haver conflito. Antes de propor qualquer mudança, leia o [`AGENTS.md`](AGENTS.md) e o [`docs/PROJETO.md`](docs/PROJETO.md). Ideias e sugestões podem ser abertas como *issues*. Um guia de contribuição completo virá depois da Fase 1.

Regras que valem para qualquer contribuição:

- Nunca coloque senhas, chaves de acesso ou e-mails reais no código. Use variáveis de ambiente.
- Os testes não podem acessar a internet.
- O site só publica conteúdo sobre tecnologia, em português do Brasil.
- O site não exibe o texto completo de conteúdo de terceiros.

## Conteúdo de terceiros e pedidos de remoção

Títulos, resumos e links exibidos no site pertencem aos seus autores e fontes. O Bom Dia, Dev não produz esse conteúdo. Se você é autor ou titular de algo exibido aqui e quer que saia do ar, escreva para **[E-MAIL DE CONTATO]** com o endereço da página e o motivo do pedido.

## Licença

O código é distribuído sob a [licença MIT](LICENSE). A licença cobre o código, e **não** o conteúdo de terceiros exibido no site.
