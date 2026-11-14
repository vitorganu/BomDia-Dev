from datetime import datetime, timezone

import pytest
import responses
from django.core.management import call_command
from django.test import override_settings

from coleta.coletores.base import ItemColetado
from coleta.coletores.tabnews import API_URL, ColetorTabNews, url_http_valida
from coleta.filtros import categorias_encontradas
from coleta.selecao import selecionar
from coleta.servicos import salvar_itens
from conteudo.models import Categoria, Fonte, ItemConteudo, PalavraChave


@pytest.fixture(autouse=True)
def palavras(db):
    call_command("loaddata", "categorias_iniciais", verbosity=0)


@pytest.mark.django_db
@responses.activate
def test_coletor_mapeia_campos_e_resumo():
    responses.add(responses.GET, API_URL, json=[{"title": "Machine learning com Python",
        "owner_username": "dev", "slug": "post", "status": "published",
        "parent_id": None, "published_at": "2026-11-12T10:00:00Z", "tabcoins": 12,
        "body": "# Machine learning\n\nResumo **curto**."}], status=200)
    item = ColetorTabNews().coletar()[0]
    assert item.autor == "dev" and item.relevancia == 12
    assert item.url_original == "https://www.tabnews.com.br/dev/post"
    assert item.resumo_original == "Machine learning Resumo curto."
    assert len(item.resumo_original) <= 300
    assert responses.calls[0].request.headers["User-Agent"].startswith("BomDiaDev/")


@pytest.mark.django_db
def test_filtro_palavra_inteira_acentos_e_regex():
    engenharia = Categoria.objects.get(slug="engenharia")
    categoria_java = Categoria.objects.create(nome="Linguagens", slug="linguagens", ordem=99)
    for p, categoria in (("java", categoria_java), ("C++", engenharia),
                         ("Node.js", engenharia), ("CI/CD", engenharia),
                         ("inteligência artificial", engenharia)):
        PalavraChave.objects.get_or_create(palavra=p, defaults={"categoria": categoria})
    assert engenharia in categorias_encontradas("C++ node.JS CI/CD INTELIGENCIA ARTIFICIAL")
    assert categoria_java not in categorias_encontradas("javascript")
    assert categorias_encontradas("C plus plus; node js; cicd") == []


def _item(pontos):
    return ItemColetado(f"Item {pontos}", f"https://example.invalid/{pontos}",
                        datetime(2026, 11, 12, tzinfo=timezone.utc), relevancia=pontos)


@override_settings(LIMITE_DIARIO_NOTICIAS=3, NOTICIA_CORTE_RELATIVO=0.5)
def test_selecao_noticias_uma_duas_tres():
    assert len(selecionar([_item(100), _item(40)], "noticia")) == 1
    assert len(selecionar([_item(100), _item(60), _item(20)], "noticia")) == 2
    assert len(selecionar([_item(100), _item(60), _item(50), _item(1)], "noticia")) == 3


@pytest.mark.django_db
def test_salvar_preserva_item_despublicado():
    fonte = Fonte.objects.create(nome="Fonte teste", url="https://example.invalid",
        tipo=Fonte.Tipo.API, termos_verificados=True)
    anterior = _item(90)
    categoria = Categoria.objects.get(slug="ia")
    item = ItemConteudo.objects.create(tipo="artigo", titulo_original="Original",
        url_original=anterior.url_original, publicado_em=anterior.publicado_em,
        fonte=fonte, relevancia=2, publicado=False)
    salvar_itens([(anterior, [categoria])], fonte)
    item.refresh_from_db()
    assert item.publicado is False and item.relevancia == 90
    assert item.titulo_original == "Original"


def test_rejeita_esquema_invalido():
    assert not url_http_valida("javascript:alert(1)")
    assert not url_http_valida("ftp://example.invalid")
    assert url_http_valida("https://example.invalid")
