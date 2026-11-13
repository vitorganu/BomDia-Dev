import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import Client
from django.utils import timezone

from conteudo.models import Categoria, Fonte, ItemConteudo, PalavraChave
from conteudo.selectors import recentes


@pytest.mark.django_db
def test_modelos_e_url_unica():
    categoria = Categoria.objects.create(nome="IA", slug="ia", ordem=1)
    PalavraChave.objects.create(palavra="machine learning", categoria=categoria)
    fonte = Fonte.objects.create(nome="Fonte teste", url="https://example.invalid", tipo=Fonte.Tipo.API)
    campos = {"tipo": ItemConteudo.Tipo.NOTICIA, "titulo_original": "Teste",
              "url_original": "https://example.invalid/item", "publicado_em": timezone.now(),
              "fonte": fonte}
    item = ItemConteudo.objects.create(**campos)
    item.categorias.add(categoria)
    assert item.autor_exibicao == "Não informado"
    assert item.categorias.get() == categoria
    with pytest.raises(IntegrityError), transaction.atomic():
        ItemConteudo.objects.create(**campos)


@pytest.mark.django_db
def test_recentes_filtra_publicados_e_ordena():
    fonte = Fonte.objects.create(nome="Fonte", url="https://example.invalid", tipo=Fonte.Tipo.API)
    agora = timezone.now()
    for numero, publicado in ((1, True), (2, True), (3, False)):
        ItemConteudo.objects.create(
            tipo=ItemConteudo.Tipo.NOTICIA, titulo_original=f"Item {numero}",
            url_original=f"https://example.invalid/{numero}", publicado_em=agora,
            fonte=fonte, publicado=publicado,
        )
    assert [item.titulo_original for item in recentes(ItemConteudo.Tipo.NOTICIA, 1)] == ["Item 2"]
    assert len(recentes(ItemConteudo.Tipo.NOTICIA, 10)) == 2


@pytest.mark.django_db
def test_seed_demo_idempotente():
    call_command("seed_demo", verbosity=0)
    primeira_contagem = ItemConteudo.objects.count()
    call_command("seed_demo", verbosity=0)
    assert primeira_contagem == 30
    assert ItemConteudo.objects.count() == primeira_contagem
    assert not ItemConteudo.objects.exclude(titulo_pt__startswith="[DEMO]").exists()


@pytest.mark.django_db
@pytest.mark.parametrize("url", [
    "/", "/noticias/", "/noticias/1/", "/artigos/", "/artigos/1/",
    "/fale-conosco/", "/termos/", "/privacidade/",
])
def test_rotas_respondem_200(url):
    if url.endswith("/1/"):
        fonte = Fonte.objects.create(nome="Fonte", url="https://example.invalid", tipo=Fonte.Tipo.API)
        tipo = ItemConteudo.Tipo.NOTICIA if "/noticias/" in url else ItemConteudo.Tipo.ARTIGO
        ItemConteudo.objects.create(tipo=tipo, titulo_original="Demo",
            url_original=f"https://example.invalid/{tipo}", publicado_em=timezone.now(), fonte=fonte)
    resposta = Client().get(url)
    assert resposta.status_code == 200
