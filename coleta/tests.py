from datetime import datetime, timedelta, timezone

import pytest
import responses
from django.core import mail
from django.core.management import call_command, CommandError
from django.test import override_settings

from coleta.coletores.base import ItemColetado
from coleta.coletores.tabnews import API_URL, ColetorTabNews, url_http_valida
from coleta.coletores.hackernews import BASE_URL as HN_URL, ColetorHackerNews, SEARCH_URL
from coleta.pagina import PaginaInsegura, _extrair_descricao, buscar_resumo
from coleta.filtros import categorias_encontradas
from coleta.selecao import selecionar
from coleta.servicos import processar_fonte, processar_tabnews, salvar_itens
from conteudo.models import Categoria, Fonte, ItemConteudo, PalavraChave


@pytest.fixture(autouse=True)
def palavras(db):
    call_command("loaddata", "categorias_iniciais", verbosity=0)


@pytest.mark.django_db
@responses.activate
def test_coletor_mapeia_campos_e_resumo():
    responses.add(responses.GET, API_URL, json=[{"title": "Machine learning com Python",
        "owner_username": "dev", "slug": "post", "status": "published",
        "parent_id": None, "published_at": "2026-11-12T10:00:00Z", "tabcoins": 12,
        "body": "# Machine learning\n\nResumo **curto**."}], status=200)
    item = ColetorTabNews().coletar()[0]
    assert item.autor == "dev" and item.relevancia == 12
    assert item.url_original == "https://www.tabnews.com.br/dev/post"
    assert item.resumo_original == "Machine learning Resumo curto."
    assert len(item.resumo_original) <= 300
    assert responses.calls[0].request.headers["User-Agent"].startswith("BomDiaDev/")


@pytest.mark.django_db
def test_filtro_palavra_inteira_acentos_e_regex():
    engenharia = Categoria.objects.get(slug="engenharia")
    categoria_java = Categoria.objects.create(nome="Linguagens", slug="linguagens", ordem=99)
    for p, categoria in (("java", categoria_java), ("C++", engenharia),
                         ("Node.js", engenharia), ("CI/CD", engenharia),
                         ("inteligência artificial", engenharia)):
        PalavraChave.objects.get_or_create(palavra=p, defaults={"categoria": categoria})
    assert engenharia in categorias_encontradas("C++ node.JS CI/CD INTELIGENCIA ARTIFICIAL")
    assert categoria_java not in categorias_encontradas("javascript")
    assert categorias_encontradas("C plus plus; node js; cicd") == []


def _item(pontos):
    return ItemColetado(f"Item {pontos}", f"https://example.invalid/{pontos}",
                        datetime(2026, 11, 12, tzinfo=timezone.utc), relevancia=pontos)


@override_settings(LIMITE_DIARIO_NOTICIAS=3, NOTICIA_CORTE_RELATIVO=0.5)
def test_selecao_noticias_uma_duas_tres():
    assert len(selecionar([_item(100), _item(40)], "noticia")) == 1
    assert len(selecionar([_item(100), _item(60), _item(20)], "noticia")) == 2
    assert len(selecionar([_item(100), _item(60), _item(50), _item(1)], "noticia")) == 3


@pytest.mark.django_db
def test_salvar_preserva_item_despublicado():
    fonte = Fonte.objects.create(nome="Fonte teste", url="https://example.invalid",
        tipo=Fonte.Tipo.API, termos_verificados=True)
    anterior = _item(90)
    categoria = Categoria.objects.get(slug="ia")
    item = ItemConteudo.objects.create(tipo="artigo", titulo_original="Original",
        url_original=anterior.url_original, publicado_em=anterior.publicado_em,
        fonte=fonte, relevancia=2, publicado=False)
    salvar_itens([(anterior, [categoria])], fonte)
    item.refresh_from_db()
    assert item.publicado is False and item.relevancia == 90
    assert item.titulo_original == "Original"


def test_rejeita_esquema_invalido():
    assert not url_http_valida("javascript:alert(1)")
    assert not url_http_valida("ftp://example.invalid")
    assert url_http_valida("https://example.invalid")


def _dado(slug):
    return {"title": f"Python {slug}", "owner_username": "dev", "slug": slug,
            "status": "published", "parent_id": None, "tabcoins": 5,
            "published_at": "2026-11-12T10:00:00Z", "body": "Texto"}


