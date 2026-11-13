from .models import ItemConteudo


def recentes(tipo, n):
    """Retorna até n itens publicados do tipo, do mais novo ao mais antigo."""
    return ItemConteudo.objects.filter(tipo=tipo, publicado=True).order_by(
        "-publicado_em", "-id"
    )[:n]
