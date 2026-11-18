from django.contrib import admin

from .models import Categoria, Fonte, ItemConteudo, PalavraChave


@admin.register(Fonte)
class FonteAdmin(admin.ModelAdmin):
    list_display = ("nome", "tipo", "idioma", "termos_verificados", "ativa")
    list_filter = ("tipo", "ativa", "termos_verificados")
    search_fields = ("nome", "url")


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nome", "slug", "ordem")
    prepopulated_fields = {"slug": ("nome",)}


@admin.register(PalavraChave)
class PalavraChaveAdmin(admin.ModelAdmin):
    list_display = ("palavra", "categoria")
    list_filter = ("categoria",)
    search_fields = ("palavra",)


@admin.register(ItemConteudo)
class ItemConteudoAdmin(admin.ModelAdmin):
    list_display = ("titulo_lista", "tipo", "fonte", "publicado_em", "relevancia", "publicado")
    list_filter = ("tipo", "publicado", "fonte", "categorias", "traduzido")
    search_fields = ("titulo_original", "titulo_pt", "autor", "url_original")
    filter_horizontal = ("categorias",)
    list_per_page = 50
    actions = ["despublicar", "publicar"]

    @admin.display(description="título", ordering="titulo_pt")
    def titulo_lista(self, item):
        return item.titulo_exibicao

    @admin.action(description="Despublicar itens selecionados (pedido de remoção)")
    def despublicar(self, request, queryset):
        total = queryset.update(publicado=False)
        self.message_user(request, f"{total} item(ns) despublicado(s).")

    @admin.action(description="Publicar itens selecionados")
    def publicar(self, request, queryset):
        total = queryset.update(publicado=True)
        self.message_user(request, f"{total} item(ns) publicado(s).")
