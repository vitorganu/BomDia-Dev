"""Escolha dos itens diários de maior relevância."""
from django.conf import settings
from conteudo.models import ItemConteudo


def selecionar(itens, tipo=ItemConteudo.Tipo.ARTIGO, limite=None):
    """Escolhe os itens de maior relevância.

    `limite` é a quantidade máxima. Com None, vale o limite diário configurado.
    """
    ordenados = sorted(itens, key=lambda item: item.relevancia, reverse=True)
    if tipo == ItemConteudo.Tipo.NOTICIA:
        maximo = settings.LIMITE_DIARIO_NOTICIAS if limite is None else limite
        if not ordenados or maximo <= 0:
            return []
        corte = ordenados[0].relevancia * settings.NOTICIA_CORTE_RELATIVO
        return [i for i in ordenados if i.relevancia >= corte][:maximo]
    maximo = settings.LIMITE_DIARIO_ARTIGOS if limite is None else limite
    return ordenados[:max(0, maximo)]
