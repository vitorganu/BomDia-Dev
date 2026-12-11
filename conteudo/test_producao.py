import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from django.core.management import call_command
from django.urls import reverse

from config import settings as configuracao
from conteudo.models import Categoria, PalavraChave

RAIZ = Path(__file__).resolve().parent.parent
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "categorias_iniciais.json"


def contagens_da_fixture():
    registros = json.loads(FIXTURE.read_text(encoding="utf-8"))
    categorias = sum(r["model"] == "conteudo.categoria" for r in registros)
    palavras = sum(r["model"] == "conteudo.palavrachave" for r in registros)
    return categorias, palavras


def ambiente_de_producao(**extras):
    """Ambiente de um processo novo, sem DEBUG, para testar a configuração de produção."""
    ambiente = dict(os.environ)
    ambiente.update({"DEBUG": "false", "SECRET_KEY": "chave-de-teste", "DATABASE_URL": "postgresql://usuario:senha@localhost:5432/banco"})
    ambiente.update(extras)
    return ambiente


def importar_configuracao(codigo, ambiente):
    return subprocess.run(
        [sys.executable, "-c", codigo], cwd=RAIZ, env=ambiente, capture_output=True, text=True
    )


# ---------- verificação de saúde ----------

def test_saude_responde_ok(client):
    resposta = client.get(reverse("saude"))
    assert resposta.status_code == 200
    assert resposta.content == b"ok"


# ---------- carregar_categorias ----------

@pytest.mark.django_db
def test_carregar_categorias_cria_tudo_e_e_idempotente():
    categorias, palavras = contagens_da_fixture()
    call_command("carregar_categorias", verbosity=0)
    call_command("carregar_categorias", verbosity=0)
    assert Categoria.objects.count() == categorias
    assert PalavraChave.objects.count() == palavras


@pytest.mark.django_db
def test_carregar_categorias_nao_sobrescreve_edicoes():
    call_command("carregar_categorias", verbosity=0)
    categoria = Categoria.objects.get(slug="ia")
    categoria.nome = "Inteligência Artificial"
    categoria.save()
    PalavraChave.objects.filter(palavra="ChatGPT").delete()
    call_command("carregar_categorias", verbosity=0)
    categoria.refresh_from_db()
    assert categoria.nome == "Inteligência Artificial"
    assert PalavraChave.objects.filter(palavra="ChatGPT").exists()


# ---------- leitura do ambiente ----------

def test_env_trata_valor_vazio_como_nao_definido(monkeypatch):
    monkeypatch.setenv("VARIAVEL_TESTE", "   ")
    assert configuracao.env("VARIAVEL_TESTE", "padrao") == "padrao"
    monkeypatch.setenv("VARIAVEL_TESTE", "valor")
    assert configuracao.env("VARIAVEL_TESTE", "padrao") == "valor"


@pytest.mark.parametrize("texto,esperado", [
    ("true", True), ("TRUE", True), ("1", True), ("false", False), ("", False),
])
def test_env_bool(monkeypatch, texto, esperado):
    monkeypatch.setenv("BOOL_TESTE", texto)
    assert configuracao.env_bool("BOOL_TESTE", False) is esperado


def test_env_lista(monkeypatch):
    monkeypatch.setenv("LISTA_TESTE", " a , b ,, c ")
    assert configuracao.env_lista("LISTA_TESTE") == ["a", "b", "c"]


# ---------- configuração de produção (processo separado) ----------

def test_producao_exige_secret_key():
    resultado = importar_configuracao("import config.settings", ambiente_de_producao(SECRET_KEY=""))
    assert resultado.returncode != 0
    assert "SECRET_KEY" in resultado.stderr


def test_producao_ativa_protecoes():
    codigo = (
        "import config.settings as s; "
        "print(s.DEBUG, s.SECURE_SSL_REDIRECT, s.SESSION_COOKIE_SECURE, "
        "s.CSRF_COOKIE_SECURE, s.DATABASE_SSL)"
    )
    resultado = importar_configuracao(codigo, ambiente_de_producao())
    assert resultado.returncode == 0, resultado.stderr
    assert resultado.stdout.split() == ["False", "True", "True", "True", "True"]


def test_desenvolvimento_nao_redireciona_para_https():
    codigo = "import config.settings as s; print(s.DEBUG, hasattr(s, 'SECURE_SSL_REDIRECT'))"
    resultado = importar_configuracao(codigo, ambiente_de_producao(DEBUG="true", SECRET_KEY=""))
    assert resultado.returncode == 0, resultado.stderr
    assert resultado.stdout.split() == ["True", "False"]


def test_producao_exige_url_de_postgres():
    resultado = importar_configuracao("import config.settings", ambiente_de_producao(DATABASE_URL=""))
    assert resultado.returncode != 0
    assert "DATABASE_URL" in resultado.stderr


@pytest.mark.parametrize("valor", [
    "postgresql://u:p@h.example/db?sslmode=require",
    '"postgresql://u:p@h.example/db?sslmode=require"',
    "'postgresql://u:p@h.example/db?sslmode=require'",
    "  postgresql://u:p@h.example/db?sslmode=require  ",
    "psql 'postgresql://u:p@h.example/db?sslmode=require'",
])
def test_producao_aceita_a_url_do_neon_colada_de_varios_jeitos(valor):
    codigo = ("import config.settings as s; d = s.DATABASES['default']; "
              "print(d['ENGINE'].rsplit('.', 1)[1], d['HOST'], d['NAME'])")
    resultado = importar_configuracao(codigo, ambiente_de_producao(DATABASE_URL=valor))
    assert resultado.returncode == 0, resultado.stderr
    assert resultado.stdout.split() == ["postgresql", "h.example", "db"]


@pytest.mark.parametrize("valor", ["sqlite:///db.sqlite3", "texto qualquer"])
def test_url_que_nao_e_de_postgres_e_recusada_em_producao(valor):
    resultado = importar_configuracao("import config.settings", ambiente_de_producao(DATABASE_URL=valor))
    assert resultado.returncode != 0
    assert "DATABASE_URL" in resultado.stderr
