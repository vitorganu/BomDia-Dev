# Publicar o Bom Dia, Dev (Neon, Render e GitHub Actions)

Guia da primeira publicação, do zero, sem custo. As telas dos serviços mudam com o tempo: se um nome de botão
for diferente, siga a documentação deles. Os passos estão em ordem; não pule.

## O que será usado

| Peça | Serviço | Plano | Limite que vale conhecer |
| --- | --- | --- | --- |
| Site | Render | gratuito | “dorme” após cerca de 15 minutos sem acesso; o primeiro acesso depois disso leva de 30 a 60 segundos |
| Banco de dados | Neon (PostgreSQL) | gratuito | o servidor dorme após 5 minutos parado; 100 horas de computação por mês; cerca de 1 GB de espaço |
| Coleta diária | GitHub Actions | gratuito (repositório público) | o GitHub desativa agendamentos de repositórios sem atividade por 60 dias |
| Tradução | API Gemini | nível gratuito | limites por minuto e por dia, que mudam com o tempo |

Por que o Neon e não o Supabase: o Supabase pausa projetos gratuitos sem atividade por 1 semana, e a conexão
direta dele só funciona por IPv6, que a Render e o GitHub Actions não usam.

## Antes de começar

- [ ] A Fase 1 está concluída (checklist fechado, tag `fase1` criada).
- [ ] Contas criadas no Neon, na Render e no GitHub.
- [ ] Você tem a chave do Gemini (aistudio.google.com).
- [ ] Você leu os termos de uso do TabNews e do Hacker News (a coleta só roda depois de você marcar isso).

## Passo 1: criar o banco no Neon

1. Crie a conta em `neon.com` (dá para entrar com o GitHub ou com o Google).
2. Crie um projeto chamado `bom-dia-dev`. Em **Region**, escolha **AWS US East (N. Virginia)**. A Render não tem
   região no Brasil, e o `render.yaml` usa a região **Virginia** da Render. Banco e site na mesma região respondem mais rápido.
3. No painel do projeto, clique em **Connect**. **Desligue a opção “Connection pooling”**: queremos a conexão direta.
   O endereço (`@ep-...`) **não** deve ter `-pooler`.
4. Copie a **string de conexão**. Ela começa com `postgresql://` e traz o usuário e a senha. **Trate-a como uma
   senha:** nunca a coloque no Git, em um chat ou no `.env` do dia a dia.

## Passo 2: preparar o banco pelo seu computador

Na pasta do projeto, com o ambiente `(BomDiaDev)` ativo. As variáveis valem só para essa janela do terminal e
**têm prioridade sobre o `.env`**.

```
$env:DATABASE_URL="postgresql://USUARIO:SENHA@ep-xxxx.us-east-1.aws.neon.tech/neondb?sslmode=require"
$env:DATABASE_SSL="true"
$env:DEBUG="true"
$env:SECRET_KEY="qualquer-valor-so-para-este-teste"
python manage.py migrate
python manage.py carregar_categorias
python manage.py createsuperuser
```

O `migrate` pode levar alguns segundos na primeira vez, porque o banco está acordando. O `createsuperuser` cria o seu
usuário do painel de administração **do site publicado**.

**Mantenha esta janela aberta para o Passo 4.** Quando terminar o Passo 4, limpe as variáveis para os seus testes
do dia a dia não tocarem o banco de produção:

```
Remove-Item Env:DATABASE_URL, Env:DATABASE_SSL, Env:DEBUG, Env:SECRET_KEY
```

## Passo 3: publicar na Render

1. Crie a conta na Render e conecte o seu GitHub.
2. Escolha **New** e depois **Blueprint**, e selecione o repositório `vitorganu/BomDia-Dev`. A Render lê o `render.yaml`
   (região Virginia, plano gratuito).
3. Ela pede duas variáveis: `DATABASE_URL` (a string do Passo 1) e `EMAIL_CONTATO` (`contatobomdiadev@gmail.com`).
   A `SECRET_KEY` é gerada pela própria Render, e `DEBUG=false` e `DATABASE_SSL=true` já vêm no arquivo.
4. Confirme. O primeiro deploy roda o `build.sh`: instala as dependências, junta os estáticos, cria as tabelas e
   carrega as categorias. A versão do Python (3.13) vem do arquivo `.python-version`.
5. Quando terminar, abra o endereço que a Render mostra (parecido com `https://bom-dia-dev.onrender.com`) e confira
   `/saude/` (deve aparecer `ok`), a Home, `/termos/` e `/admin/` (entre com o usuário do Passo 2).

**Se o deploy falhar,** abra o log do deploy. As causas mais comuns: `DATABASE_URL` copiada com erro, endereço com
`-pooler`, ou senha cortada na colagem.

## Passo 4: criar e liberar as fontes no banco de produção

No banco novo ainda não existem as fontes. A primeira tentativa de coleta as cria **desativadas** e falha de
propósito. Na janela do Passo 2 (as variáveis ainda ativas):

```
python manage.py coletar --fonte todas
```

Esperado: duas mensagens de “inativa ou termos não verificados”. Em seguida, no `/admin/` **do site publicado**,
abra **Fontes** e, em **TabNews** e **Hacker News**, marque “Termos verificados” e “Ativa”. Só faça isso depois de
ler os termos de uso dos dois sites.

Alternativa: criar as duas fontes à mão no `/admin/`, com os nomes exatos **TabNews** (tipo API, idioma `pt-BR`,
URL `https://www.tabnews.com.br`) e **Hacker News** (tipo API, idioma `en`, URL `https://news.ycombinator.com`).

