# Bom Dia, Dev

[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green.svg)](LICENSE)

Notícias, artigos, vagas e eventos do mundo da tecnologia, em português do Brasil, atualizados todo dia de manhã. Projeto de código aberto, gratuito, sem assinatura e sem anúncios.

> **Status: Fase 1 concluída, falta publicar.** A base do site, as telas de Notícias e Artigos, a coleta do Hacker News e do TabNews, a tradução e os avisos de falha estão prontos e testados. Falta a publicação (Etapa 5): banco de produção, hospedagem, a coleta diária agendada e a revisão dos textos legais. O site ainda não está no ar.

## A ideia

Boa parte do melhor conteúdo de tecnologia está em inglês e espalhada em muitas fontes. O Bom Dia, Dev coleta o que há de mais relevante, traduz o título e o resumo para o português e leva você ao conteúdo original. A meta é ter conteúdo novo no ar todo dia, até as 06:59 (horário de Brasília).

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
| Notícias | [Hacker News](https://github.com/HackerNews/API) | API oficial. O histórico da primeira coleta usa o [HN Search, da Algolia](https://github.com/algolia/hn-search). O resumo vem da descrição declarada na página de origem. |
| Artigos | [TabNews](https://github.com/filipedeschamps/tabnews.com.br) | Já em português. Usado conforme os termos do site. |
| Vagas (Fase 2) | Repositórios comunitários de vagas no GitHub | Como `frontendbr/vagas` e `backend-br/vagas`. |
| Eventos (Fase 2) | Listas comunitárias no GitHub e cadastro manual | Cada lista é conferida antes de entrar. |

O **Dev.to não é usado**: os [termos de uso](https://dev.to/terms) permitem só a visualização pessoal e não comercial e proíbem a exibição pública do conteúdo. Ele só entraria com autorização do DEV Community. Outras fontes de artigos serão pesquisadas depois.

Os itens são escolhidos por relevância (pontos ou reações na fonte) e passam por um filtro de tema com 8 categorias, para o site continuar só com tecnologia. Textos em inglês são traduzidos automaticamente e trazem o aviso “Traduzido automaticamente”. O site só publica em português: com a chave do Gemini configurada, uma falha na tradução não salva o item e a próxima coleta tenta de novo; sem a chave, o item fica como rascunho no painel de administração para você traduzir ou publicar.

## Tecnologia

- **Python 3.13 com Django**, com páginas geradas no servidor.
- **PostgreSQL** em produção e SQLite no desenvolvimento local.
- **API Gemini, do Google, no nível gratuito** para a tradução de títulos e resumos (o Google Cloud Translation funciona como alternativa).
- **GitHub Actions** para a coleta diária (prevista para a Etapa 3), programada para as 05:40 (horário de Brasília).
- **Render** para a hospedagem, no plano gratuito.

## Como rodar

Você precisa do [Git](https://git-scm.com/) e do [uv](https://docs.astral.sh/uv/). Os comandos abaixo são para o PowerShell, no Windows.

```
git clone https://github.com/vitorganu/BomDia-Dev.git
cd BomDia-Dev
uv venv --python 3.13
uv pip install -r requirements.txt
.venv/Scripts/Activate.ps1
copy .env.example .env
python manage.py migrate
python manage.py carregar_categorias
python manage.py seed_demo
python manage.py runserver
```

Depois abra `http://127.0.0.1:8000/`. O arquivo `.env.example` já traz `DEBUG=true`, que o desenvolvimento precisa: sem ele, o projeto assume produção e exige uma `SECRET_KEY`. O `seed_demo` cria 30 itens de demonstração, todos marcados com “[DEMO]”.

Outros comandos úteis:

```
pytest                                              # roda os testes
python manage.py createsuperuser                    # cria o usuário do painel /admin/
python manage.py coletar --fonte todas --dry-run    # testa a coleta, sem gravar nada
```

A coleta de verdade só roda para fontes marcadas como “Termos verificados” e “Ativa” no painel de administração, depois de você ler os termos de uso de cada site. A tradução precisa de uma chave da API Gemini (`GEMINI_API_KEY` no `.env`), criada de graça em [aistudio.google.com](https://aistudio.google.com); sem ela, os itens em inglês viram rascunho. Para publicar o site, siga o [`docs/DEPLOY.md`](docs/DEPLOY.md).

## Estrutura do repositório

```
config/          configurações do Django e rotas
core/            Home, Fale Conosco, Termos e Privacidade
conteudo/        modelos, listas, busca, painel de administração e categorias
coleta/          coletores, filtro de tema, seleção, tradução e o comando coletar
templates/       páginas HTML
static/          CSS e JavaScript do menu
docs/
  PROJETO.md     documento completo do projeto: decisões, requisitos e telas
  CONTRATOS.md   contrato entre as áreas do código
  CATEGORIAS.md  as 8 categorias e suas palavras-chave
  DEPLOY.md      passo a passo para publicar na Render
  telas/         rascunhos das telas
  legal/         rascunho de Termos de Uso, Política de Privacidade e Regras da Comunidade
  progresso/     relatório de cada agente em cada etapa
AGENTS.md        regras para os agentes de IA que ajudam a construir o projeto
```

## Roadmap

- [x] **Etapa 0:** fundação do projeto Django, modelos e contrato entre as áreas.
- [x] **Etapa 1:** coletor do TabNews, lógica das listas, base visual, Home e páginas legais.
- [x] **Etapa 2:** coletor do Hacker News, tradução, telas de Notícias e Artigos e preparação para produção.
- [x] **Etapa 3:** coleta diária automática com aviso de falha por e-mail, acessibilidade e integração.
- [x] **Etapa 4:** fechamento da Fase 1.
- [ ] **Etapa 5:** publicação (banco de produção, Render e coleta diária agendada).
- [ ] **Fase 2:** Vagas e Eventos.
- [ ] **Fase 3:** Comunidade.

## Como contribuir

O projeto é construído em etapas pequenas, por agentes de IA e pelo autor, cada um com sua área de arquivos para não haver conflito. Antes de propor qualquer mudança, leia o [`AGENTS.md`](AGENTS.md), o [`docs/PROJETO.md`](docs/PROJETO.md) e o [`docs/CONTRATOS.md`](docs/CONTRATOS.md). Ideias e sugestões podem ser abertas como *issues*. Um guia de contribuição completo virá depois da Fase 1.

Regras que valem para qualquer contribuição:

- Nunca coloque senhas, chaves de acesso ou e-mails reais no código. Use variáveis de ambiente e o arquivo `.env`, que não vai para o Git.
- Os testes não podem acessar a internet.
- O site só publica conteúdo sobre tecnologia, em português do Brasil.
- O site não exibe o texto completo de conteúdo de terceiros.
- Toda fonte nova precisa ter os termos de uso conferidos antes de entrar.

## Conteúdo de terceiros e pedidos de remoção

Títulos, resumos e links exibidos no site pertencem aos seus autores e fontes. O Bom Dia, Dev não produz esse conteúdo. Se você é autor ou titular de algo exibido aqui e quer que saia do ar, escreva para **contatobomdiadev@gmail.com** com o endereço da página e o motivo do pedido.

## Licença

O código é distribuído sob a [licença MIT](LICENSE). A licença cobre o código, e **não** o conteúdo de terceiros exibido no site.
