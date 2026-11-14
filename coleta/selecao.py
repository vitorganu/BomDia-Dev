"""Escolha dos itens diários de maior relevância."""
from django.conf import settings
from conteudo.models import ItemConteudo


def selecionar(itens, tipo=ItemConteudo.Tipo.ARTIGO):
    ordenados = sorted(itens, key=lambda item: item.relevancia, reverse=True)
    if tipo == ItemConteudo.Tipo.NOTICIA:
        if not ordenados or settings.LIMITE_DIARIO_NOTICIAS <= 0:
            return []
        corte = ordenados[0].relevancia * settings.NOTICIA_CORTE_RELATIVO
        return [i for i in ordenados if i.relevancia >= corte][:settings.LIMITE_DIARIO_NOTICIAS]
    return ordenados[:max(0, settings.LIMITE_DIARIO_ARTIGOS)]
