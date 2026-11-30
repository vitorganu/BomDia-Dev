# Coleta automática

Este guia configura a coleta diária pelo GitHub Actions e explica como iniciar a
primeira execução. O fluxo executa `python manage.py coletar`; não roda migrações,
pois elas são aplicadas durante a publicação na Render.

## Horário e agendamento

A coleta diária está marcada para 05:40 em `America/Sao_Paulo`. A documentação
atual do GitHub Actions aceita o campo `timezone` junto de `cron`; por isso o
workflow usa `timezone: America/Sao_Paulo` e não precisa converter para 08:40 UTC.
O agendador é de melhor esforço e pode iniciar com atraso. Agendamentos executam
na branch padrão.

## Cadastrar os secrets

No repositório do GitHub, abra **Settings → Secrets and variables → Actions** e
use **New repository secret** para cadastrar cada valor abaixo. São secrets do
repositório, nunca variáveis públicas. Os valores são exemplos fictícios para
mostrar o formato; substitua pelos dados da sua conta.

| Nome | Exemplo de formato |
| --- | --- |
| `SECRET_KEY` | `django-chave-longa-gerada-localmente` |
| `DATABASE_URL` | `postgresql://usuario:senha@host:5432/banco` |
| `EMAIL_HOST` | `smtp.gmail.com` |
| `EMAIL_PORT` | `587` |
| `EMAIL_HOST_USER` | `seu-usuario@gmail.com` |
| `EMAIL_HOST_PASSWORD` | `senha-de-app-do-gmail` |
| `EMAIL_USE_TLS` | `true` |
| `DEFAULT_FROM_EMAIL` | `Bom Dia, Dev <seu-usuario@gmail.com>` |
| `EMAIL_CONTATO` | `contato@example.com` |
| `ALERTA_EMAIL` | `destinatario@example.com` |
| `GEMINI_API_KEY` | chave da API do Gemini, criada em aistudio.google.com (nível gratuito) |
| `GEMINI_MODELO` | opcional: nome do modelo; deixe em branco para usar o padrão |
| `GOOGLE_CREDENTIALS_JSON` | opcional: conteúdo integral do JSON da conta de serviço (só se usar o Google Cloud Translation) |

`SECRET_KEY` deve ser uma chave forte e exclusiva para produção. `DATABASE_URL`
deve apontar para o mesmo banco de produção usado pelo site. O job precisa dos
dois porque o projeto considera qualquer execução sem `DEBUG=true` como produção.

### Credencial do Google Cloud

No Google Cloud Console, crie uma conta de serviço com acesso à API Cloud
Translation usada pelo projeto e gere uma chave JSON. Baixe o arquivo, abra-o num
editor local e copie todo o conteúdo JSON, desde a primeira `{` até a última `}`.
Cadastre esse texto integral como `GOOGLE_CREDENTIALS_JSON` em Actions. O workflow
grava o secret num arquivo temporário com permissão restrita e exporta
`GOOGLE_APPLICATION_CREDENTIALS`; quando o secret está vazio, essa etapa é pulada.
Não cole o conteúdo em issues, logs ou neste repositório. Restrinja e revogue a
chave no Google Cloud se ela deixar de ser necessária.

### SMTP do Gmail

Um exemplo comum é `EMAIL_HOST=smtp.gmail.com`, porta `587`, TLS `true`, seu
endereço Gmail em `EMAIL_HOST_USER` e uma senha de app em
`EMAIL_HOST_PASSWORD`. A senha de app não é a senha normal da conta. A
disponibilidade e os requisitos variam por conta: confira as regras e instruções
atuais do Google para SMTP e senhas de app antes de configurar.

## Disparar a coleta manualmente

1. Abra a aba **Actions** do repositório e escolha **Coleta diária**.
2. Clique em **Run workflow**.
3. Escolha a branch padrão, a fonte (`todas`, `hackernews` ou `tabnews`), o número
   de dias e se deseja `dry_run`.
4. Para a primeira coleta, informe `dias=7`; nas execuções diárias, mantenha o
   padrão `dias=1`. `dry_run=true` simula sem gravar dados e sem enviar e-mails.
5. Clique novamente em **Run workflow** para iniciar.

O campo `todas` executa Hacker News e TabNews. O Dev.to não é coletado. A
concurrência do Actions mantém no máximo uma coleta em execução por vez e aguarda
uma execução existente terminar.

## Ler o log

Na aba **Actions**, abra a execução e depois o job **coletar**. Expanda cada passo.
O passo **Executar coleta** mostra por fonte os números `buscados`, `filtrados`,
`já existentes`, `escolhidos`, `traduzidos`, `rascunhos sem tradução` e `salvos`.
Um job verde indica que o comando terminou sem erro; um job vermelho inclui a
mensagem que levou ao código de saída diferente de zero. A chave JSON nunca é
impressa pelo passo que a grava.

## Se chegar um aviso

Avisos de falha incluem a fonte, o erro, o resumo de cada fonte e a data e hora.
Abra a execução correspondente no Actions para consultar o log completo. Corrija
credenciais ou disponibilidade da fonte conforme o erro, e então inicie uma
execução manual. O comando termina com erro mesmo se o envio do aviso por e-mail
falhar; nesse caso, o erro SMTP aparece no log e o erro da coleta permanece.

Um aviso de revisão informa quantos itens ficaram como rascunho por falta de
tradução. Eles não são publicados automaticamente; o autor decide no painel de
administração se deseja publicá-los.

O GitHub desativa os workflows agendados de repositórios públicos sem atividade
por 60 dias. Faça atividade no repositório e confira o estado do workflow para
reativá-lo, se necessário.

## Problemas comuns

- **Erro 503 ou 429 do Gemini:** o serviço está ocupado ou o limite gratuito foi atingido. A coleta espera e
  tenta de novo (até 5 vezes por modelo). Se o problema persistir, nenhum item é salvo e você recebe o aviso
  “Tradução indisponível”; a próxima coleta tenta de novo. Para ter um plano B, coloque mais de um modelo em
  `GEMINI_MODELO`, separados por vírgula.
- **Erro 404 ou 400 do Gemini:** o nome do modelo mudou ou a chave está errada. Confira o nome no AI Studio.
- **E-mail não sai (`SMTPServerDisconnected`):** confira `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS` e a senha de
  app (16 caracteres, sem espaços). Se a porta 587 não funcionar, tente `EMAIL_PORT=465`, `EMAIL_USE_SSL=true`
  e `EMAIL_USE_TLS=false`. Antivírus com “proteção de e-mail” também pode interferir. Uma falha no envio não
  interrompe a coleta.