@responses.activate
def test_coletor_respeita_limite_de_paginas(monkeypatch):
    monkeypatch.setattr("coleta.coletores.tabnews.time.sleep", lambda segundos: None)
    for _ in range(3):
        responses.add(responses.GET, API_URL, json=[_dado("a"), _dado("b")], status=200)
    ColetorTabNews(per_page=2, max_paginas=2).coletar()
    assert len(responses.calls) == 2


@pytest.mark.django_db
@override_settings(LIMITE_DIARIO_ARTIGOS=2)
def test_processar_ignora_itens_ja_salvos():
    fonte = Fonte.objects.create(nome="TabNews", url="https://www.tabnews.com.br",
        tipo=Fonte.Tipo.API, idioma="pt-BR", ativa=True, termos_verificados=True)
    data = datetime(2026, 11, 12, tzinfo=timezone.utc)
    antigo = ItemColetado("Python antigo", "https://www.tabnews.com.br/a/antigo", data, relevancia=500)
    novo = ItemColetado("Python novo", "https://www.tabnews.com.br/a/novo", data, relevancia=10)
    ItemConteudo.objects.create(tipo="artigo", titulo_original=antigo.titulo_original,
        url_original=antigo.url_original, publicado_em=data, fonte=fonte, relevancia=500)

    class ColetorFalso:
        def coletar(self):
            return [antigo, novo]

    resultado = processar_tabnews(coletor=ColetorFalso())
    assert [item.url_original for item, _ in resultado["itens"]] == [novo.url_original]
    assert ItemConteudo.objects.filter(url_original=novo.url_original).exists()


@responses.activate
def test_hackernews_consulta_story_url_e_descarta_nao_story():
    responses.add(responses.GET, f"{HN_URL}/topstories.json", json=[1, 2], status=200)
    responses.add(responses.GET, f"{HN_URL}/item/1.json", json={
        "type": "story", "title": "Python release", "url": "https://example.com/",
        "time": int(datetime.now(timezone.utc).timestamp()), "score": 80,
    }, status=200)
    responses.add(responses.GET, f"{HN_URL}/item/2.json", json={"type": "comment"}, status=200)
    itens = ColetorHackerNews().coletar()
    assert len(itens) == 1
    assert itens[0].tipo == "noticia" and itens[0].autor == ""
    assert itens[0].relevancia == 80


@responses.activate
def test_hackernews_historico_faz_uma_consulta_por_dia():
    for _ in range(7):
        responses.add(responses.GET, SEARCH_URL, json={"hits": []}, status=200)
    assert ColetorHackerNews().coletar(dias=30) == []
    assert len(responses.calls) == 7  # 30 dias pedidos, teto de 7
    assert all("hitsPerPage=40" in chamada.request.url for chamada in responses.calls)


@responses.activate
def test_hackernews_historico_converte_hits():
    agora = int(datetime.now(timezone.utc).timestamp())
    hit = {"created_at_i": agora - 2, "points": 120, "title": "Python 4 &amp; mais",
           "url": "https://example.com/py"}
    responses.add(responses.GET, SEARCH_URL, json={"hits": [hit]}, status=200)
    responses.add(responses.GET, SEARCH_URL, json={"hits": []}, status=200)
    itens = ColetorHackerNews().coletar(dias=2)
    assert [(i.titulo_original, i.relevancia, i.tipo) for i in itens] == [
        ("Python 4 & mais", 120, "noticia")]


@pytest.mark.django_db
def test_hackernews_item_novo_supera_item_antigo_na_selecao():
    fonte = Fonte.objects.create(nome="Hacker News", url="https://news.ycombinator.com",
        tipo=Fonte.Tipo.API, idioma="en", ativa=True, termos_verificados=True)
    data = datetime.now(timezone.utc)
    velho = _item(1000)
    velho.tipo = "noticia"
    velho.titulo_original = "Python antigo"
    novo = _item(10)
    novo.tipo = "noticia"
    novo.titulo_original = "Python novo"
    ItemConteudo.objects.create(tipo="noticia", titulo_original=velho.titulo_original,
        url_original=velho.url_original, publicado_em=data, fonte=fonte, relevancia=1000)

    class ColetorFalso:
        def coletar(self, dias=1):
            return [velho, novo]

    _stats, escolhidos = processar_fonte("hackernews", coletor=ColetorFalso(),
                                         buscar_pagina=lambda url: "")
    assert [item.url_original for item, _cats in escolhidos] == [novo.url_original]


