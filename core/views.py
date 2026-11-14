from django.conf import settings
from django.shortcuts import render

from conteudo.models import ItemConteudo
from conteudo.selectors import recentes


def home(request):
    return render(request, "core/home.html", {
        "noticias_recentes": recentes(ItemConteudo.Tipo.NOTICIA, 5),
        "artigos_recentes": recentes(ItemConteudo.Tipo.ARTIGO, 5),
    })


def fale_conosco(request):
    return render(request, "core/fale_conosco.html", {
        "email_contato": settings.EMAIL_CONTATO,
    })


def termos(request):
    return render(request, "core/termos.html", {"email_contato": settings.EMAIL_CONTATO})


def privacidade(request):
    return render(request, "core/privacidade.html", {"email_contato": settings.EMAIL_CONTATO})
