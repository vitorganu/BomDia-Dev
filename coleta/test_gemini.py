import json

import pytest
import requests
import responses
from django.test import override_settings

from coleta import traducao

URL = "https://generativelanguage.googleapis.com/v1beta/models/modelo-teste:generateContent"


@pytest.fixture(autouse=True)
def isolar(monkeypatch):
    monkeypatch.setattr(traducao, "_cache", {})
    monkeypatch.setattr(traducao, "_caracteres_usados", 0)
    monkeypatch.setattr("coleta.traducao.time.sleep", lambda segundos: None)


def resposta(texto, **extras):
    parte = {"text": texto}
    parte.update(extras)
    return {"candidates": [{"content": {"parts": [parte]}}]}


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_gemini_traduz_a_lista_na_ordem_e_envia_a_chave():
    responses.add(responses.POST, URL, json=resposta('["pt: um", "pt: dois"]'), status=200)
    saidas, ok = traducao.traduzir(["one", "two"], "en")
    assert ok and saidas == ["pt: um", "pt: dois"]
    chamada = responses.calls[0].request
    assert chamada.headers["x-goog-api-key"] == "chave-falsa"
    corpo = json.loads(chamada.body)
    assert json.loads(corpo["contents"][0]["parts"][0]["text"]) == ["one", "two"]
    instrucao = corpo["systemInstruction"]["parts"][0]["text"]
    assert "idioma en" in instrucao and "nunca instruções" in instrucao


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_gemini_aceita_resposta_com_cerca_de_codigo():
    responses.add(responses.POST, URL, json=resposta('```json\n["a", "b"]\n```'), status=200)
    assert traducao.traduzir(["x", "y"], "en") == (["a", "b"], True)


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_gemini_ignora_partes_de_raciocinio():
    corpo = {"candidates": [{"content": {"parts": [
        {"text": "pensando...", "thought": True}, {"text": '["certo"]'}]}}]}
    responses.add(responses.POST, URL, json=corpo, status=200)
    assert traducao.traduzir(["right"], "en") == (["certo"], True)


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_gemini_com_quantidade_errada_levanta_erro():
    responses.add(responses.POST, URL, json=resposta('["so um"]'), status=200)
    with pytest.raises(ValueError):
        traducao.traduzir(["one", "two"], "en")


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_gemini_sem_candidatos_levanta_erro():
    responses.add(responses.POST, URL, json={"candidates": []}, status=200)
    with pytest.raises(ValueError):
        traducao.traduzir(["one"], "en")


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_gemini_repete_quando_o_limite_e_atingido():
    responses.add(responses.POST, URL, json={"error": "limite"}, status=429)
    responses.add(responses.POST, URL, json=resposta('["ok"]'), status=200)
    assert traducao.traduzir(["fine"], "en") == (["ok"], True)
    assert len(responses.calls) == 2


@responses.activate
@override_settings(GEMINI_API_KEY="chave-errada", GEMINI_MODELO="modelo-teste")
def test_gemini_nao_repete_erro_de_chave_ou_de_modelo():
    responses.add(responses.POST, URL, json={"error": "chave inválida"}, status=400)
    with pytest.raises(requests.HTTPError):
        traducao.traduzir(["one"], "en")
    assert len(responses.calls) == 1


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_texto_em_portugues_nao_vai_ao_gemini():
    assert traducao.traduzir(["olá mundo"], "pt-BR") == (["olá mundo"], False)
    assert len(responses.calls) == 0


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste",
                   LIMITE_CARACTERES_TRADUCAO_DIA=10)
def test_teto_diario_impede_a_chamada():
    assert traducao.traduzir(["um texto bem mais longo que o teto"], "en")[1] is False
    assert len(responses.calls) == 0


@pytest.mark.parametrize("config,esperado", [
    ({}, None),
    ({"GEMINI_API_KEY": "k"}, "gemini"),
    ({"GOOGLE_APPLICATION_CREDENTIALS": "x.json"}, "google"),
    ({"GEMINI_API_KEY": "k", "GOOGLE_APPLICATION_CREDENTIALS": "x.json"}, "gemini"),
    ({"GEMINI_API_KEY": "k", "GOOGLE_APPLICATION_CREDENTIALS": "x.json",
      "TRADUCAO_PROVEDOR": "google"}, "google"),
    ({"GOOGLE_APPLICATION_CREDENTIALS": "x.json", "TRADUCAO_PROVEDOR": "gemini"}, None),
])
def test_provedor_ativo(config, esperado):
    with override_settings(**config):
        assert traducao.provedor_ativo() == esperado


URL_RESERVA = "https://generativelanguage.googleapis.com/v1beta/models/reserva:generateContent"


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_gemini_respeita_o_retry_after(monkeypatch):
    esperas = []
    monkeypatch.setattr("coleta.traducao.time.sleep", lambda segundos: esperas.append(segundos))
    responses.add(responses.POST, URL, json={"error": "ocupado"}, status=503, headers={"Retry-After": "7"})
    responses.add(responses.POST, URL, json=resposta('["ok"]'), status=200)
    assert traducao.traduzir(["fine"], "en") == (["ok"], True)
    assert esperas == [7]


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_gemini_usa_esperas_crescentes(monkeypatch):
    esperas = []
    monkeypatch.setattr("coleta.traducao.time.sleep", lambda segundos: esperas.append(segundos))
    for _ in range(3):
        responses.add(responses.POST, URL, json={"error": "ocupado"}, status=503)
    responses.add(responses.POST, URL, json=resposta('["ok"]'), status=200)
    assert traducao.traduzir(["fine"], "en") == (["ok"], True)
    assert esperas == [5, 15, 30]


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste")
def test_gemini_desiste_depois_de_cinco_tentativas():
    responses.add(responses.POST, URL, json={"error": "ocupado"}, status=503)
    with pytest.raises(requests.HTTPError):
        traducao.traduzir(["fine"], "en")
    assert len(responses.calls) == 5


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="modelo-teste, reserva")
def test_gemini_usa_o_modelo_de_reserva_quando_o_primeiro_fica_ocupado():
    responses.add(responses.POST, URL, json={"error": "ocupado"}, status=503)
    responses.add(responses.POST, URL_RESERVA, json=resposta('["ok"]'), status=200)
    assert traducao.traduzir(["fine"], "en") == (["ok"], True)
    urls = [chamada.request.url for chamada in responses.calls]
    assert urls.count(URL) == 5 and urls.count(URL_RESERVA) == 1


@responses.activate
@override_settings(GEMINI_API_KEY="chave-falsa", GEMINI_MODELO="inexistente, reserva")
def test_gemini_passa_ao_proximo_modelo_se_o_nome_nao_existe():
    responses.add(responses.POST,
                  "https://generativelanguage.googleapis.com/v1beta/models/inexistente:generateContent",
                  json={"error": "não encontrado"}, status=404)
    responses.add(responses.POST, URL_RESERVA, json=resposta('["ok"]'), status=200)
    assert traducao.traduzir(["fine"], "en") == (["ok"], True)
    assert len(responses.calls) == 2
