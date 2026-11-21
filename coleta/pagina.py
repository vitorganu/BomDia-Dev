"""Resumo seguro de páginas externas (proteções SSRF e limites de leitura)."""
import ipaddress
import socket
from html import unescape
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

USER_AGENT = "BomDiaDev/1.0 (leitor de metadescrições; open source)"
TIMEOUT = (2, 4)
MAX_BYTES = 200 * 1024
MAX_REDIRECTS = 3
REDIRECTS = {301, 302, 303, 307, 308}


class PaginaInsegura(ValueError):
    """URL ou destino de rede recusado por segurança."""


def _validar_host(url):
    partes = urlparse(url)
    if (partes.scheme.lower() not in {"http", "https"} or not partes.hostname
            or partes.username or partes.password):
        raise PaginaInsegura("URL precisa usar HTTP ou HTTPS e conter host.")
    try:
        enderecos = {resultado[4][0] for resultado in socket.getaddrinfo(
            partes.hostname, partes.port or (443 if partes.scheme == "https" else 80),
            type=socket.SOCK_STREAM,
        )}
    except OSError as erro:
        raise PaginaInsegura(f"Não foi possível resolver o host: {erro}") from erro
    if not enderecos or any(not ipaddress.ip_address(endereco).is_global for endereco in enderecos):
        raise PaginaInsegura("Endereço privado, local, de loopback ou reservado foi recusado.")


def _extrair_descricao(html):
    sopa = BeautifulSoup(html, "html.parser")
    metas = sopa.find_all("meta")
    for alvo in ("og:description", "description"):
        for meta in metas:
            chave = (meta.get("property") or meta.get("name") or "").lower()
            if chave == alvo and meta.get("content"):
                # Algumas páginas escapam a descrição duas vezes (&amp;quot;): decodifica de novo.
                return " ".join(unescape(meta["content"]).split())[:300]
    return ""


def buscar_resumo(url, session=None):
    """Busca apenas metadados HTML públicos, seguindo até três redirecionamentos."""
    cliente = session or requests
    atual = url
    for redirecionamentos in range(MAX_REDIRECTS + 1):
        _validar_host(atual)
        resposta = cliente.get(atual, headers={"User-Agent": USER_AGENT, "Accept": "text/html"},
                               timeout=TIMEOUT, allow_redirects=False, stream=True)
        try:
            if resposta.status_code in REDIRECTS:
                if redirecionamentos == MAX_REDIRECTS:
                    raise PaginaInsegura("A página excedeu o limite de redirecionamentos.")
                destino = resposta.headers.get("Location")
                if not destino:
                    return ""
                atual = urljoin(atual, destino)
                continue
            resposta.raise_for_status()
            if "text/html" not in resposta.headers.get("Content-Type", "").lower():
                return ""
            partes = []
            tamanho = 0
            for bloco in resposta.iter_content(chunk_size=8192):
                if not bloco:
                    continue
                restante = MAX_BYTES - tamanho
                partes.append(bloco[:restante])
                tamanho += min(len(bloco), restante)
                if tamanho >= MAX_BYTES:
                    break
            return _extrair_descricao(b"".join(partes).decode(
                resposta.encoding or "utf-8", errors="replace"))
        finally:
            resposta.close()
    return ""
