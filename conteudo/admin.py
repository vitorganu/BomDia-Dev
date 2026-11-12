from django.contrib import admin
from .models import Fonte, ItemConteudo, Tag


@admin.register(Fonte)
class FonteAdmin(admin.ModelAdmin):
    list_display = ("nome", "tipo", "idioma", "termos_verificados", "ativa")
    list_filter = ("tipo", "ativa", "termos_verificados")
    search_fields = ("nome", "url")


@admin.register(ItemConteudo)
class ItemConteudoAdmin(admin.ModelAdmin):
    list_display = ("titulo_pt", "tipo", "fonte", "publicado_em", "relevancia", "publicado")
    list_filter = ("tipo", "publicado", "fonte", "traduzido")
    search_fields = ("titulo_original", "titulo_pt", "autor")
    filter_horizontal = ("tags",)


admin.site.register(Tag)
