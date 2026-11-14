# Publicar o Bom Dia, Dev na Render

Guia para a primeira publicação gratuita, do zero. As telas da Render e do provedor de banco
mudam com o tempo: se um nome de botão for diferente, siga a documentação deles.

## O que será usado

- **GitHub:** o repositório público do projeto.
- **Render:** hospeda o site, no plano gratuito.
- **Neon ou Supabase:** PostgreSQL gratuito. Usamos um banco externo porque o banco gratuito da
  própria Render expira depois de um período (conforme comparativos que consultei; confira).

**Limites do plano gratuito da Render (confira antes de depender dele):** o site “dorme” depois
de cerca de 15 minutos sem acesso, e o primeiro acesso depois disso leva de 30 a 60 segundos.
Os planos gratuitos mudam com frequência.

## Passo 1: criar o banco

1. Crie uma conta no Neon ou no Supabase e um projeto PostgreSQL.
2. Copie a **string de conexão** (começa com `postgresql://`). Ela contém usuário e senha, então
   trate-a como uma senha: nunca a coloque no Git.
3. Guarde-a para os passos seguintes. Se a conexão falhar depois, tente a outra string que o
   provedor oferece (conexão direta ou pooler).

## Passo 2: preparar o banco pelo seu computador

Na pasta do projeto, no PowerShell. As variáveis valem só para essa janela do terminal.

```
$env:DATABASE_URL="postgresql://USUARIO:SENHA@HOST/BANCO"
$env:DATABASE_SSL="true"
$env:DEBUG="true"
$env:SECRET_KEY="qualquer-valor-so-para-este-teste"
uv run --python 3.13 --with-requirements requirements.txt python manage.py migrate
uv run --python 3.13 --with-requirements requirements.txt python manage.py carregar_categorias
uv run --python 3.13 --with-requirements requirements.txt python manage.py createsuperuser
```

O último comando cria o seu usuário do painel de administração. Fazemos isso daqui porque, até
onde conferi, o terminal da Render não costuma estar disponível no plano gratuito.

## Passo 3: publicar na Render

1. Crie uma conta na Render e conecte o seu GitHub.
2. Escolha **New** e depois **Blueprint**, e selecione o repositório `vitorganu/BomDia-Dev`. A
   Render lê o arquivo `render.yaml`.
3. Preencha as duas variáveis que ela pedir: `DATABASE_URL` (a string do Passo 1) e
   `EMAIL_CONTATO` (o e-mail de contato do site). A `SECRET_KEY` é gerada pela própria Render, e
   `DEBUG=false` e `DATABASE_SSL=true` já vêm no arquivo.
4. Confirme. O primeiro deploy roda o `build.sh`: instala as dependências, junta os arquivos
   estáticos, cria as tabelas e carrega as categorias. A versão do Python (3.13) vem do arquivo
   `.python-version`, que a Render lê.
5. Quando terminar, abra o endereço que a Render mostra (`https://....onrender.com`) e teste
   `/saude/` (deve aparecer `ok`), a Home, `/termos/` e `/admin/`.

**Se o deploy falhar:** abra o log do deploy. As causas mais comuns são `DATABASE_URL` com erro
de digitação, a senha do banco com caractere especial mal copiado e a versão do Python.

## Passo 4: liberar as fontes

Entre em `/admin/` com o usuário do Passo 2. Em **Fontes**, para cada uma (TabNews, Hacker News e
Dev.to), **depois de ler os termos de uso do site**, marque “Termos verificados” e “Ativa”. A coleta
ignora fontes sem essas duas marcações.

## Passo 5: primeira coleta

A coleta diária automática chega na Etapa 3. Até lá, rode a coleta pelo seu computador, com as
variáveis do Passo 2 ainda ativas na janela do terminal:

```
uv run --python 3.13 --with-requirements requirements.txt python manage.py coletar --fonte todas --dias 7
```

O `--dias 7` busca a última semana, para o site não nascer vazio.

## Passo 6: conferir a segurança

```
$env:DEBUG="false"
$env:SECRET_KEY="uma-chave-longa-so-para-esta-checagem"
uv run --python 3.13 --with-requirements requirements.txt python manage.py check --deploy
```

Não deve haver avisos graves. Podem sobrar avisos sobre HSTS (subdomínios e preload), que são
esperados nesta fase.

## Depois da primeira publicação

- **HSTS:** o projeto começa com 1 hora (`SECURE_HSTS_SECONDS=3600`). Depois de uma semana tudo
  funcionando em HTTPS, aumente para `31536000` nas variáveis de ambiente da Render.
- **Domínio próprio:** acrescente o domínio em `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS`.
- **Atualizações:** a Render costuma publicar sozinha a cada envio para a branch configurada.
  Confira essa opção nas configurações do serviço.
- **Segredos:** senhas, chaves e a string do banco ficam só nas variáveis de ambiente, nunca no Git.
