# Contratos entre áreas — Etapa 0

Este arquivo define a interface mínima para as próximas etapas. Alterações incompatíveis devem ser combinadas antes de serem feitas.

## Aplicativo `conteudo`

- `Fonte`: cadastro de origem. Coleta só deve considerar fontes `ativa=True` e `termos_verificados=True`.
- `ItemConteudo`: registro único de notícia ou artigo, identificado globalmente por `url_original`. O campo `tipo` aceita `noticia` ou `artigo`.
- `Tag`: classificação associada ao item por `item.tags`.
- Títulos e resumos originais e em português são campos separados. Resumo é limitado a 300 caracteres. O texto completo de terceiros não deve ser armazenado.
- `autor` vazio deve ser apresentado como “Não informado”, usando `autor_exibicao`.
- `publicado=False` permite retirar o item da exibição sem apagá-lo.
- Datas são armazenadas com fuso (`USE_TZ=True`); o fuso padrão da aplicação é `America/Sao_Paulo`.

## Configuração

- `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` e `DATABASE_URL` são configurações de ambiente. Não versionar segredos ou `.env`.
- Sem `DATABASE_URL`, usa SQLite local. URLs `postgres://` e `postgresql://` habilitam PostgreSQL.
- Não executar coleta de rede em testes. Coletores futuros devem aceitar respostas simuladas.

## Convenções para coleta e exibição

- Coletores criam ou atualizam itens com `update_or_create(url_original=...)`, sem duplicar URLs.
- O texto a exibir é `titulo_pt`/`resumo_pt` quando preenchido; caso contrário usa-se o original, conforme a etapa de tradução.
- `seed_demo` cria apenas registros fictícios sob `example.invalid`, é idempotente e não chama serviços externos.
- As telas devem exibir fonte e link original e não publicar o texto integral de terceiros.

## Escopo

Vagas, eventos, comunidade, login, favoritos, tradução e coleta real não fazem parte desta fundação. As decisões pendentes em `docs/PROJETO.md` continuam pendentes.
