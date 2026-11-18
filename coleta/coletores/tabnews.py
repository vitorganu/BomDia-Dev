"""Cliente somente leitura para a API pública do TabNews."""
import re
import time
from datetime import datetime, timezone
from urllib.parse import quote, urlparse

import requests
from requests.exceptions import ConnectionError, HTTPError, Timeout
from bs4 import BeautifulSoup
from django.utils.dateparse import parse_datetime

from coleta.coletores.base import ColetorBase, ItemColetado

API_URL = "https://www.tabnews.com.br/api/v1/contents"
USER_AGENT = "BomDiaDev/1.0 (coletor open source)"
TENTATIVAS_REDE = 2


def url_http_valida(url):
    try:
        partes = urlparse(url)
        return (partes.scheme.lower() in {"http", "https"} and bool(partes.netloc)
                and not partes.username and not partes.password)
    except (TypeError, ValueError):
        return False


def _resumo(texto):
    texto = re.sub(r"```.*?```", " ", texto or "", flags=re.S)  # blocos de código
    texto = re.sub(r"!\[[^]]*\]\([^)]*\)", " ", texto)  # imagens
    texto = BeautifulSoup(texto, "html.parser").get_text(" ", strip=True)
    texto = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", texto)  # links: fica só o texto
    texto = re.sub(r"https?://\S+", " ", texto)
    texto = re.sub(r"[`*_>#~|]", "", texto)
    return " ".join(texto.split())[:300]


class ColetorTabNews(ColetorBase):
    nome_fonte = "TabNews"

    def __init__(self, session=None, timeout=(5, 20), per_page=100, max_paginas=3):
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
        self.timeout = timeout
        self.per_page = per_page
        self.max_paginas = max_paginas
        self.ultima_requisicao = None

    def _esperar(self):
        """No máximo 1 requisição por segundo."""
        if self.ultima_requisicao is not None:
            espera = 1 - (time.monotonic() - self.ultima_requisicao)
            if espera > 0:
                time.sleep(espera)
        self.ultima_requisicao = time.monotonic()

    def _get_api(self, url, **kwargs):
        """Limita cada tentativa a uma requisição por segundo e repete falhas transitórias."""
        for tentativa in range(TENTATIVAS_REDE + 1):
            self._esperar()
            try:
                resposta = self.session.get(url, **kwargs)
                resposta.raise_for_status()
                return resposta
            except (ConnectionError, Timeout, HTTPError) as erro:
                status = getattr(getattr(erro, "response", None), "status_code", None)
                transitoria = (not isinstance(erro, HTTPError) or status == 429
                               or (status is not None and status >= 500))
                if not transitoria or tentativa >= TENTATIVAS_REDE:
                    raise
                time.sleep(0.5 * (2 ** tentativa))

    def completar(self, item):
        """Preenche o resumo de um item escolhido.

        A lista da API não traz o texto das publicações, então o conteúdo completo é
        buscado só dos itens que vão ser publicados.
        """
        partes = [parte for parte in urlparse(item.url_original).path.split("/") if parte]
        if len(partes) != 2:
            return
        resposta = self._get_api(
            f"{API_URL}/{quote(partes[0], safe='')}/{quote(partes[1], safe='')}",
            timeout=self.timeout,
        )
        dado = resposta.json()
        if isinstance(dado, dict):
            item.resumo_original = _resumo(dado.get("body", ""))

    def _pagina(self, numero):
        resposta = self._get_api(API_URL, params={
            "page": numero, "per_page": self.per_page, "strategy": "relevant",
        }, timeout=self.timeout)
        dados = resposta.json()
        if not isinstance(dados, list):
            raise ValueError("A API do TabNews retornou um formato inesperado.")
        return dados

    def coletar(self):
        itens = []
        pagina = 1
        while pagina <= self.max_paginas:
            dados = self._pagina(pagina)
            for dado in dados:
                if dado.get("status") not in (None, "published") or dado.get("parent_id"):
                    continue
                autor = dado.get("owner_username") or ""
                slug = dado.get("slug") or ""
                url = f"https://www.tabnews.com.br/{autor}/{slug}"
                titulo = (dado.get("title") or "").strip()
                if not titulo or not autor or not slug or not url_http_valida(url):
                    continue
                data = parse_datetime(dado.get("published_at") or dado.get("created_at") or "")
                if data is None:
                    data = datetime.now(timezone.utc)
                try:
                    relevancia = max(0, int(dado.get("tabcoins") or 0))
                except (TypeError, ValueError):
                    relevancia = 0
                itens.append(ItemColetado(
                    titulo_original=titulo[:300], autor=autor[:160], publicado_em=data,
                    url_original=url[:1000], relevancia=relevancia,
                    resumo_original=_resumo(dado.get("body", "")),
                    tipo="artigo", idioma_original="pt-BR",
                ))
            if len(dados) < self.per_page:
                break
            pagina += 1
        return itens
