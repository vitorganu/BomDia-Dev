from datetime import timedelta

from django.db.models import Q
from django.utils import timezone

from .models import ItemConteudo

DIAS_DESTAQUE = 7
TAMANHO_MAXIMO_BUSCA = 100


def publicados(tipo):
    """Itens publicados do tipo, do mais novo ao mais antigo."""
    return (
        ItemConteudo.objects.filter(tipo=tipo, publicado=True)
        .select_related("fonte")
        .order_by("-publicado_em", "-id")
    )


def recentes(tipo, n):
    """Até n itens publicados do tipo, do mais novo ao mais antigo."""
    return publicados(tipo)[:n]


def listar(tipo, categoria_slug="", termo=""):
    """Itens publicados do tipo, filtrados por categoria e por busca de texto."""
    itens = publicados(tipo)
    if categoria_slug:
        itens = itens.filter(categorias__slug=categoria_slug)
    termo = (termo or "").strip()[:TAMANHO_MAXIMO_BUSCA]
    if termo:
        itens = itens.filter(
            Q(titulo_original__icontains=termo)
            | Q(titulo_pt__icontains=termo)
            | Q(resumo_original__icontains=termo)
            | Q(resumo_pt__icontains=termo)
            | Q(autor__icontains=termo)
        )
    return itens


def destaque(tipo, categoria_slug="", dias=DIAS_DESTAQUE):
    """Item de maior relevância entre os publicados nos últimos `dias` dias.

    Devolve None quando não há nenhum.
    """
    desde = timezone.now() - timedelta(days=dias)
    itens = publicados(tipo).filter(publicado_em__gte=desde)
    if categoria_slug:
        itens = itens.filter(categorias__slug=categoria_slug)
    return itens.order_by("-relevancia", "-publicado_em", "-id").first()
