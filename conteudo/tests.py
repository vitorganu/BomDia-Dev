import itertools
from datetime import timedelta

import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from conteudo import selectors
from conteudo.models import Categoria, Fonte, ItemConteudo, PalavraChave

NOTICIA = ItemConteudo.Tipo.NOTICIA
ARTIGO = ItemConteudo.Tipo.ARTIGO
_contador = itertools.count(1)


@pytest.fixture
def fonte(db):
    return Fonte.objects.create(
        nome="Fonte de teste", url="https://example.invalid", tipo=Fonte.Tipo.API
    )


@pytest.fixture
def categoria_ia(db):
    return Categoria.objects.create(nome="IA", slug="ia", ordem=1)


@pytest.fixture
def categoria_dados(db):
    return Categoria.objects.create(nome="Dados", slug="dados", ordem=2)


def criar_item(fonte, tipo=NOTICIA, categorias=(), **campos):
    numero = next(_contador)
    dados = {
        "tipo": tipo,
        "titulo_original": f"Título {numero}",
        "url_original": f"https://example.invalid/item-{numero}",
        "publicado_em": timezone.now(),
        "fonte": fonte,
    }
    dados.update(campos)
    item = ItemConteudo.objects.create(**dados)
    for categoria in categorias:
        item.categorias.add(categoria)
    return item


def titulos(resposta):
    return [item.titulo_original for item in resposta.context["pagina"]]


# ---------- modelos ----------

def test_modelos_e_url_unica(fonte, categoria_ia):
    PalavraChave.objects.create(palavra="machine learning", categoria=categoria_ia)
    item = criar_item(fonte, categorias=[categoria_ia], url_original="https://example.invalid/x")
    assert item.autor_exibicao == "Não informado"
    assert item.categorias.get() == categoria_ia
    with pytest.raises(IntegrityError), transaction.atomic():
        criar_item(fonte, url_original="https://example.invalid/x")


def test_titulo_e_resumo_exibicao(fonte):
    sem_traducao = criar_item(fonte, titulo_original="Original", resumo_original="Resumo original")
    com_traducao = criar_item(
        fonte, titulo_original="Original", titulo_pt="Traduzido",
        resumo_original="Resumo original", resumo_pt="Resumo traduzido",
    )
    assert sem_traducao.titulo_exibicao == "Original"
    assert sem_traducao.resumo_exibicao == "Resumo original"
    assert com_traducao.titulo_exibicao == "Traduzido"
    assert com_traducao.resumo_exibicao == "Resumo traduzido"


# ---------- selectors ----------

def test_recentes_filtra_publicados_e_ordena(fonte):
    agora = timezone.now()
    criar_item(fonte, titulo_original="Antigo", publicado_em=agora - timedelta(days=1))
    criar_item(fonte, titulo_original="Novo", publicado_em=agora)
    criar_item(fonte, titulo_original="Oculto", publicado=False)
    assert [i.titulo_original for i in selectors.recentes(NOTICIA, 10)] == ["Novo", "Antigo"]
    assert [i.titulo_original for i in selectors.recentes(NOTICIA, 1)] == ["Novo"]


def test_listar_nao_mistura_tipos(fonte):
    criar_item(fonte, tipo=NOTICIA, titulo_original="Uma notícia")
    criar_item(fonte, tipo=ARTIGO, titulo_original="Um artigo")
    assert [i.titulo_original for i in selectors.listar(ARTIGO)] == ["Um artigo"]


# ---------- listas: paginação, filtro e busca ----------

def test_lista_pagina_de_20_em_20(client, fonte):
    for _ in range(25):
        criar_item(fonte)
    primeira = client.get(reverse("noticias"))
    segunda = client.get(reverse("noticias"), {"pagina": 2})
    assert primeira.context["pagina"].paginator.num_pages == 2
    assert len(primeira.context["pagina"]) == 20
    assert len(segunda.context["pagina"]) == 5


