# Fase 1 — Checklist de fechamento

Este checklist leva o projeto do “código pronto” até a **Fase 1 concluída**, sem publicar. A publicação
(banco de produção, Render, secrets e coleta agendada) é a etapa seguinte e está resumida no fim.

Como usar: siga os blocos em ordem e marque cada item quando conferir. Os comandos supõem a pasta
`D:/projetos/BomDiaDev` e o ambiente ativado (`.venv/Scripts/Activate.ps1`). Sem ambiente, use o prefixo
`uv run --python 3.13 --with-requirements requirements.txt` antes de `python`.

## 1. Repositório e código

- [ ] As branches `etapa3/codex` e `etapa3/antigravity` estão mescladas na `main`:
  `git branch --merged main` mostra as duas.
- [ ] `docs/CONTRATOS.md` está na versão da Etapa 3 e o `.env.example` voltou ao repositório. Para isso, apague
  a linha `.env.example` do `.gitignore`. Mantenha a linha `.env`. Confirme: `git ls-files .env.example` deve
  mostrar o arquivo.
- [ ] `git status` está limpo e a `main` local é igual à `origin/main`.
- [ ] `pytest` passa. O total esperado é 117 testes (83 da `main` + 9 do Codex + 25 do Antigravity). Se o
  número for diferente, o que importa é que **nenhum falhe**.
- [ ] `python manage.py check` mostra “no issues” e `python manage.py makemigrations --check --dry-run`
  mostra “No changes detected”.
- [ ] Nada sensível foi versionado. Este comando não deve listar nada: `git ls-files | Select-String "\.env$|\.sqlite3$|\.venv|credencia|\.json$"`.
  (Se aparecer um `.json` que não seja da fixture `categorias_iniciais.json`, investigue.)

## 2. Site local

Prepare o banco com dados de demonstração:

```
python manage.py migrate
python manage.py carregar_categorias
python manage.py seed_demo
python manage.py runserver
```

Confira em `http://127.0.0.1:8000/`:

- [ ] **Home:** os cartões “Artigos recentes” e “Notícias recentes” aparecem e levam ao detalhe.
- [ ] **Notícias e Artigos:** o título da página aparece acima dos chips; os 8 chips de categoria filtram; a busca
  funciona; categoria e busca funcionam juntas; o cartão “Destaque” aparece; a paginação aparece depois de 20
  itens e mantém os filtros.
- [ ] **Detalhe:** mostra título, autor, data, fonte, resumo e o botão “Ler na fonte original”.
- [ ] **Fale Conosco, Termos e Privacidade** abrem. Com `EMAIL_CONTATO` no `.env`, o e-mail aparece.
- [ ] **Teclado:** com `Tab`, o primeiro foco é “Pular para o conteúdo”; o foco aparece em todo botão e link.
- [ ] **Celular (o ponto que ficou sem confirmação):** no navegador, `F12` e depois o modo dispositivo, com 390 px
  de largura. Confira que (a) não há rolagem horizontal, (b) nada fica cortado à direita (chips, busca e
  cartões), (c) o menu recolhível abre e fecha. No console do navegador, `document.documentElement.scrollWidth`
  deve ser igual a `window.innerWidth`.
- [ ] **Zoom de 200%:** o layout continua legível, sem sobreposição.

## 3. Coleta real, no seu computador (sem credenciais externas)

O objetivo é ver o fluxo completo funcionando, sem Google, sem banco de produção e sem SMTP. Para ver os
e-mails de aviso no terminal, ponha no `.env` uma linha `ALERTA_EMAIL=teste@exemplo.com` (sem `EMAIL_HOST`, os
e-mails são impressos no terminal).

Comece com um banco novo:

```
Remove-Item db.sqlite3
python manage.py migrate
python manage.py carregar_categorias
python manage.py createsuperuser
```

