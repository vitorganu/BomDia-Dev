from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Categoria, ItemConteudo


def _lista(request, tipo, titulo):
    itens = ItemConteudo.objects.filter(tipo=tipo, publicado=True)
    pagina = Paginator(itens, 20).get_page(request.GET.get("pagina"))
    return render(request, "conteudo/lista.html", {
        "tipo": tipo,
        "titulo_pagina": titulo,
        "destaque": None,
        "pagina": pagina,
        "categorias": Categoria.objects.all(),
        "categoria_atual": "",
        "termo": "",
    })


def noticias(request):
    return _lista(request, ItemConteudo.Tipo.NOTICIA, "Notícias")


def artigos(request):
    return _lista(request, ItemConteudo.Tipo.ARTIGO, "Artigos")


def _detalhe(request, pk, tipo):
    item = get_object_or_404(ItemConteudo, pk=pk, tipo=tipo, publicado=True)
    return render(request, "conteudo/detalhe.html", {"item": item, "tipo": tipo})


def noticia_detalhe(request, pk):
    return _detalhe(request, pk, ItemConteudo.Tipo.NOTICIA)


def artigo_detalhe(request, pk):
    return _detalhe(request, pk, ItemConteudo.Tipo.ARTIGO)
