# Bom Dia, Dev — Documento de Projeto

*Versão revisada do relatório inicial • atualizada em 21 de novembro de 2026 • Itens marcados com [PREMISSA] são sugestões que o autor pode trocar; o que ainda não foi decidido está em “Pendências” (seção 12).*

## 1. Visão geral

**Nome:** Bom Dia, Dev

**Objetivo:** reunir em um só lugar, em português do Brasil, o melhor conteúdo do mundo tech: notícias, artigos, vagas de emprego e eventos, além de um espaço para a comunidade conversar.

**Público-alvo [PREMISSA]:** desenvolvedores brasileiros de todos os níveis, de estudantes a profissionais, que querem se manter atualizados sem precisar acompanhar dezenas de sites em inglês.

**Problema que resolve:** boa parte do melhor conteúdo de tecnologia está em inglês e espalhada em muitas fontes. O site coleta, traduz e organiza esse conteúdo, sempre apontando para a fonte original.

**Diferencial:** conteúdo internacional já em português, atualizado todo dia, com foco exclusivo em tecnologia e na realidade do mercado brasileiro.

**Modelo:** projeto de código aberto (open source), gratuito, sem assinatura e sem anúncios, de uso livre. Decisão do autor.

## 2. Instruções para IAs que lerem este documento

- Leia o documento inteiro antes de responder qualquer coisa.
- Não assuma nada que esteja em “Pendências” (seção 12): pergunte ao autor primeiro.
- Itens marcados com [PREMISSA] podem ser seguidos, mas o autor pode mudá-los a qualquer momento.
- Respeite as regras gerais (seção 7), principalmente a de direitos autorais.
- Todo texto visível no site, e toda resposta ao autor, deve estar em português do Brasil.
- A fase atual do projeto é a **Fase 1** (seção 10). Não implemente módulos de fases futuras sem pedido.

## 3. Escopo

**Dentro do escopo:**

- Notícias e artigos de tecnologia, coletados automaticamente e exibidos em português do Brasil.
- Vagas de emprego e eventos da área tech.
- Comunidade para troca de mensagens entre devs (fase posterior).
- Busca e filtros por tecnologia, data e fonte.

**Fora do escopo (por enquanto) [PREMISSA]:**

- Aplicativo mobile nativo.
- Hospedagem do texto completo de conteúdo de terceiros.
- Candidatura a vagas dentro do site (o site apenas leva ao link da vaga).
- Venda de ingressos de eventos.
- Assinaturas, planos pagos e anúncios (o site é gratuito e de código aberto).

## 4. Decisões de projeto

Esta seção responde às lacunas que existiam no relatório inicial.

### 4.1 De onde vem o conteúdo [PREMISSA]