def _dns_publico(monkeypatch):
    monkeypatch.setattr("coleta.pagina.socket.getaddrinfo", lambda *a, **k: [
        (None, None, None, None, ("93.184.216.34", 80)),
    ])


def test_pagina_recusa_endereco_privado():
    with pytest.raises(PaginaInsegura):
        buscar_resumo("http://127.0.0.1/secret")


@responses.activate
def test_pagina_recusa_redirecionamento_para_privado(monkeypatch):
    from coleta import pagina

    validar_original = pagina._validar_host
    def validar(url):
        if "127.0.0.1" in url:
            raise PaginaInsegura("loopback")
        validar_original(url)
    monkeypatch.setattr(pagina, "_validar_host", validar)
    _dns_publico(monkeypatch)
    responses.add(responses.GET, "https://example.com/start", status=302,
                  headers={"Location": "http://127.0.0.1/private"})
    with pytest.raises(PaginaInsegura):
        buscar_resumo("https://example.com/start")
    assert len(responses.calls) == 1


@responses.activate
def test_pagina_limita_leitura_a_200kb(monkeypatch):
    _dns_publico(monkeypatch)
    class Resposta:
        status_code = 200
        headers = {"Content-Type": "text/html; charset=utf-8"}
        encoding = "utf-8"
        def __init__(self):
            self.lidos = 0
        def iter_content(self, chunk_size):
            corpo = b'<meta name="description" content="resumo">' + b"x" * 300_000
            for inicio in range(0, len(corpo), chunk_size):
                bloco = corpo[inicio:inicio + chunk_size]
                self.lidos += len(bloco)
                yield bloco
        def raise_for_status(self):
            pass
        def close(self):
            pass

    resposta = Resposta()
    class SessaoFalsa:
        def get(self, url, **kwargs):
            assert kwargs["stream"] is True
            assert kwargs["headers"]["User-Agent"].startswith("BomDiaDev/")
            return resposta
    assert buscar_resumo("https://example.com/page", session=SessaoFalsa()) == "resumo"
    assert resposta.lidos <= 200 * 1024


@responses.activate
def test_pagina_ignora_conteudo_que_nao_e_html(monkeypatch):
    _dns_publico(monkeypatch)
    responses.add(responses.GET, "https://example.com/data", body="<meta name='description' content='no'>",
                  content_type="application/json")
    assert buscar_resumo("https://example.com/data") == ""


def test_traducao_v2_formato_text_e_teto(monkeypatch):
    from google.cloud import translate_v2
    from coleta import traducao

    chamadas = []

    class ClienteFalso:
        def translate(self, textos, **kwargs):
            chamadas.append(kwargs)
            return [{"translatedText": f"pt:{texto}"} for texto in textos]

    monkeypatch.setattr(translate_v2, "Client", ClienteFalso)
    monkeypatch.setattr(traducao, "_caracteres_usados", 0)
    monkeypatch.setattr(traducao, "_cache", {})
    with override_settings(GOOGLE_APPLICATION_CREDENTIALS="fake.json",
                           LIMITE_CARACTERES_TRADUCAO_DIA=50):
        saidas, ok = traducao.traduzir(["title", "summary"], "en")
        assert ok and saidas == ["pt:title", "pt:summary"]
        assert chamadas[0]["format_"] == "text" and chamadas[0]["model"] == "nmt"
        _saidas, ok = traducao.traduzir(["more than fifty chars" * 3], "en")
        assert not ok


@pytest.mark.django_db
def test_dry_run_nao_cria_fonte():
    from coleta.servicos import _fonte
    _fonte("Hacker News", "https://news.ycombinator.com", "en", True)
    assert not Fonte.objects.filter(nome="Hacker News").exists()


def test_coletar_continua_apos_falha_de_uma_fonte(monkeypatch):
    import coleta.servicos as servicos

    def processar(nome, **kwargs):
        if nome == "hackernews":
            raise ValueError("API fora do ar")
        return ({"fonte": nome, "buscados": 1}, [])

    monkeypatch.setattr(servicos, "processar_fonte", processar)
    resultados, erros = servicos.coletar("todas", dry_run=True)
    assert [r[0]["fonte"] for r in resultados] == ["hackernews", "tabnews"]
    assert erros == ["hackernews"]


def test_todas_nao_inclui_devto(monkeypatch):
    import coleta.servicos as servicos

    chamadas = []
    monkeypatch.setattr(servicos, "processar_fonte",
                        lambda nome, **kwargs: (chamadas.append(nome), ({"fonte": nome}, []))[1])
    _resultados, erros = servicos.coletar("todas", dry_run=True)
    assert chamadas == ["hackernews", "tabnews"]
    assert erros == []


