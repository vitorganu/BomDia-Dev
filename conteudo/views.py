from urllib.parse import urlencode

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from . import selectors
from .models import Categoria, ItemConteudo

ITENS_POR_PAGINA = 20


def _lista(request, tipo, titulo):
    categorias = list(Categoria.objects.all())
    slug = request.GET.get("categoria", "").strip()
    if slug not in {categoria.slug for categoria in categorias}:
        slug = ""
    termo = request.GET.get("q", "").strip()[: selectors.TAMANHO_MAXIMO_BUSCA]

    itens = selectors.listar(tipo, categoria_slug=slug, termo=termo)
    pagina = Paginator(itens, ITENS_POR_PAGINA).get_page(request.GET.get("pagina"))

    parametros = {}
    if slug:
        parametros["categoria"] = slug
    if termo:
        parametros["q"] = termo

    return render(request, "conteudo/lista.html", {
        "tipo": tipo,
        "titulo_pagina": titulo,
        "destaque": None if termo else selectors.destaque(tipo, categoria_slug=slug),
        "pagina": pagina,
        "categorias": categorias,
        "categoria_atual": slug,
        "termo": termo,
        "parametros_url": urlencode(parametros),
    })


def noticias(request):
    return _lista(request, ItemConteudo.Tipo.NOTICIA, "Notícias")


def artigos(request):
    return _lista(request, ItemConteudo.Tipo.ARTIGO, "Artigos")


def _detalhe(request, pk, tipo):
    item = get_object_or_404(
        ItemConteudo.objects.select_related("fonte"), pk=pk, tipo=tipo, publicado=True
    )
    return render(request, "conteudo/detalhe.html", {"item": item, "tipo": tipo})


def noticia_detalhe(request, pk):
    return _detalhe(request, pk, ItemConteudo.Tipo.NOTICIA)


def artigo_detalhe(request, pk):
    return _detalhe(request, pk, ItemConteudo.Tipo.ARTIGO)