def test_pagina_invalida_nao_quebra(client, fonte):
    criar_item(fonte)
    assert client.get(reverse("noticias"), {"pagina": "abc"}).status_code == 200
    assert client.get(reverse("noticias"), {"pagina": 999}).status_code == 200


def test_lista_ignora_despublicados(client, fonte):
    criar_item(fonte, titulo_original="Visível")
    criar_item(fonte, titulo_original="Oculto", publicado=False)
    assert titulos(client.get(reverse("noticias"))) == ["Visível"]


def test_filtro_por_categoria(client, fonte, categoria_ia, categoria_dados):
    criar_item(fonte, titulo_original="Sobre IA", categorias=[categoria_ia])
    criar_item(fonte, titulo_original="Sobre dados", categorias=[categoria_dados])
    resposta = client.get(reverse("noticias"), {"categoria": "ia"})
    assert titulos(resposta) == ["Sobre IA"]
    assert resposta.context["categoria_atual"] == "ia"
    assert [c.slug for c in resposta.context["categorias"]] == ["ia", "dados"]


def test_categoria_desconhecida_e_ignorada(client, fonte, categoria_ia):
    criar_item(fonte, titulo_original="Qualquer", categorias=[categoria_ia])
    resposta = client.get(reverse("noticias"), {"categoria": "nao-existe"})
    assert resposta.context["categoria_atual"] == ""
    assert titulos(resposta) == ["Qualquer"]


def test_busca_por_titulo_resumo_e_autor(client, fonte):
    criar_item(fonte, titulo_original="Novidades em Python")
    criar_item(fonte, titulo_original="Outro", resumo_pt="Fala de PYTHON no resumo")
    criar_item(fonte, titulo_original="Mais um", autor="Guido Python")
    criar_item(fonte, titulo_original="Nada a ver")
    resposta = client.get(reverse("noticias"), {"q": "python"})
    assert sorted(titulos(resposta)) == ["Mais um", "Novidades em Python", "Outro"]
    assert resposta.context["termo"] == "python"


def test_busca_sem_resultado_mostra_pagina_vazia(client, fonte):
    criar_item(fonte, titulo_original="Algo")
    resposta = client.get(reverse("noticias"), {"q": "zzzz"})
    assert resposta.status_code == 200
    assert titulos(resposta) == []


def test_filtro_e_busca_juntos(client, fonte, categoria_ia, categoria_dados):
    criar_item(fonte, titulo_original="Python em IA", categorias=[categoria_ia])
    criar_item(fonte, titulo_original="Python em dados", categorias=[categoria_dados])
    resposta = client.get(reverse("noticias"), {"categoria": "ia", "q": "python"})
    assert titulos(resposta) == ["Python em IA"]


def test_parametros_url_mantem_filtros_sem_pagina(client, fonte, categoria_ia):
    criar_item(fonte, categorias=[categoria_ia])
    resposta = client.get(reverse("noticias"), {"categoria": "ia", "q": "x", "pagina": 2})
    assert resposta.context["parametros_url"] == "categoria=ia&q=x"


# ---------- destaque ----------

def test_destaque_e_o_mais_relevante_dos_ultimos_7_dias(client, fonte):
    agora = timezone.now()
    criar_item(fonte, titulo_original="Pouco relevante", relevancia=10, publicado_em=agora)
    criar_item(fonte, titulo_original="Campeão", relevancia=50, publicado_em=agora - timedelta(days=3))
    criar_item(fonte, titulo_original="Velho demais", relevancia=999, publicado_em=agora - timedelta(days=8))
    criar_item(fonte, titulo_original="Oculto", relevancia=900, publicado=False)
    resposta = client.get(reverse("noticias"))
    assert resposta.context["destaque"].titulo_original == "Campeão"


def test_destaque_vazio_quando_nao_ha_itens_recentes(client, fonte):
    criar_item(fonte, relevancia=100, publicado_em=timezone.now() - timedelta(days=30))
    assert client.get(reverse("noticias")).context["destaque"] is None


