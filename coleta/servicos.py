"""Orquestração provisória da coleta, sem chamadas externas nesta etapa."""


def coletar(fonte="todas", dry_run=False):
    """Ponto de entrada futuro para execução de coletores registrados."""
    return {"fonte": fonte, "dry_run": dry_run, "itens": 0}