def test_traducao_sem_credenciais_nao_traduz(monkeypatch):
    from coleta import traducao

    monkeypatch.setattr(traducao, "_cache", {})
    monkeypatch.setattr(traducao, "_caracteres_usados", 0)
    with override_settings(GOOGLE_APPLICATION_CREDENTIALS=""):
        saidas, ok = traducao.traduzir(["title", "summary"], "en")
    assert saidas == ["title", "summary"]
    assert ok is False


def _stats_fonte(nome="Hacker News", **alteracoes):
    stats = {"fonte": nome, "buscados": 3, "filtrados": 2, "ja_existentes": 1,
             "escolhidos": 1, "traduzidos": 1, "sem_traducao": 0, "salvos": 1}
    stats.update(alteracoes)
    return stats


@pytest.mark.django_db
@override_settings(ALERTA_EMAIL="alerta@example.invalid", DEFAULT_FROM_EMAIL="bot@example.invalid")
def test_comando_envia_email_com_fonte_quando_falha(monkeypatch):
    import coleta.management.commands.coletar as comando

    resultados = [(_stats_fonte(erro="HTTP 503"), []), (_stats_fonte("TabNews"), [])]
    monkeypatch.setattr(comando, "coletar", lambda *args: (resultados, ["hackernews"]))
    with pytest.raises(CommandError):
        call_command("coletar")
    assert len(mail.outbox) == 1
    assert "Hacker News" in mail.outbox[0].body
    assert "HTTP 503" in mail.outbox[0].body
    assert "TabNews: buscados=3" in mail.outbox[0].body
    assert "Data e hora:" in mail.outbox[0].body


@pytest.mark.django_db
@override_settings(ALERTA_EMAIL="alerta@example.invalid", DEFAULT_FROM_EMAIL="bot@example.invalid")
def test_comando_envia_email_se_quebrar_por_inteiro(monkeypatch):
    import coleta.management.commands.coletar as comando

    def quebra(*args):
        raise RuntimeError("erro inesperado")

    monkeypatch.setattr(comando, "coletar", quebra)
    with pytest.raises(CommandError, match="Falha na coleta: erro inesperado"):
        call_command("coletar")
    assert len(mail.outbox) == 1
    assert "Falha geral: RuntimeError: erro inesperado" in mail.outbox[0].body


@pytest.mark.django_db
@override_settings(ALERTA_EMAIL="alerta@example.invalid", DEFAULT_FROM_EMAIL="bot@example.invalid")
def test_comando_nao_envia_email_quando_tudo_da_certo(monkeypatch):
    import coleta.management.commands.coletar as comando

    monkeypatch.setattr(comando, "coletar", lambda *args: ( [(_stats_fonte(), [])], []))
    call_command("coletar")
    assert mail.outbox == []


@pytest.mark.django_db
@override_settings(ALERTA_EMAIL="alerta@example.invalid", DEFAULT_FROM_EMAIL="bot@example.invalid")
def test_comando_avisa_separadamente_sobre_rascunhos(monkeypatch):
    import coleta.management.commands.coletar as comando

    resultados = [(_stats_fonte(sem_traducao=2), [])]
    monkeypatch.setattr(comando, "coletar", lambda *args: (resultados, []))
    call_command("coletar")
    assert len(mail.outbox) == 1
    assert "2 item(ns)" in mail.outbox[0].body
    assert "painel de administração" in mail.outbox[0].body


@pytest.mark.django_db
@override_settings(ALERTA_EMAIL="", DEFAULT_FROM_EMAIL="bot@example.invalid")
def test_sem_alerta_email_comando_mantem_falha_original(monkeypatch, caplog):
    import coleta.management.commands.coletar as comando

    monkeypatch.setattr(comando, "coletar", lambda *args: ([(_stats_fonte(erro="offline"), [])], ["hn"]))
    with pytest.raises(CommandError, match="Falha nas fontes: hn"):
        call_command("coletar")
    assert "ALERTA_EMAIL não configurado" in caplog.text
    assert mail.outbox == []