def test_destaque_some_na_busca_e_respeita_categoria(client, fonte, categoria_ia, categoria_dados):
    criar_item(fonte, titulo_original="IA média", relevancia=20, categorias=[categoria_ia])
    criar_item(fonte, titulo_original="Dados top", relevancia=80, categorias=[categoria_dados])
    na_categoria = client.get(reverse("noticias"), {"categoria": "ia"})
    em_busca = client.get(reverse("noticias"), {"q": "IA"})
    assert na_categoria.context["destaque"].titulo_original == "IA média"
    assert em_busca.context["destaque"] is None


# ---------- detalhe ----------

def test_detalhe_mostra_item_publicado(client, fonte):
    item = criar_item(fonte, tipo=ARTIGO)
    resposta = client.get(reverse("artigo_detalhe", args=[item.pk]))
    assert resposta.status_code == 200
    assert resposta.context["item"] == item


def test_detalhe_404_para_oculto_e_tipo_errado(client, fonte):
    oculto = criar_item(fonte, publicado=False)
    artigo = criar_item(fonte, tipo=ARTIGO)
    assert client.get(reverse("noticia_detalhe", args=[oculto.pk])).status_code == 404
    assert client.get(reverse("noticia_detalhe", args=[artigo.pk])).status_code == 404


# ---------- administração ----------

def test_admin_despublica_e_publica_itens(admin_client, fonte):
    item = criar_item(fonte)
    lista = reverse("admin:conteudo_itemconteudo_changelist")
    resposta = admin_client.post(
        lista, {"action": "despublicar", "_selected_action": [item.pk], "index": 0}
    )
    assert resposta.status_code == 302
    item.refresh_from_db()
    assert item.publicado is False
    admin_client.post(lista, {"action": "publicar", "_selected_action": [item.pk], "index": 0})
    item.refresh_from_db()
    assert item.publicado is True


# ---------- seed e rotas ----------

def test_seed_demo_idempotente(db):
    call_command("seed_demo", verbosity=0)
    primeira_contagem = ItemConteudo.objects.count()
    call_command("seed_demo", verbosity=0)
    assert primeira_contagem == 30
    assert ItemConteudo.objects.count() == primeira_contagem
    assert not ItemConteudo.objects.exclude(titulo_pt__startswith="[DEMO]").exists()


@pytest.mark.parametrize("nome", ["home", "noticias", "artigos", "fale_conosco", "termos", "privacidade"])
def test_rotas_sem_parametro_respondem_200(client, db, nome):
    assert client.get(reverse(nome)).status_code == 200


def test_rotas_de_detalhe_respondem_200(client, fonte):
    noticia = criar_item(fonte, tipo=NOTICIA)
    artigo = criar_item(fonte, tipo=ARTIGO)
    assert client.get(reverse("noticia_detalhe", args=[noticia.pk])).status_code == 200
    assert client.get(reverse("artigo_detalhe", args=[artigo.pk])).status_code == 200


# ---------- menu lateral ----------

def trecho_do_link_ativo(html):
    antes = html.split('aria-current="page"')[0]
    return antes.rsplit("<a ", 1)[1]


@pytest.mark.parametrize("rota,destino", [
    ("home", 'href="/"'),
    ("noticias", 'href="/noticias/"'),
    ("artigos", 'href="/artigos/"'),
])
def test_menu_marca_so_a_pagina_atual(client, db, rota, destino):
    html = client.get(reverse(rota)).content.decode()
    assert html.count('aria-current="page"') == 1
    assert destino in trecho_do_link_ativo(html)


def test_menu_marca_artigos_no_detalhe_de_artigo(client, fonte):
    item = criar_item(fonte, tipo=ARTIGO)
    html = client.get(reverse("artigo_detalhe", args=[item.pk])).content.decode()
    assert 'href="/artigos/"' in trecho_do_link_ativo(html)


def test_menu_sem_item_ativo_nas_paginas_de_apoio(client, db):
    for rota in ("fale_conosco", "termos", "privacidade"):
        assert 'aria-current="page"' not in client.get(reverse(rota)).content.decode()
