"""Coletor do Hacker News; detalhes recentes pela API Firebase oficial."""
from datetime import datetime, timedelta, timezone

import requests
from bs4 import BeautifulSoup

from coleta.coletores.base import ColetorBase, ItemColetado

BASE_URL = "https://hacker-news.firebaseio.com/v0"
USER_AGENT = "BomDiaDev/1.0 (coletor de notícias; open source)"
TIMEOUT = (4, 12)
MAX_STORIES = 30
MAX_SEARCH_PAGES = 3
SEARCH_URL = "https://hn.algolia.com/api/v1/search_by_date"


class ColetorHackerNews(ColetorBase):
    nome_fonte = "Hacker News"

    def __init__(self, session=None, timeout=TIMEOUT, max_stories=MAX_STORIES):
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
        self.timeout = timeout
        self.max_stories = min(max(1, max_stories), MAX_STORIES)

    def _get_json(self, caminho):
        resposta = self.session.get(f"{BASE_URL}/{caminho}.json", timeout=self.timeout)
        resposta.raise_for_status()
        return resposta.json()

    def coletar(self, dias=1):
        if dias > 1:
            return self._coletar_historico(dias)
        ids = self._get_json("topstories")
        if not isinstance(ids, list):
            raise ValueError("A API do Hacker News retornou uma lista inesperada.")
        corte = datetime.now(timezone.utc) - timedelta(days=1)
        itens = []
        for identificador in ids[:self.max_stories]:
            dado = self._get_json(f"item/{identificador}")
            if not isinstance(dado, dict) or dado.get("type") != "story" or not dado.get("url"):
                continue
            publicado = datetime.fromtimestamp(dado.get("time", 0), tz=timezone.utc)
            if publicado < corte:
                continue
            itens.append(ItemColetado(
                titulo_original=(dado.get("title") or "")[:300],
                url_original=dado["url"], publicado_em=publicado, autor="",
                resumo_original="", relevancia=max(0, int(dado.get("score") or 0)),
                tipo="noticia", idioma_original="en",
            ))
        return itens

    def _coletar_historico(self, dias):
        """Usa a busca pública HN/Algolia com teto fixo de páginas e resultados."""
        dias = min(max(1, int(dias)), 7)
        agora = datetime.now(timezone.utc)
        inicio = agora - timedelta(days=dias)
        itens = []
        for pagina in range(MAX_SEARCH_PAGES):
            resposta = self.session.get(SEARCH_URL, params={
                "tags": "story", "numericFilters": f"created_at_i>{int(inicio.timestamp())}",
                "hitsPerPage": 100, "page": pagina,
            }, timeout=self.timeout)
            resposta.raise_for_status()
            payload = resposta.json()
            for hit in payload.get("hits", []):
                try:
                    publicado = datetime.fromtimestamp(int(hit["created_at_i"]), timezone.utc)
                    relevancia = max(0, int(hit.get("points") or 0))
                except (KeyError, TypeError, ValueError):
                    continue
                titulo = BeautifulSoup(hit.get("title") or "", "html.parser").get_text(" ", strip=True)
                url = hit.get("url")
                if publicado < inicio or not titulo or not url:
                    continue
                itens.append(ItemColetado(
                    titulo_original=titulo[:300], url_original=url,
                    publicado_em=publicado, autor="", relevancia=relevancia,
                    tipo="noticia", idioma_original="en",
                ))
            if pagina + 1 >= min(int(payload.get("nbPages") or 0), MAX_SEARCH_PAGES):
                break
        return itens
