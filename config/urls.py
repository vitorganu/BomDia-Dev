from django.contrib import admin
from django.http import HttpResponse
from django.urls import path

from conteudo import views as conteudo_views
from core import views as core_views


def saude(request):
    """Verificação de saúde para a hospedagem (responde 200 sem consultar o banco)."""
    return HttpResponse("ok", content_type="text/plain")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", core_views.home, name="home"),
    path("noticias/", conteudo_views.noticias, name="noticias"),
    path("noticias/<int:pk>/", conteudo_views.noticia_detalhe, name="noticia_detalhe"),
    path("artigos/", conteudo_views.artigos, name="artigos"),
    path("artigos/<int:pk>/", conteudo_views.artigo_detalhe, name="artigo_detalhe"),
    path("fale-conosco/", core_views.fale_conosco, name="fale_conosco"),
    path("termos/", core_views.termos, name="termos"),
    path("privacidade/", core_views.privacidade, name="privacidade"),
    path("saude/", saude, name="saude"),
]