- [ ] **Primeira tentativa falha de propósito.** Rode `python manage.py coletar --fonte todas`. As duas fontes
  são criadas desativadas e a coleta recusa rodar (“inativa ou termos não verificados”). O terminal imprime o
  e-mail “Falha na coleta diária” e `echo $LASTEXITCODE` mostra `1`. Isso comprova o aviso de falha.
- [ ] **Leia os termos de uso** do TabNews e do Hacker News. Só continue se concordar com o uso.
- [ ] Em `/admin/`, abra **Fontes** e, em **TabNews** e **Hacker News**, marque “Termos verificados” e “Ativa”.
- [ ] `python manage.py coletar --fonte tabnews` salva até 10 artigos. Em `/artigos/` eles aparecem, com
  **resumo preenchido**.
- [ ] `python manage.py coletar --fonte hackernews --dias 7` roda sem erro. **Sem credenciais do Google**, os
  itens vão para rascunho: o terminal mostra “rascunhos sem tradução=N” e imprime o e-mail “Itens aguardando
  revisão”. `/noticias/` continua sem itens (o que prova que o site não publica inglês sem tradução) e no
  `/admin/` os itens aparecem com “Publicado” desmarcado.
- [ ] **Rodar de novo não duplica:** repita `coletar --fonte tabnews`. Deve mostrar `salvos=0`.
- [ ] **Despublicar:** no `/admin/`, em **Itens de conteúdo**, busque um item pelo endereço, marque-o e use a
  ação “Despublicar itens selecionados”. A página dele passa a dar “não encontrado”. Rode `coletar` de novo e
  confirme que ele **não volta**.

A tradução real (Google) e a coleta agendada ficam para a etapa de publicação.

## 4. Documentação

- [ ] `README.md` e `docs/PROJETO.md` refletem o estado final (status da Fase 1 e pendências marcadas).
- [ ] Os campos entre colchetes dos Termos e da Privacidade foram listados. Eles dependem de decisões de
  publicação (hospedagem, banco e provedor de e-mail) e serão fechados na etapa seguinte.
- [ ] `docs/COLETA.md`, `docs/DEPLOY.md`, `docs/REMOCAO.md`, `docs/CATEGORIAS.md` e `docs/CONTRATOS.md` existem
  e estão coerentes com o código.

## 5. Fechamento

- [ ] Marque a versão: `git tag -a fase1 -m "Fase 1 concluída"` e depois `git push origin fase1`.
- [ ] Atualize o status do `README.md` (“Fase 1 concluída; falta publicar”) e marque a Etapa 4 no roadmap.

## Limitações aceitas para a Fase 1

Estas limitações são conhecidas e não bloqueiam o fechamento (detalhes no fim do `docs/CONTRATOS.md`):

- A busca não ignora acentos no SQLite.
- A seleção por pontuação não detecta notícias repetidas sobre o mesmo assunto.
- No Hacker News, o filtro de tema olha só o título.
- Entram alguns artigos do TabNews que parecem divulgação própria (títulos com “Pitch:”).
- O cartão “Destaque” também aparece na lista de itens.
- O teto de tradução vale por execução, não por dia.

Polimento opcional, para decidir depois: filtrar títulos com “Pitch:”, tirar o destaque da lista e detectar
notícias parecidas.

## Depois da Fase 1: publicação (etapa seguinte)

Não faz parte deste checklist. Será feito em conjunto, nesta ordem:

1. Decidir o provedor de banco (Neon ou Supabase) e o de e-mail.
2. Criar a conta de serviço do Google (tradução) e o alerta de orçamento.
3. Criar o banco de produção e preparar o `.env` real.
4. Publicar na Render e conferir `/saude/` e `/admin/`.
5. Criar as fontes no admin de produção e marcá-las como verificadas e ativas.
6. Cadastrar os secrets no GitHub e testar o workflow: manual com `dry_run`, depois manual com `dias` igual a 7.
7. Fechar os campos dos textos legais e levá-los a um advogado.
8. Deixar o horário das 05:40 valer e conferir no dia seguinte, até as 06:59, se o conteúdo novo apareceu.