@pytest.mark.django_db
@override_settings(ALERTA_EMAIL="alerta@example.invalid", DEFAULT_FROM_EMAIL="bot@example.invalid")
def test_falha_no_envio_nao_esconde_erro_da_coleta(monkeypatch):
    import coleta.management.commands.coletar as comando

    monkeypatch.setattr(comando, "coletar", lambda *args: ([(_stats_fonte(erro="API caiu"), [])], ["hn"]))
    monkeypatch.setattr(comando, "send_mail", lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("SMTP indisponível")))
    with pytest.raises(CommandError, match="Falha nas fontes: hn"):
        call_command("coletar")


@pytest.mark.django_db
@override_settings(ALERTA_EMAIL="alerta@example.invalid", DEFAULT_FROM_EMAIL="bot@example.invalid")
def test_comando_dry_run_nao_envia_email_nem_cria_fonte(monkeypatch):
    import coleta.servicos as servicos

    monkeypatch.setattr(servicos, "processar_fonte", lambda nome, **kwargs: (_stats_fonte(nome), []))
    call_command("coletar", dry_run=True)
    assert mail.outbox == []
    assert not Fonte.objects.exists()


@responses.activate
def test_hackernews_repete_falhas_transitorias_de_api(monkeypatch):
    import requests
    from coleta.coletores import hackernews

    monkeypatch.setattr(hackernews.time_module, "sleep", lambda _segundos: None)
    responses.add(responses.GET, f"{HN_URL}/topstories.json", body=requests.ConnectionError("rede"))
    responses.add(responses.GET, f"{HN_URL}/topstories.json", status=503)
    responses.add(responses.GET, f"{HN_URL}/topstories.json", json=[], status=200)
    assert ColetorHackerNews()._get_json("topstories") == []
    assert len(responses.calls) == 3


@responses.activate
def test_tabnews_repete_429_sem_exceder_limite_de_requisicao(monkeypatch):
    from coleta.coletores import tabnews

    monkeypatch.setattr(tabnews.time, "sleep", lambda _segundos: None)
    responses.add(responses.GET, API_URL, status=429)
    responses.add(responses.GET, API_URL, json=[], status=200)
    assert ColetorTabNews()._pagina(1) == []
    assert len(responses.calls) == 2


# ---------- limite diário, janela de 24 h e política de tradução ----------

class _Coletor:
    def __init__(self, itens):
        self.itens = itens

    def coletar(self, dias=1):
        return self.itens


def _fonte_hn():
    return Fonte.objects.create(nome="Hacker News", url="https://news.ycombinator.com",
        tipo=Fonte.Tipo.API, idioma="en", ativa=True, termos_verificados=True)


def _noticia(titulo, pontos, publicado_em):
    return ItemColetado(titulo, f"https://example.com/{titulo.replace(' ', '-')}", publicado_em,
                        relevancia=pontos, tipo="noticia", idioma_original="en")


@pytest.mark.django_db
@override_settings(LIMITE_DIARIO_NOTICIAS=2)
def test_limite_diario_considera_o_que_ja_foi_coletado_hoje():
    fonte = _fonte_hn()
    agora = datetime.now(timezone.utc)
    for n in range(2):
        ItemConteudo.objects.create(tipo="noticia", titulo_original=f"Python ja {n}",
            url_original=f"https://example.com/ja-{n}", publicado_em=agora, fonte=fonte)
    _stats, escolhidos = processar_fonte("hackernews", dry_run=True,
        coletor=_Coletor([_noticia("Python extra", 99, agora)]), buscar_pagina=lambda url: "")
    assert escolhidos == []


@pytest.mark.django_db
@override_settings(LIMITE_DIARIO_NOTICIAS=3)
def test_modo_diario_escolhe_uma_vez_mesmo_cruzando_a_meia_noite():
    _fonte_hn()
    agora = datetime.now(timezone.utc)
    itens = [_noticia(f"Python {n}", 100 - n, agora - timedelta(hours=horas))
             for n, horas in enumerate([1, 5, 9, 13, 17, 21])]
    _stats, escolhidos = processar_fonte("hackernews", dry_run=True,
        coletor=_Coletor(itens), buscar_pagina=lambda url: "")
    assert len(escolhidos) == 3


@pytest.mark.django_db
def test_item_sem_traducao_vira_rascunho(monkeypatch):
    _fonte_hn()
    monkeypatch.setattr("coleta.servicos.traduzir", lambda textos, idioma: (textos, False))
    stats, _ = processar_fonte("hackernews", buscar_pagina=lambda url: "",
        coletor=_Coletor([_noticia("Python sem traducao", 50, datetime.now(timezone.utc))]))
    item = ItemConteudo.objects.get(titulo_original="Python sem traducao")
    assert item.publicado is False and item.traduzido is False
    assert stats["sem_traducao"] == 1


