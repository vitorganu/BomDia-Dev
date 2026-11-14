"""Filtro de palavras-chave inteiras, ignorando caixa e acentos."""
import re
import unicodedata

from conteudo.models import Categoria, PalavraChave


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in texto if unicodedata.category(c) != "Mn").casefold()


def categorias_encontradas(texto):
    normalizado = normalizar(texto)
    ids = set()
    for palavra in PalavraChave.objects.all():
        expressao = re.compile(r"(?<!\w)" + re.escape(normalizar(palavra.palavra)) + r"(?!\w)")
        if expressao.search(normalizado):
            ids.add(palavra.categoria_id)
    return list(Categoria.objects.filter(pk__in=ids).order_by("ordem", "nome"))


def categorias_do_item(item):
    return categorias_encontradas(f"{item.titulo_original} {item.resumo_original}")