- **Notícias [PREMISSA]:** itens mais bem pontuados do dia no [Hacker News](https://github.com/HackerNews/API), pela API oficial, que não exige chave de acesso e não declara limite de requisições. Feeds RSS de veículos brasileiros de tecnologia entram depois que os termos de cada um forem conferidos.
- **Artigos [PREMISSA]:** o [TabNews](https://github.com/filipedeschamps/tabnews.com.br) tem API pública, já publica em português e permite ordenar por relevância, desde que os termos de uso sejam respeitados. **O Dev.to ficou de fora:** os [termos de uso](https://dev.to/terms) permitem só a visualização pessoal e não comercial e proíbem a exibição pública e o espelhamento do conteúdo, então ele só entraria com autorização do DEV Community. Outras fontes de artigos serão pesquisadas depois.
- **Vagas [PREMISSA]:** vagas postadas como issues nos repositórios comunitários do GitHub, como [frontendbr/vagas](https://github.com/frontendbr/vagas/issues) e [backend-br/vagas](https://github.com/backend-br/vagas), lidas pela API do GitHub. Quando a issue é fechada, a vaga sai do site. O cadastro manual complementa.
- **Eventos [PREMISSA]:** listas comunitárias no GitHub, como [eventos-tech-brasil](https://github.com/gefymarcos/eventos-tech-brasil), mais cadastro manual e formulário de sugestão com aprovação. Algumas dessas listas estão desatualizadas, então cada uma deve ser conferida antes de entrar.
- **Comunidade:** conteúdo criado pelos próprios usuários.

**Relevância em vez de volume:** trazer todas as fontes do mundo não é viável (custo, direitos autorais, ruído). O site mostra só os itens mais relevantes de cada fonte, medidos por pontos ou reações, com um limite diário por fonte. Artigos: até 10 por dia por fonte. Notícias: de 1 a 3 por dia, sendo que a mais relevante sempre entra e a 2ª e a 3ª só entram se tiverem ao menos metade da relevância da 1ª [PREMISSA]. Na primeira coleta, o sistema busca os últimos 7 dias, para o site não nascer vazio. A relevância é a pontuação na fonte (pontos ou reações), que mede o interesse dos leitores e não a importância real. Por isso o painel de administração permite despublicar uma notícia. Antes de incluir qualquer fonte, confira se os termos de uso permitem exibir título, resumo e link.

### 4.2 Direitos autorais [PREMISSA]

O site **não copia nem republica textos completos**. Para cada item, exibe somente:

- título (traduzido, se necessário);
- resumo curto (até cerca de 300 caracteres);
- autor, data e nome da fonte;
- botão “Ler na fonte original”, com link para o conteúdo de origem.

Isso mantém o site legalmente mais seguro e já combina com o fluxograma original, que mostra “por onde foi publicado”. Esta decisão deve ser revisada com apoio jurídico caso o projeto vire um produto comercial.

### 4.3 Tradução (decidido)

- **Escolha: API Gemini, do Google, no nível gratuito.** A chave é criada em aistudio.google.com, sem faturamento. O Google Cloud Translation foi o plano inicial, mas pediu um pré-pagamento mínimo de R$ 180 para a forma de pagamento do autor (a documentação do Google diz que certas formas de pagamento exigem pré-pagamento, reembolsável ao encerrar a conta). O código continua aceitando o Google Cloud Translation como alternativa (`TRADUCAO_PROVEDOR`).
- **Só título e resumo são traduzidos**, nunca o artigo completo. Todo item traduzido exibe o aviso “Traduzido automaticamente” e o idioma original, e o texto original fica guardado junto da tradução.
- **Como funciona:** os itens escolhidos vão numa só chamada; a resposta é validada (mesma quantidade de textos); o prompt trata o texto de terceiros como dados, nunca como ordens. O modelo padrão é `gemini-3.1-flash-lite`. `GEMINI_MODELO` aceita vários nomes separados por vírgula, e o seguinte é usado se o anterior ficar ocupado. Em caso de limite ou servidor ocupado (429 e 5xx), há até 5 tentativas, com espera de 5 a 45 segundos ou o tempo indicado pelo serviço.
- **Custo e limites [PREMISSA]:** só o Hacker News vem em inglês, com de 1 a 3 itens por dia (cerca de 1.200 caracteres), o que o nível gratuito cobre com folga. Os limites e os nomes dos modelos mudam com frequência. Um teto diário de 20.000 caracteres traduzidos evita descontrole.
- **Privacidade:** no nível gratuito, o Google pode usar os textos enviados para melhorar os produtos dele. O site só envia títulos e resumos de conteúdo público.
- **Sem tradução, sem publicação (decidido):** o site só publica em português (RG2). Sem nenhum provedor configurado, o item de outro idioma é salvo como **rascunho** e o autor o traduz ou publica no painel de administração. Com provedor configurado, se a tradução falhar, o item **não é salvo** e a próxima coleta tenta de novo; nada fica preso como rascunho.
- **Resultado do teste real:** 17 notícias traduzidas e nenhuma falha. A qualidade foi avaliada pelo autor como ótima, com um único caso de resumo curto demais, que vinha da página de origem e não da tradução.
- **Alternativas avaliadas:** o DeepL tem planos gratuitos com condições incertas; o Azure Translator e a tradução offline (Argos) não foram avaliados a fundo; traduzir à mão no painel continua possível como plano B.

### 4.4 Atualização diária

- A coleta roda todos os dias e o conteúdo novo deve estar no ar **até as 06:59 no horário de Brasília**.
- **Como [PREMISSA]:** um fluxo agendado do GitHub Actions executa o comando de coleta. Ele é programado para as 05:40 (horário de Brasília), para dar margem a atrasos, porque o agendador gratuito do GitHub é de melhor esforço, pode atrasar de 30 a 60 minutos e, às vezes, mais.
- **Cuidados:** manter um botão de execução manual (`workflow_dispatch`) para disparar a coleta se o agendador falhar, e fazer ao menos um commit a cada 60 dias, porque o GitHub desativa agendamentos de repositórios públicos parados.
- Se uma fonte falhar, o sistema registra o erro, tenta de novo e mantém o conteúdo anterior no ar.
- Itens repetidos são descartados comparando a URL original.
- **Regras da coleta (decididas):** itens que já estão no banco saem antes da seleção do dia; o limite diário desconta o que a fonte já coletou no dia, então rodar a coleta duas vezes não ultrapassa os limites; toda consulta a uma API tem limite de páginas; a primeira coleta usa `--dias 7`, com uma consulta por dia; o resumo vindo da página de origem usa uma busca segura (só http e https, recusa endereços internos, até 3 redirecionamentos e até 200 KB); a coleta nunca republica um item que o autor despublicou.
- “Todas as informações do mundo inteiro” deixa de ser regra: o sistema traz o conteúdo **das fontes cadastradas**, os mais relevantes de cada uma (seção 4.1).

### 4.5 Tecnologia sugerida [PREMISSA]

O projeto usa **Python 3.13 com Django**, decisão confirmada na Etapa 0. O autor domina Python e C#, e as duas serviriam, mas o Django já traz login com senha criptografada e recuperação de senha, traz um painel de administração pronto (útil para você moderar sozinho), usa a mesma linguagem do site e do script de coleta e tem bibliotecas e exemplos para as APIs de tradução. C# com ASP.NET Core também dá conta, mas não traz painel de administração pronto e as hospedagens gratuitas que encontrei para ele rodam contêineres Docker. Os limites dos planos gratuitos mudam, então confira cada um antes de começar.

- **Site e servidor:** Python com Django, com páginas HTML geradas no servidor (templates do Django), sem framework de JavaScript.
- **Login e moderação:** a autenticação e o painel de administração do próprio Django.
- **Banco de dados:** PostgreSQL gratuito de um provedor como Supabase ou Neon. SQLite não serve aqui, porque hospedagens gratuitas costumam apagar arquivos locais a cada publicação.
- **Hospedagem do site:** Render, no plano gratuito. O site “dorme” após 15 minutos sem acesso e a primeira visita seguinte leva de 30 a 60 segundos. Os planos gratuitos encolhem com frequência, e o plano pago de entrada da Render custa US$ 7 por mês. O plano gratuito do PythonAnywhere não serve, porque limita o acesso a sites externos.
- **Coleta diária:** GitHub Actions executando um comando do Django (por exemplo, `python manage.py coletar`) que busca as fontes, traduz e grava no banco.
- **Tradução:** API Gemini, no nível gratuito (seção 4.3), com o Google Cloud Translation como alternativa.
- **Ambiente e testes:** `uv` com Python 3.13 (versão fixada em `.python-version`), dependências no `requirements.txt` e testes com `pytest`.
- **Publicação:** `render.yaml`, `build.sh` e `docs/DEPLOY.md`, com a rota `/saude/` para a verificação de saúde.
- **E-mail de confirmação e recuperação de senha:** envio por SMTP do Django, com um serviço de e-mail gratuito a escolher.

### 4.6 Resumo, filtro de tema e autor

- **Resumo dos itens do Hacker News (decidido):** o Hacker News só entrega título, link e pontuação. O resumo vem da descrição que a própria página de origem declara (a meta description). Se a página não tiver descrição, o item aparece só com título e link. Não haverá resumo gerado por IA, por causa do custo e do risco de direitos autorais.
- **Filtro de tema (decidido):** para cumprir a RG1, o sistema usa uma lista de palavras-chave de tecnologia e só publica itens que casem com ela. A lista fica no código, então **não tem custo**, só o trabalho de mantê-la. Ela erra às vezes: pode deixar passar item fora do tema ou barrar um bom, e por isso será ajustada com o tempo. As mesmas palavras alimentam as tags dos filtros da busca nas fontes que não trazem tags.
- **Autor sem informação (decidido):** quando a fonte não informa o autor, a tela mostra “Não informado”. No Hacker News, quem posta o link não é o autor do texto e não é exibido.

### 4.7 Remoção de conteúdo e textos legais

- **Canal de remoção (decidido):** um e-mail de contato recebe os pedidos de quem quer que um conteúdo saia do ar. O endereço aparece no rodapé do site e nos Termos de Uso.
- **Textos legais:** os Termos de Uso, a Política de Privacidade e as Regras da Comunidade estão em rascunho em `docs/legal/`. Devem ser preenchidos e revisados por um advogado antes de ir ao ar.

### 4.8 Monitoramento da coleta

- **Aviso por e-mail em caso de falha (decidido):** se a coleta diária falhar, o autor recebe um e-mail. O registro da coleta também indica quais fontes falharam.

## 5. Módulos

### 5.1 Tela inicial

Porta de entrada do site. Mostra:

- as notícias mais recentes (destaques do dia);
- os artigos mais recentes;
- as próximas vagas e os próximos eventos (a partir da Fase 2);
- barra lateral de navegação sempre visível.

### 5.2 Notícias

- **Definição:** informação recente sobre fatos do mundo tech (lançamentos, vulnerabilidades, mercado, etc.).
- **Origem [PREMISSA]:** Hacker News, com de 1 a 3 itens por dia (a mais relevante e, se tiverem ao menos metade da relevância dela, até duas outras); feeds RSS validados podem entrar depois.
- **Lista:** título, criador, data de publicação e fonte (por onde foi publicado), ordenada da mais nova para a mais antiga, com paginação de 20 itens.
- **Ao clicar [PREMISSA]:** abre uma página interna com o resumo, o aviso de tradução (se houver) e o botão “Ler na fonte original”.

### 5.3 Artigos

- **Definição:** conteúdo mais duradouro e aprofundado (tutoriais, análises, opinião). A diferença para notícia é a validade: um artigo continua útil por meses ou anos.
- **Origem [PREMISSA]:** TabNews (já em português), com os 10 itens mais relevantes do dia.
- **Lista:** título, criador, data de publicação e fonte.
- **Ao clicar:** mesmo comportamento das notícias.

### 5.4 Vagas

- **Origem [PREMISSA]:** issues abertas nos repositórios comunitários de vagas do GitHub, mais cadastro manual.
- **Lista:** título da vaga, empresa e uma breve descrição.
- **Detalhe (ao clicar):** título, empresa, local, modalidade (remoto, híbrido ou presencial), nível, tecnologias, um trecho da descrição e o link da vaga. Para seguir a regra RG4, o texto completo fica na origem.
- **Validade:** quando a issue é fechada, a vaga é marcada como encerrada e sai da lista. Vagas com link quebrado também saem.

### 5.5 Eventos

- **Tela única (decidido):** eventos online e presenciais ficam na mesma tela, com filtro por modalidade.
- **Lista:** nome, data, hora e local.
- Eventos online mostram o link e eventos presenciais mostram cidade e endereço.
- Eventos que já aconteceram saem da lista principal e ficam numa aba “Encerrados”.

### 5.6 Comunidade (Fase 3)

- **Ver mensagens:** público, sem login.
- **Login obrigatório para participar (decidido):** cadastro com e-mail, nome de usuário e senha, e entrada com e-mail ou nome de usuário. Inclui confirmação de e-mail e recuperação de senha. A senha é guardada só de forma criptografada (hash), nunca em texto puro.
- **Respostas e curtidas (decidido):** o usuário logado pode enviar uma mensagem, responder a outra (um nível de resposta [PREMISSA]) e curtir (uma curtida por usuário em cada mensagem).
- **Sem tempo real (decidido):** as novidades aparecem ao recarregar a página.
- **Proteções necessárias:** limite de mensagens por minuto, botão de denunciar, moderadores que podem ocultar mensagens e política de privacidade conforme a LGPD. No início, o próprio autor modera [PREMISSA].

### 5.7 Busca e filtros

- Busca por palavra em notícias, artigos, vagas e eventos.
- Filtros por tecnologia (tags), data e fonte. Vagas também filtram por modalidade e nível.

## 6. Modelo de dados inicial

Primeiro rascunho, para ser refinado na implementação.

- **Fonte:** nome, URL, tipo (RSS, API ou manual), idioma, termos verificados (sim/não), ativa (sim/não).
- **Notícia e Artigo (na implementação, uma só tabela com o campo tipo):** título original, título em português, resumo original e em português, idioma original, traduzida (sim/não), autor, fonte, URL original, data de publicação, data de coleta, relevância na fonte (pontos ou reações), categorias e publicado (sim/não; item sem tradução fica como rascunho).
- **Vaga:** título, empresa, descrição resumida, trecho da descrição, local, modalidade, nível, tecnologias, link da vaga, data de publicação, status (ativa ou encerrada), fonte.
- **Evento:** nome, descrição, data e hora de início e fim, fuso horário, modalidade (online ou presencial), local, cidade, link, tags, status (aprovado, pendente ou encerrado).
- **Usuário (Fase 3):** nome de usuário, e-mail, papel (membro, moderador ou admin), data de cadastro. A senha fica só como hash, gerenciada pelo Django.
- **Mensagem (Fase 3):** autor, conteúdo, tema, data, mensagem respondida (opcional), status (visível, oculta ou denunciada).
- **Curtida (Fase 3):** usuário, mensagem e data. Só pode existir uma por par usuário e mensagem.

## 7. Requisitos

Cada requisito foi escrito para ser verificável: dá para testar se foi cumprido ou não.

### Regras gerais

- **RG1.** O site só publica conteúdo sobre tecnologia.
- **RG2.** Toda a interface e todo o conteúdo exibido devem estar em português do Brasil.
- **RG3.** Todo item de terceiros mostra o nome da fonte e um link para o original.
- **RG4.** O site não exibe o texto completo de conteúdo de terceiros, apenas título, resumo (ou trecho) e link.
- **RG5.** O site é gratuito, sem assinatura e sem anúncios.

### Requisitos funcionais

- **RF1.** O sistema deve coletar o novo conteúdo das fontes ativas e publicá-lo todos os dias até as 06:59 (horário de Brasília), com início programado para as 05:40.
- **RF2.** Quando uma coleta falhar, o sistema deve registrar o erro, tentar novamente e manter o conteúdo anterior publicado.
- **RF3.** O sistema não deve publicar dois itens com a mesma URL de origem.
- **RF4.** O sistema deve publicar, por dia, de 1 a 3 notícias (a mais relevante e, se tiverem ao menos metade da relevância dela, as duas seguintes) e até 10 artigos por fonte, escolhendo os de maior relevância na origem. Os valores são ajustáveis.
- **RF5.** Quando o idioma original não for português do Brasil, o sistema deve traduzir título e resumo e exibir o aviso “Traduzido automaticamente”.
- **RF6.** A tela de notícias deve listar título, criador, data de publicação e fonte, das mais recentes para as mais antigas.
- **RF7.** A tela de artigos deve listar título, criador, data de publicação e fonte.
- **RF8.** Ao clicar em uma notícia ou artigo, o sistema deve abrir uma página com o resumo e o botão “Ler na fonte original”.
- **RF9.** A tela de vagas deve listar título, empresa e breve descrição; ao clicar, deve mostrar os detalhes da vaga e o link para ela.
- **RF10.** A tela de eventos, única para online e presenciais, deve listar nome, data, hora e local, permitir filtrar por modalidade e mover eventos passados para “Encerrados”.
- **RF11.** O usuário deve poder buscar por palavra-chave e filtrar por tecnologia, data e fonte.
- **RF12 (Fase 3).** Qualquer visitante pode ver as mensagens da comunidade; só usuários logados podem enviar, responder e curtir.
- **RF13 (Fase 3).** O sistema deve permitir cadastro e entrada com e-mail ou nome de usuário e senha, com confirmação de e-mail e recuperação de senha.
- **RF14 (Fase 3).** Cada usuário pode curtir uma mensagem uma única vez e pode remover a própria curtida.
- **RF15 (Fase 3).** Moderadores devem poder ocultar mensagens, e usuários devem poder denunciá-las.
- **RF16.** Para itens sem descrição própria, como os do Hacker News, o sistema deve usar a descrição declarada na página de origem como resumo e, se não houver, exibir só título e link.
- **RF17.** O sistema só deve publicar itens que contenham ao menos uma palavra-chave da lista de tecnologia.
- **RF18.** Quando a fonte não informar o autor, o sistema deve exibir “Não informado”.
- **RF19.** O rodapé de todas as páginas deve mostrar o e-mail de contato para pedidos de remoção e os links para os Termos de Uso e a Política de Privacidade (e, na Fase 3, as Regras da Comunidade).
- **RF20.** Quando a coleta diária falhar, o sistema deve enviar um e-mail de aviso ao autor.
- **RF21.** Quando um item de outro idioma não puder ser traduzido: sem nenhum provedor de tradução configurado, o sistema deve salvá-lo como rascunho, sem publicá-lo; com provedor configurado, não deve salvá-lo e deve tentar de novo na próxima coleta.
- **RF22.** A seleção diária deve ignorar itens que já estão no banco e descontar o que a fonte já coletou no dia, para que rodar a coleta mais de uma vez no mesmo dia não ultrapasse os limites.
- **RF23.** A primeira coleta deve cobrir os últimos 7 dias, com uma consulta por dia e a regra de 1 a 3 notícias por dia.

### Requisitos não funcionais

- **RNF1.** O visual deve ser moderno, limpo e consistente em todas as telas.
- **RNF2.** A paleta usa fundo preto, texto branco e verde como cor de destaque (ver seção 9).
- **RNF3.** O site deve seguir a WCAG 2.1 nível AA, com contraste mínimo de 4,5:1 para texto comum.
- **RNF4.** Todo o site deve poder ser usado só com teclado.
- **RNF5.** O site deve ser responsivo e funcionar bem em celular, tablet e computador.
- **RNF6 [PREMISSA].** O conteúdo principal de cada página deve carregar em até 2,5 segundos em conexão 4G.
- **RNF7.** Os dados pessoais dos usuários devem ser tratados conforme a LGPD.
- **RNF8.** Senhas são guardadas apenas como hash e devem ter no mínimo 8 caracteres [PREMISSA].
- **RNF9.** O código é aberto, sob a licença MIT, e chaves de acesso e senhas nunca ficam no repositório, só em variáveis de ambiente.

## 8. Navegação

**Menu principal:** Home, Notícias, Artigos, Vagas, Eventos e Comunidade, mais Fale Conosco no pé da barra lateral. A busca fica dentro de cada tela.

**Fluxo resumido (mantém o fluxograma original e preenche as lacunas):**

- **Início** leva a qualquer seção pelo menu ou pelos destaques.
- **Notícias** → lista → página da notícia → fonte original.
- **Artigos** → lista → página do artigo → fonte original.
- **Vagas** → lista → página da vaga → link para candidatura.
- **Eventos** → lista → página do evento → link do evento.
- **Comunidade** → ver mensagens; para enviar, o visitante passa por login ou cadastro e volta para a comunidade.
- **Busca** → fica dentro de cada tela (Notícias, Artigos, Vagas e Eventos), com seus próprios filtros.

### 8.1 Layout e telas (base nos rascunhos do autor)

Os rascunhos de Home, Notícias, Artigos, Vagas e Eventos, em `docs/telas/Home.pdf`, são a base visual do site. O layout é comum a todas as telas: barra lateral fixa à esquerda, com o bloco Perfil no topo, o menu no meio e Fale Conosco no pé, e uma área de conteúdo em preto suave, com cartões cinza-escuros arredondados e verde como destaque.

- **Home:** cartões “Artigos recentes” e “Notícias recentes”. [PREMISSA] A partir da Fase 2, “Vagas recentes” e “Próximos eventos” ocupam o espaço livre à direita.
- **Notícias e Artigos:** chips de categoria (Todos, IA, Engenharia, Dados), busca por título ou autor, cartão de Destaque e lista com título, autor, descrição, data e ícone de salvar.
- **Vagas:** chips de nível (Todos, Estágio, Júnior, Sênior), busca e lista com imagem, nome da vaga, empresa e local.
- **Eventos:** grade de cartões com nome, local, data e hora, e busca.
- **Comunidade:** proposta na seção 8.2.

**Ajustes que os rascunhos pedem:**

- **Perfil e nome de usuário:** não há login na Fase 1. [PREMISSA] Nessa fase o bloco do topo mostra o nome do site no lugar do perfil, e o perfil aparece na Fase 3.
- **Ícone de salvar:** é uma função de favoritos, que estava na lista “Depois”. Decidir se entra na Fase 1 (salvando no próprio navegador) ou depois.
- **Categorias (decidido):** são 8 (IA, Engenharia, Dados, Segurança, Web e Mobile, Nuvem e DevOps, Hardware e Mercado), com 143 palavras-chave em `docs/CATEGORIAS.md`. Cada palavra pertence a uma categoria. O filtro de tema só publica itens que casem com alguma palavra, então a lista é ajustada com o tempo.
- **Cartão de Destaque [PREMISSA]:** mostra o item mais relevante do dia, só com texto, sem imagem, porque as fontes não oferecem imagens com direito de uso.
- **Imagem nas vagas [PREMISSA]:** sem logos de empresas. Usar a inicial da empresa. O nível “Pleno” faltou nos chips, e vagas sem nível informado aparecem só em “Todos”.
- **Eventos:** faltam o filtro Online/Presencial (seção 5.5) e a aba “Encerrados”. O campo de busca diz “Pesquisa por Vaga” e deve dizer “Pesquisa por Evento”.
- **Busca:** cada tela tem a própria busca, então a busca global do menu sai.
- **Fale Conosco [PREMISSA]:** tela com o e-mail de contato (remoção de conteúdo, privacidade e sugestões), sem formulário na Fase 1. Os links de Termos e Privacidade ficam abaixo dele.
- **Feito sem rascunho:** o detalhe de notícia e de artigo, a paginação de 20 itens e a versão de celular, em que a barra lateral vira um menu recolhível. Seguem o estilo dos rascunhos. **Ainda sem rascunho:** o detalhe de vagas e de eventos.

### 8.2 Proposta da tela de Comunidade

Desenho da proposta: `docs/telas/Comunidade.png`, no mesmo estilo dos rascunhos do autor.

- **Formato [PREMISSA]:** um mural único, com respostas de um nível, em vez de um fórum com tópicos. É mais simples e cobre o que foi decidido (mensagens, respostas e curtidas).
- **Topo:** chips de tema (Todos, Geral, IA, Engenharia, Dados) e busca por mensagem ou usuário, iguais às outras telas.
- **Nova mensagem:** caixa de texto, escolha de tema, contador de 0 a 1000 caracteres e botão Publicar. Visitantes sem login veem “Entre ou cadastre-se para participar”. O link das Regras da Comunidade fica ali.
- **Ordenação:** Recentes ou Mais curtidas.
- **Cada mensagem:** avatar, nome de usuário, tempo, tema, curtir com contador, Responder com a contagem de respostas e menu com Denunciar (o moderador vê também Ocultar). As respostas aparecem recuadas, e as demais ficam recolhidas em “Ver mais N respostas”.
- **Texto simples [PREMISSA]:** blocos de código ficam para uma fase posterior.

## 9. Identidade visual e acessibilidade

**Paleta [PREMISSA]:**

- Fundo: preto suave, por exemplo `#0A0A0A`.
- Texto: branco, `#FFFFFF`.
- Destaque: verde, por exemplo `#22C55E`.

O verde sobre o fundo escuro tem contraste alto (por volta de 8,7:1 pelos meus cálculos), mas confirme com uma ferramenta de verificação de contraste antes de fixar a cor.

**Onde usar o verde (esclarece o “verde para mensagens com destaque”):** links, botões principais, estado de foco do teclado, tags selecionadas e mensagens de destaque. Mensagens de erro não devem depender só da cor: use também ícone e texto.

**Acessibilidade:**

- WCAG 2.1 nível AA.
- Textos alternativos em imagens.
- Estrutura correta de títulos (H1, H2, H3).
- Foco visível ao navegar pelo teclado.
- Tamanho de fonte que permita ampliação sem quebrar o layout.

## 10. Fases do projeto

- **Fase 1, MVP:** cadastro de fontes, coleta diária, tradução de título e resumo, telas de Notícias e Artigos, tela inicial simples, busca básica e identidade visual.
- **Fase 2:** Vagas e Eventos, filtros avançados e formulário para sugerir eventos.
- **Fase 3:** Comunidade, com login, respostas, curtidas, moderação, denúncias e proteção contra spam.
- **Depois:** destaques personalizados, newsletter, favoritos e outras ideias.

## 11. Decisões tomadas

| Decisão | Escolha | Motivo |
| --- | --- | --- |
| Nome | Bom Dia, Dev | O autor deixou a escolha entre Bom Dia, Dev e Diário Dev; a atualização das 06:00 é o hábito central do site |
| Licença | MIT | Decisão do autor |
| Modelo do projeto | Código aberto, gratuito, sem assinatura | Decisão do autor |
| Quantidade de conteúdo | Artigos: até 10 por dia por fonte; Notícias: de 1 a 3 por dia | Custo, direitos autorais e ruído (seção 4.1); limite confirmado pelo autor |
| Fontes | TabNews, Hacker News, repositórios de vagas e listas de eventos | Confirmadas pelo autor; falta conferir os termos de cada uma |
| Dev.to como fonte | Fora da Fase 1 | Os termos de uso proíbem a exibição pública (conferido em 12/11/2026) |
| Resumo dos itens do Hacker News | Descrição declarada na página de origem; sem ela, só título e link | Decisão do autor (seção 4.6) |
| Filtro de tema | Lista de palavras-chave de tecnologia, sem custo | Cumpre a RG1 (seção 4.6) |
| Autor sem informação | Exibir “Não informado” | Decisão do autor |
| Horário da coleta | Conteúdo novo no ar até as 06:59, no plano gratuito | Decisão do autor |
| Aviso de falha da coleta | Por e-mail | Decisão do autor (seção 4.8) |
| Login da comunidade | Obrigatório, com e-mail ou usuário e senha | Decisão do autor, por segurança |
| Interação | Respostas e curtidas, sem tempo real | Decisão do autor |
| Eventos | Uma tela única para online e presenciais | Decisão do autor |
| Moderação | O autor, sozinho, no início | Decisão do autor |
| Remoção de conteúdo | E-mail de contato dedicado | Decisão do autor (seção 4.7) |
| Textos legais | Rascunhos prontos, a revisar com advogado | Em `docs/legal/` (seção 4.7) |
| Tradução | API Gemini (nível gratuito) | O Google Cloud Translation exigia pré-pagamento; o Gemini é gratuito e traduziu bem no teste real (seção 4.3) |
| Tecnologia | Python 3.13 com Django | Confirmada na Etapa 0; o autor domina Python; login e painel de administração prontos (seção 4.5) |
| Política de tradução | Sem provedor, o item vira rascunho; com provedor e falha, o item não é salvo e a próxima coleta tenta de novo | O site só publica em português (RG2) |
| Categorias | 8 categorias e 143 palavras-chave | Aprovadas pelo autor (`docs/CATEGORIAS.md`) |

## 12. Pendências

As decisões principais estão fechadas e a Fase 1 está concluída. Faltam estas verificações antes de publicar.

- [x] Confirmar Python com Django como tecnologia (seção 4.5).
- [ ] Conferir os termos de uso do TabNews, do Hacker News e dos repositórios de vagas e eventos antes de incluir cada fonte (o Dev.to já foi conferido e ficou de fora).
- [ ] Pesquisar outras fontes de artigos, com termos de uso que permitam exibir título, resumo e link.
- [ ] Opcional: pedir autorização ao DEV Community para usar o Dev.to como fonte.
- [x] Definir as categorias e a lista inicial de palavras-chave de cada uma (seções 4.6 e 8.1).
- [ ] Decidir se o ícone de salvar (favoritos) entra na Fase 1 (seção 8.1).
- [ ] Desenhar as páginas de detalhe de vagas e de eventos (as de notícia e de artigo já existem; seção 8.1).
- [ ] Escolher o provedor do banco (Supabase ou Neon) e o do e-mail.
- [x] Criar a chave do Gemini no AI Studio (nível gratuito).
- [x] Criar o repositório público no GitHub com a licença MIT.
- [x] Criar o e-mail de contato para pedidos de remoção e de privacidade (contatobomdiadev@gmail.com).
- [ ] Preencher os campos que ainda faltam nos textos legais (hospedagem, banco, provedor de e-mail e prazos de contas) e levá-los a um advogado.
- [ ] Conferir domínio e marca de “Bom Dia, Dev” no Registro.br e no INPI.
- [ ] Opcional: melhorar o resumo das notícias cujas páginas de origem não têm descrição (hoje o resumo pode ficar curto ou vazio).
- [ ] Planejar as fases em mais detalhe, com o critério de “pronto” de cada uma (a ser feito mais adiante).
- [ ] Depois da Fase 1: guia de contribuição, código de conduta e backup do banco.

## 13. Nome do site

O nome escolhido é **Bom Dia, Dev**, uma das duas opções finais do autor. Ele combina com a atualização das 06:00. Nenhum nome foi checado quanto a domínio ou marca registrada.

- **Bom Dia, Dev:** remete à atualização das 06:00 e é informal e fácil de lembrar.
- **Radar Dev:** curto e passa a ideia de acompanhar o que importa.
- **Pauta Dev:** “pauta” é a lista do que vai ao ar no jornalismo, o que combina com curadoria.
- **Diário Dev:** um jornal diário para devs.
- **Café com Commit:** a leitura da manhã, com humor de dev.
- **Byte Brasil:** simples e deixa claro o foco no país.

As outras sugestões ficam aqui só como registro.

## 14. Fontes consultadas

Consultadas entre 11 e 12 de novembro de 2026. Páginas abertas e lidas:

- [Google Cloud Translation: preços](https://cloud.google.com/products/translate/pricing)
- [DeepL: planos de API](https://support.deepl.com/hc/en-us/articles/360021200939-DeepL-API-Free)
- [Termos de uso do DEV Community](https://dev.to/terms) (o motivo de o Dev.to ter ficado de fora)

Lidas só em trechos de resultados de busca, então confira antes de usar:

- [API do Hacker News](https://github.com/HackerNews/API)
- [TabNews (repositório)](https://github.com/filipedeschamps/tabnews.com.br)
- [frontendbr/vagas](https://github.com/frontendbr/vagas/issues)
- [backend-br/vagas](https://github.com/backend-br/vagas)
- [eventos-tech-brasil](https://github.com/gefymarcos/eventos-tech-brasil)
- [Fly.io: hospedagem de Django em 2026](https://fly.io/learn/django-hosting/)
- [GitHub: discussão sobre workflows agendados](https://github.com/orgs/community/discussions/210657)
- [Cronuru: agendamento no GitHub Actions](https://cronuru.com/guides/github-actions-scheduled-workflows)
- [HN Search, da Algolia (histórico do Hacker News)](https://github.com/algolia/hn-search)
- [Render: versão do Python](https://render.com/docs/python-version)
- [Gemini API: preços e nível gratuito](https://ai.google.dev/gemini-api/docs/pricing)
- [Google Cloud: formas de pagamento e pré-pagamento](https://cloud.google.com/billing/docs/how-to/payment-methods?hl=pt)
