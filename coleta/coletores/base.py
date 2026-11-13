"""Contratos base para coletores futuros; não realiza requisições nesta etapa."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class ItemColetado:
    """Representa dados normalizados recebidos de uma fonte externa."""

    titulo_original: str
    url_original: str
    publicado_em: datetime
    autor: str = ""
    resumo_original: str = ""
    relevancia: int = 0


class ColetorBase:
    """Interface comum para implementações específicas por fonte."""

    nome_fonte = ""

    def coletar(self) -> list[ItemColetado]:
        """Busca itens da fonte; subclasses implementarão a integração."""
        raise NotImplementedError
