"""Coletor do Hacker News; detalhes recentes pela API Firebase oficial."""
from datetime import datetime, time, timedelta, timezone
import time as time_module

import requests
from requests.exceptions import ConnectionError, HTTPError, Timeout
from bs4 import BeautifulSoup
from django.utils import timezone as django_timezone

from coleta.coletores.base import ColetorBase, ItemColetado

BASE_URL = "https://hacker-news.firebaseio.com/v0"
USER_AGENT = "BomDiaDev/1.0 (coletor de notícias; open source)"
TIMEOUT = (4, 12)
MAX_STORIES = 30
MAX_DIAS = 7
HITS_POR_DIA = 40
SEARCH_URL = "https://hn.algolia.com/api/v1/search"
TENTATIVAS_REDE = 2


def _repetir_rede(requisicao):
    """Repete falhas transitórias de API até duas vezes, com espera crescente."""
    for tentativa in range(TENTATIVAS_REDE + 1):
        try:
            resposta = requisicao()
            resposta.raise_for_status()
            return resposta
        except (ConnectionError, Timeout, HTTPError) as erro:
            status = getattr(getattr(erro, "response", None), "status_code", None)
            transitoria = not isinstance(erro, HTTPError) or status == 429 or (status is not None and status >= 500)
            if not transitoria or tentativa >= TENTATIVAS_REDE:
                raise
            time_module.sleep(0.5 * (2 ** tentativa))


class ColetorHackerNews(ColetorBase):
    nome_fonte = "Hacker News"

    def __init__(self, session=None, timeout=TIMEOUT, max_stories=MAX_STORIES):
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
        self.timeout = timeout
        self.max_stories = min(max(1, max_stories), MAX_STORIES)

    def _get_json(self, caminho):
        resposta = _repetir_rede(lambda: self.session.get(f"{BASE_URL}/{caminho}.json", timeout=self.timeout))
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
        """Uma consulta por dia (calendário de Brasília), ordenada por relevância na busca HN/Algolia.

        Uma consulta por dia garante cobertura de todos os dias pedidos. Pedir só os mais
        recentes cobriria menos de um dia, porque o Hacker News recebe milhares de histórias por semana.
        """
        dias = min(max(1, int(dias)), MAX_DIAS)
        fuso_local = django_timezone.get_default_timezone()
        agora = datetime.now(timezone.utc)
        hoje = agora.astimezone(fuso_local).date()
        itens = []
        for deslocamento in range(dias):
            dia = hoje - timedelta(days=deslocamento)
            inicio = datetime.combine(dia, time.min, tzinfo=fuso_local).astimezone(timezone.utc)
            fim = min(inicio + timedelta(days=1), agora)
            resposta = _repetir_rede(lambda: self.session.get(SEARCH_URL, params={
                "tags": "story",
                "numericFilters": f"created_at_i>={int(inicio.timestamp())},created_at_i<{int(fim.timestamp())}",
                "hitsPerPage": HITS_POR_DIA,
            }, timeout=self.timeout))
            itens.extend(self._itens_da_busca(resposta.json().get("hits", []), inicio, fim))
        return itens

    @staticmethod
    def _itens_da_busca(hits, inicio, fim):
        itens = []
        for hit in hits:
            try:
                publicado = datetime.fromtimestamp(int(hit["created_at_i"]), timezone.utc)
                relevancia = max(0, int(hit.get("points") or 0))
            except (KeyError, TypeError, ValueError):
                continue
            titulo = BeautifulSoup(hit.get("title") or "", "html.parser").get_text(" ", strip=True)
            url = hit.get("url")
            if not (inicio <= publicado < fim) or not titulo or not url:
                continue
            itens.append(ItemColetado(
                titulo_original=titulo[:300], url_original=url,
                publicado_em=publicado, autor="", relevancia=relevancia,
                tipo="noticia", idioma_original="en",
            ))
        return itens
