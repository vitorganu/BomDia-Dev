from datetime import datetime, timezone

import pytest
import requests
from django.core import mail
from django.core.management import call_command
from django.test import override_settings

from coleta.coletores.base import ItemColetado
from coleta.servicos import processar_fonte
from conteudo.models import Fonte, ItemConteudo


@pytest.fixture(autouse=True)
def categorias(db):
    call_command("loaddata", "categorias_iniciais", verbosity=0)


class ColetorFalso:
    def __init__(self, itens):
        self.itens = itens

    def coletar(self, dias=1):
        return self.itens


def fonte_hn():
    return Fonte.objects.create(
        nome="Hacker News", url="https://news.ycombinator.com", tipo=Fonte.Tipo.API,
        idioma="en", ativa=True, termos_verificados=True,
    )


def noticias(quantidade):
    agora = datetime.now(timezone.utc)
    return [
        ItemColetado(f"Python novidade {n}", f"https://example.com/n{n}", agora,
                     resumo_original=f"Resumo {n}", relevancia=100 - n, tipo="noticia",
                     idioma_original="en")
        for n in range(quantidade)
    ]


def resumo_da_pagina(url):
    """Simula a descrição da página de origem (o Hacker News busca o resumo na página)."""
    return "Resumo " + url.rsplit("/", 1)[1]


def processar(itens):
    return processar_fonte("hackernews", coletor=ColetorFalso(itens), buscar_pagina=resumo_da_pagina)


@pytest.mark.django_db
def test_todos_os_itens_vao_numa_so_chamada_de_traducao(monkeypatch):
    fonte_hn()
    chamadas = []

    def traduz(textos, idioma):
        chamadas.append(list(textos))
        return [f"pt: {texto}" for texto in textos], True

    monkeypatch.setattr("coleta.servicos.traduzir", traduz)
    stats, _ = processar(noticias(3))
    assert len(chamadas) == 1 and len(chamadas[0]) == 6  # título e resumo de 3 itens
    assert stats["traduzidos"] == 3 and stats["salvos"] == 3
    item = ItemConteudo.objects.get(url_original="https://example.com/n0")
    assert item.titulo_pt == "pt: Python novidade 0" and item.resumo_pt == "pt: Resumo n0"
    assert item.publicado and item.traduzido


@pytest.mark.django_db
def test_com_provedor_configurado_a_falha_nao_salva_o_item(monkeypatch):
    fonte_hn()
    monkeypatch.setattr("coleta.servicos.provedor_ativo", lambda: "gemini")

    def indisponivel(textos, idioma):
        raise requests.HTTPError("503 Service Unavailable")

    monkeypatch.setattr("coleta.servicos.traduzir", indisponivel)
    stats, _ = processar(noticias(2))
    assert stats["falhas_traducao"] == 2 and stats["salvos"] == 0
    assert not ItemConteudo.objects.exists()


@pytest.mark.django_db
def test_a_proxima_coleta_tenta_de_novo_os_itens_que_falharam(monkeypatch):
    fonte_hn()
    monkeypatch.setattr("coleta.servicos.provedor_ativo", lambda: "gemini")
    monkeypatch.setattr("coleta.servicos.traduzir",
                        lambda textos, idioma: (_ for _ in ()).throw(requests.HTTPError("503")))
    processar(noticias(2))
    monkeypatch.setattr("coleta.servicos.traduzir",
                        lambda textos, idioma: ([f"pt: {t}" for t in textos], True))
    stats, _ = processar(noticias(2))
    assert stats["salvos"] == 2 and stats["falhas_traducao"] == 0
    assert ItemConteudo.objects.filter(publicado=True, traduzido=True).count() == 2


@pytest.mark.django_db
def test_sem_provedor_o_item_vira_rascunho_para_traduzir_no_painel(monkeypatch):
    fonte_hn()
    monkeypatch.setattr("coleta.servicos.provedor_ativo", lambda: None)
    monkeypatch.setattr("coleta.servicos.traduzir", lambda textos, idioma: (textos, False))
    stats, _ = processar(noticias(2))
    assert stats["sem_traducao"] == 2 and stats["falhas_traducao"] == 0 and stats["salvos"] == 2
    assert ItemConteudo.objects.filter(publicado=False).count() == 2


@pytest.mark.django_db
def test_resposta_invalida_no_lote_tenta_item_a_item(monkeypatch):
    fonte_hn()
    monkeypatch.setattr("coleta.servicos.provedor_ativo", lambda: "gemini")
    chamadas = []

    def traduz(textos, idioma):
        chamadas.append(len(textos))
        if len(textos) > 2:
            raise ValueError("quantidade errada")
        return [f"pt: {texto}" for texto in textos], True

    monkeypatch.setattr("coleta.servicos.traduzir", traduz)
    stats, _ = processar(noticias(2))
    assert chamadas == [4, 2, 2]  # o lote e depois cada item
    assert stats["traduzidos"] == 2 and stats["salvos"] == 2


@pytest.mark.django_db
def test_item_em_portugues_nao_chama_a_traducao(monkeypatch):
    Fonte.objects.create(nome="TabNews", url="https://www.tabnews.com.br", tipo=Fonte.Tipo.API,
                         idioma="pt-BR", ativa=True, termos_verificados=True)
    chamadas = []
    monkeypatch.setattr("coleta.servicos.traduzir", lambda *a: chamadas.append(a) or (a[0], False))
    item = ItemColetado("Python em português", "https://www.tabnews.com.br/u/a",
                        datetime.now(timezone.utc), resumo_original="Texto", relevancia=5,
                        tipo="artigo", idioma_original="pt-BR")
    stats, _ = processar_fonte("tabnews", coletor=type("C", (), {"coletar": lambda self: [item]})())
    assert chamadas == [] and stats["salvos"] == 1
    assert ItemConteudo.objects.get(url_original=item.url_original).titulo_pt == "Python em português"


def stats_com_falhas():
    return {"fonte": "hackernews", "buscados": 5, "filtrados": 4, "ja_existentes": 0,
            "escolhidos": 3, "traduzidos": 1, "sem_traducao": 0, "falhas_traducao": 2, "salvos": 1}


@pytest.mark.django_db
@override_settings(ALERTA_EMAIL="alerta@example.invalid", DEFAULT_FROM_EMAIL="bot@example.invalid")
def test_comando_avisa_quando_a_traducao_falha(monkeypatch):
    import coleta.management.commands.coletar as comando

    monkeypatch.setattr(comando, "coletar", lambda *args: ([(stats_com_falhas(), [])], []))
    call_command("coletar")
    assert len(mail.outbox) == 1
    assert "Tradução indisponível" in mail.outbox[0].subject
    assert "2 item(ns)" in mail.outbox[0].body


@pytest.mark.django_db
@override_settings(ALERTA_EMAIL="alerta@example.invalid", DEFAULT_FROM_EMAIL="bot@example.invalid")
def test_comando_nao_envia_aviso_no_dry_run(monkeypatch):
    import coleta.management.commands.coletar as comando

    monkeypatch.setattr(comando, "coletar", lambda *args: ([(stats_com_falhas(), [])], []))
    call_command("coletar", "--dry-run")
    assert mail.outbox == []