@pytest.mark.django_db
def test_falha_na_traducao_nao_perde_a_coleta(monkeypatch):
    _fonte_hn()

    def quebra(textos, idioma):
        raise RuntimeError("API fora do ar")

    monkeypatch.setattr("coleta.servicos.traduzir", quebra)
    stats, _ = processar_fonte("hackernews", buscar_pagina=lambda url: "",
        coletor=_Coletor([_noticia("Python com falha", 50, datetime.now(timezone.utc))]))
    assert stats["salvos"] == 1 and stats["sem_traducao"] == 1
    assert ItemConteudo.objects.get(titulo_original="Python com falha").publicado is False


@pytest.mark.django_db
def test_item_traduzido_fica_publicado(monkeypatch):
    _fonte_hn()
    monkeypatch.setattr("coleta.servicos.traduzir",
                        lambda textos, idioma: ([f"pt:{texto}" for texto in textos], True))
    processar_fonte("hackernews", buscar_pagina=lambda url: "",
        coletor=_Coletor([_noticia("Python traduzido", 50, datetime.now(timezone.utc))]))
    item = ItemConteudo.objects.get(titulo_original="Python traduzido")
    assert item.publicado and item.traduzido and item.titulo_pt == "pt:Python traduzido"


# ---------- resumo do TabNews (a lista da API não traz o texto) ----------

@responses.activate
def test_tabnews_completar_busca_o_corpo_do_conteudo():
    corpo = ("# Título\n\nTexto **forte** com [link](https://x.y) e ![img](https://i.png)\n\n"
             "```py\ncodigo()\n```")
    responses.add(responses.GET, "https://www.tabnews.com.br/api/v1/contents/autor/slug-1",
                  json={"body": corpo}, status=200)
    item = ItemColetado("Python", "https://www.tabnews.com.br/autor/slug-1",
                        datetime(2026, 11, 12, tzinfo=timezone.utc), tipo="artigo")
    ColetorTabNews().completar(item)
    assert item.resumo_original == "Título Texto forte com link e"


@pytest.mark.django_db
@override_settings(LIMITE_DIARIO_ARTIGOS=1)
def test_tabnews_busca_o_resumo_so_dos_itens_escolhidos():
    Fonte.objects.create(nome="TabNews", url="https://www.tabnews.com.br", tipo=Fonte.Tipo.API,
                         idioma="pt-BR", ativa=True, termos_verificados=True)
    data = datetime(2026, 11, 12, tzinfo=timezone.utc)
    a = ItemColetado("Python A", "https://www.tabnews.com.br/u/a", data, relevancia=50,
                     tipo="artigo", idioma_original="pt-BR")
    b = ItemColetado("Python B", "https://www.tabnews.com.br/u/b", data, relevancia=10,
                     tipo="artigo", idioma_original="pt-BR")
    chamados = []

    class Coletor:
        def coletar(self):
            return [a, b]

        def completar(self, item):
            chamados.append(item.url_original)
            item.resumo_original = "Resumo completo"

    processar_fonte("tabnews", coletor=Coletor())
    assert chamados == [a.url_original]
    assert ItemConteudo.objects.get(url_original=a.url_original).resumo_pt == "Resumo completo"


@pytest.mark.django_db
def test_falha_ao_buscar_o_resumo_nao_perde_o_item():
    import requests

    Fonte.objects.create(nome="TabNews", url="https://www.tabnews.com.br", tipo=Fonte.Tipo.API,
                         idioma="pt-BR", ativa=True, termos_verificados=True)
    item = ItemColetado("Python C", "https://www.tabnews.com.br/u/c",
                        datetime(2026, 11, 12, tzinfo=timezone.utc), relevancia=5,
                        tipo="artigo", idioma_original="pt-BR")

    class Coletor:
        def coletar(self):
            return [item]

        def completar(self, item):
            raise requests.RequestException("fora do ar")

    stats, _ = processar_fonte("tabnews", coletor=Coletor())
    assert stats["salvos"] == 1
    assert ItemConteudo.objects.get(url_original=item.url_original).resumo_pt == ""


def test_descricao_com_entidades_duplas_e_decodificada():
    html = ('<html><head><meta property="og:description" '
            'content="This fixes &amp;quot;Buffer overflow&amp;quot; &amp;amp; mais"></head></html>')
    assert _extrair_descricao(html) == 'This fixes "Buffer overflow" & mais'
