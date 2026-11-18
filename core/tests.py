"""
Testes de acessibilidade (Etapa 3) — Antigravity
Verifica: lang="pt-BR", exatamente um h1, link "Pular para o conteúdo",
nav com aria-label em todas as páginas, e retorno 404 correto.
"""
import re

import pytest
from django.test import Client
from django.urls import reverse

PAGINAS_PUBLICAS = [
    "home",
    "noticias",
    "artigos",
    "fale_conosco",
    "termos",
    "privacidade",
]


@pytest.fixture
def html_pagina(client, db):
    """Devolve uma função que busca o HTML de uma página pelo nome de rota."""

    def _get(nome):
        return client.get(reverse(nome)).content.decode("utf-8")

    return _get


@pytest.mark.parametrize("nome", PAGINAS_PUBLICAS)
def test_pagina_tem_lang_pt_br(html_pagina, nome):
    """Todas as páginas devem ter o atributo lang="pt-BR" no elemento html."""
    assert 'lang="pt-BR"' in html_pagina(nome), (
        f"Página '{nome}' não contém lang=\"pt-BR\""
    )


@pytest.mark.parametrize("nome", PAGINAS_PUBLICAS)
def test_pagina_tem_exatamente_um_h1(html_pagina, nome):
    """Cada página deve ter exatamente um elemento h1 (hierarquia de títulos)."""
    conteudo = html_pagina(nome)
    ocorrencias = len(re.findall(r"<h1\b", conteudo, re.IGNORECASE))
    assert ocorrencias == 1, (
        f"Página '{nome}' tem {ocorrencias} elemento(s) h1 (esperado: 1)"
    )


@pytest.mark.parametrize("nome", PAGINAS_PUBLICAS)
def test_pagina_tem_link_pular_conteudo(html_pagina, nome):
    """Todas as páginas devem ter o link de acessibilidade 'Pular para o conteúdo'."""
    assert "Pular para o conteúdo" in html_pagina(nome), (
        f"Página '{nome}' não contém link 'Pular para o conteúdo'"
    )


@pytest.mark.parametrize("nome", PAGINAS_PUBLICAS)
def test_todo_nav_tem_aria_label(html_pagina, nome):
    """Todo elemento <nav> deve ter um aria-label (exigência WCAG 2.1 AA)."""
    conteudo = html_pagina(nome)
    navs = re.findall(r"<nav\b[^>]*>", conteudo, re.IGNORECASE)
    for nav in navs:
        assert "aria-label" in nav, (
            f"Página '{nome}' tem um <nav> sem aria-label: {nav!r}"
        )


def test_pagina_404_retorna_404_com_texto():
    """Uma URL inexistente deve retornar status 404 com texto indicativo."""
    cliente = Client(raise_request_exception=False)
    resposta = cliente.get("/caminho-que-absolutamente-nao-existe-etapa3/")
    assert resposta.status_code == 404
    texto = resposta.content.decode("utf-8").lower()
    # O template 404.html contém "não encontrada" (ou "404")
    assert "não encontrada" in texto or "404" in texto, (
        "Página 404 não contém texto indicativo de erro"
    )