Depois, limpe as variáveis (comando do Passo 2).

## Passo 5: cadastrar os secrets no GitHub

No repositório: **Settings**, **Secrets and variables**, **Actions**, **New repository secret**. O repositório é
público, mas os secrets não aparecem para ninguém.

| Secret | Valor |
| --- | --- |
| `SECRET_KEY` | gere com `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DATABASE_URL` | a mesma string do Neon |
| `GEMINI_API_KEY` | a chave do Gemini |
| `EMAIL_CONTATO` | `contatobomdiadev@gmail.com` |
| `ALERTA_EMAIL` | o seu e-mail pessoal (só vale se o SMTP abaixo estiver configurado) |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL` | **opcionais**: só se quiser o aviso de falha por e-mail (sem eles, o GitHub ainda avisa quando o workflow falha) |
| `GEMINI_MODELO` | opcional: um ou mais nomes de modelo, separados por vírgula |

**Ao colar a `DATABASE_URL` (na Render e no GitHub):** cole **só o endereço**, que começa com `postgresql://`. Sem
aspas, sem espaços antes ou depois, sem o comando `psql`. Use a mesma string nos dois lugares. A variável
`DATABASE_URL_POOLED` não é usada pelo projeto: não precisa criá-la.

Se você vinha recebendo e-mails de falha do GitHub nas últimas manhãs, é porque o agendamento já está ativo e ainda
faltavam os secrets. Isso para depois deste passo.

## Passo 6: testar o workflow, nesta ordem

Na aba **Actions** do repositório, abra a coleta diária e escolha **Run workflow**.

1. **Teste sem gravar:** marque `dry_run`, deixe `dias` em 1. O log deve terminar com “Dry-run concluído” e sem erro.
2. **Primeira coleta de verdade:** desmarque `dry_run` e ponha `dias` igual a 7. Abra o site publicado e confira
   `/noticias/` e `/artigos/`: itens reais, em português, com resumo. O primeiro acesso demora, porque a Render e o
   Neon estão acordando.
3. **Repetir não duplica:** rode de novo com `dias` igual a 1. O TabNews deve mostrar `salvos=0`.
4. **O aviso de falha:** no `/admin/` do site, desative o TabNews, rode o workflow e confira que ele falha (fica
   vermelho) e que o GitHub te avisa. Se o SMTP estiver configurado, chega também o e-mail “Falha na coleta diária”.
   Depois, reative a fonte.

## Passo 7: textos legais

Os campos de hospedagem e banco nos Termos e na Privacidade já dizem Render e Neon. Antes de divulgar o site, leve
os textos (`docs/legal/` e as páginas `/termos/` e `/privacidade/`) a um advogado, e atualize o PDF se houver mudanças.

## Passo 8: a coleta agendada

O horário das 05:40 (Brasília) já vale desde que o código está na `main`. Na manhã seguinte ao teste, confira, até
as 06:59, se há conteúdo novo e se a execução na aba Actions ficou verde. O agendador gratuito do GitHub pode
atrasar de 30 a 60 minutos.

## Passo 9: depois da primeira semana

- **HSTS:** na Render, em **Environment**, acrescente `SECURE_HSTS_SECONDS=31536000` (hoje é 1 hora).
- **Atividade no repositório:** faça ao menos um commit a cada 60 dias, para o GitHub não desativar o agendamento.
- **Notificações:** mantenha ligadas as notificações de falha do GitHub Actions.
- **Limites:** de vez em quando, olhe o consumo no painel do Neon (horas de computação) e a cota do Gemini.
- **Domínio próprio (opcional):** acrescente-o em `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` na Render.

## Problemas comuns

- **O site abre vazio, o `/admin/` não aceita a sua senha e o workflow diz `no such table: conteudo_fonte`:** a
  `DATABASE_URL` da Render ou do GitHub está colada errada (com aspas, com espaço ou com o comando `psql`). O projeto
  usava um SQLite vazio no lugar do Neon, e o texto “no such table” é justamente o do SQLite. Cole de novo só o endereço
  `postgresql://...`. Desta versão em diante, o projeto se recusa a iniciar em produção com uma `DATABASE_URL`
  inválida, e mostra uma mensagem clara em vez de cair em silêncio para o SQLite.
- **`password authentication failed` ou erro de SSL ao conectar no Neon:** copie a string de novo, confira que não
  tem `-pooler` e que `DATABASE_SSL` é `true`.
- **O site demora muito na primeira visita:** é a Render e o Neon acordando. É esperado no plano gratuito.
- **`DisallowedHost` no site:** a Render já informa o endereço dela sozinha. Se usar domínio próprio, acrescente-o em `ALLOWED_HOSTS`.
- **Páginas sem estilo (CSS):** olhe o log do build e confira se o `collectstatic` rodou sem erro.
- **O workflow falha logo no início com `SECRET_KEY não definida`:** falta cadastrar o secret.
- **A coleta diz “inativa ou termos não verificados”:** marque as duas caixas da fonte no `/admin/` do site publicado.

## A publicação está concluída quando

- [ ] `/saude/`, a Home, as listas, o detalhe, `/termos/` e `/admin/` abrem no endereço da Render.
- [ ] A coleta manual de 7 dias trouxe notícias traduzidas e artigos com resumo.
- [ ] O workflow roda sozinho e o conteúdo novo aparece até as 06:59.
- [ ] O aviso de falha foi testado.
- [ ] Os textos legais foram revisados e o README e o `docs/PROJETO.md` dizem “no ar”.
