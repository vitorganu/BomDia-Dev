"""Contratos base para coletores futuros; não realiza requisições nesta etapa."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class ItemColetado:
    """Representa dados normalizados recebidos de uma fonte externa."""

    titulo_original: str
    url_original: str
    publicado_em: datetime
    autor: str = ""
    resumo_original: str = ""
    relevancia: int = 0
    tipo: str = "artigo"
    idioma_original: str = "pt-BR"
    titulo_pt: str = ""
    resumo_pt: str = ""
    traduzido: bool = False
    categorias: Optional[list] = None
    publicado: bool = True


class ColetorBase:
    """Interface comum para implementações específicas por fonte."""

    nome_fonte = ""

    def coletar(self) -> list[ItemColetado]:
        """Busca itens da fonte; subclasses implementarão a integração."""
        raise NotImplementedError
