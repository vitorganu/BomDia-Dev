import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone
from conteudo.models import Fonte, ItemConteudo


@pytest.mark.django_db
def test_item_exibe_autor_padrao():
    fonte = Fonte.objects.create(nome="Fonte teste", url="https://example.invalid", tipo=Fonte.Tipo.API)
    item = ItemConteudo.objects.create(tipo=ItemConteudo.Tipo.NOTICIA, titulo_original="Notícia de teste", url_original="https://example.invalid/item", publicado_em=timezone.now(), fonte=fonte)
    assert item.autor_exibicao == "Não informado"


@pytest.mark.django_db
def test_url_original_e_unica():
    fonte = Fonte.objects.create(nome="Fonte teste", url="https://example.invalid", tipo=Fonte.Tipo.API)
    campos = {"tipo": ItemConteudo.Tipo.NOTICIA, "titulo_original": "Teste", "url_original": "https://example.invalid/item", "publicado_em": timezone.now(), "fonte": fonte}
    ItemConteudo.objects.create(**campos)
    with pytest.raises(IntegrityError), transaction.atomic():
        ItemConteudo.objects.create(**campos)
