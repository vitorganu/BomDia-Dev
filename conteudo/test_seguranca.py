import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from conteudo.models import Fonte, ItemConteudo


@pytest.fixture
def fonte(db):
    return Fonte.objects.create(nome="Fonte", url="https://example.invalid", tipo=Fonte.Tipo.API)


def novo_item(fonte, url):
    return ItemConteudo(
        tipo=ItemConteudo.Tipo.NOTICIA, titulo_original="Título", url_original=url,
        publicado_em=timezone.now(), fonte=fonte,
    )


@pytest.mark.parametrize("url", [
    "javascript:alert(1)", "ftp://example.invalid/arquivo", "data:text/html,oi", "//example.invalid", "",
])
def test_save_recusa_endereco_que_nao_e_http(fonte, url):
    with pytest.raises(ValueError):
        novo_item(fonte, url).save()
    assert not ItemConteudo.objects.exists()


@pytest.mark.parametrize("url", ["javascript:alert(1)", "ftp://example.invalid/a"])
def test_clean_mostra_erro_no_formulario_do_admin(fonte, url):
    with pytest.raises(ValidationError) as erro:
        novo_item(fonte, url).clean()
    assert "url_original" in erro.value.message_dict


@pytest.mark.parametrize("url", ["https://example.invalid/a", "http://example.invalid/a", "HTTPS://EXAMPLE.INVALID/A"])
def test_save_aceita_http_e_https(fonte, url):
    item = novo_item(fonte, url)
    item.save()
    assert ItemConteudo.objects.filter(pk=item.pk).exists()
