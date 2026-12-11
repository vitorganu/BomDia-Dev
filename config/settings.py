import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env(nome, padrao=""):
    """Lê uma variável de ambiente. Valor vazio equivale a variável não definida."""
    valor = os.getenv(nome, "")
    return valor if valor.strip() else padrao


def env_bool(nome, padrao=False):
    return env(nome, str(padrao)).strip().lower() in {"1", "true", "yes", "sim", "on"}


def env_lista(nome, padrao=""):
    return [item.strip() for item in env(nome, padrao).split(",") if item.strip()]


# Em desenvolvimento, crie o arquivo .env a partir do .env.example (com DEBUG=true).
# Sem DEBUG=true, o projeto assume produção e exige configuração segura.
DEBUG = env_bool("DEBUG", False)
EM_TESTE = "pytest" in sys.modules
PRODUCAO = not DEBUG and not EM_TESTE

SECRET_KEY = env("SECRET_KEY")
if not SECRET_KEY:
    if PRODUCAO:
        raise ImproperlyConfigured(
            "SECRET_KEY não definida. Em desenvolvimento, copie .env.example para .env "
            "(com DEBUG=true). Em produção, defina SECRET_KEY nas variáveis de ambiente."
        )
    SECRET_KEY = "chave-local-apenas-desenvolvimento"

# --- Hosts e origens confiáveis ---
ALLOWED_HOSTS = env_lista("ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_lista("CSRF_TRUSTED_ORIGINS")
RENDER_EXTERNAL_HOSTNAME = env("RENDER_EXTERNAL_HOSTNAME")  # definida pela Render
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_EXTERNAL_HOSTNAME}")

# --- Segurança em produção ---
SECURE_REFERRER_POLICY = "same-origin"
if PRODUCAO:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
    SECURE_REDIRECT_EXEMPT = [r"^saude/$"]  # a verificação de saúde pode vir por HTTP
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    # Comece com 1 hora. Depois que tudo funcionar em HTTPS, aumente (por exemplo, 31536000).
    SECURE_HSTS_SECONDS = int(env("SECURE_HSTS_SECONDS", "3600"))

# --- Banco de dados ---


def _url_do_banco(valor):
    """Aceita a URL pura ou colada com aspas, espaços ou o comando `psql '...'` do painel do Neon."""
    achado = re.search(r"postgres(?:ql)?://[^\s'\"]+", valor or "")
    return achado.group(0) if achado else (valor or "").strip().strip("'\"")


DATABASE_URL = _url_do_banco(env("DATABASE_URL"))
if PRODUCAO and not DATABASE_URL.startswith(("postgres://", "postgresql://")):
    # Sem isso, o projeto cairia em silêncio para um SQLite vazio: o site abriria sem dados,
    # o login do /admin/ falharia e a coleta diria "no such table".
    raise ImproperlyConfigured(
        "DATABASE_URL ausente ou inválida. Em produção ela precisa começar com postgresql:// "
        "(copie a string de conexão do Neon, sem aspas e sem o comando psql)."
    )
DATABASE_SSL = env_bool("DATABASE_SSL", PRODUCAO)  # em produção, exige SSL por padrão

# --- E-mail ---
EMAIL_HOST = env("EMAIL_HOST")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
EMAIL_USE_SSL = env_bool("EMAIL_USE_SSL", False)  # porta 465; não combina com TLS
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True) and not EMAIL_USE_SSL
EMAIL_TIMEOUT = int(env("EMAIL_TIMEOUT", "20"))
EMAIL_BACKEND = (
    "django.core.mail.backends.smtp.EmailBackend"
    if EMAIL_HOST
    else "django.core.mail.backends.console.EmailBackend"
)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER or "nao-responder@localhost")
EMAIL_CONTATO = env("EMAIL_CONTATO")
ALERTA_EMAIL = env("ALERTA_EMAIL")

# --- Coleta e tradução ---
GOOGLE_APPLICATION_CREDENTIALS = env("GOOGLE_APPLICATION_CREDENTIALS")
GEMINI_API_KEY = env("GEMINI_API_KEY")
GEMINI_MODELO = env("GEMINI_MODELO")  # vazio usa o modelo padrão do código
TRADUCAO_PROVEDOR = env("TRADUCAO_PROVEDOR")  # "gemini", "google" ou vazio (escolhe sozinho)
if EM_TESTE:
    # Os testes nunca usam credenciais reais do seu .env.
    GOOGLE_APPLICATION_CREDENTIALS = GEMINI_API_KEY = GEMINI_MODELO = TRADUCAO_PROVEDOR = ""
LIMITE_DIARIO_NOTICIAS = int(env("LIMITE_DIARIO_NOTICIAS", "3"))
LIMITE_DIARIO_ARTIGOS = int(env("LIMITE_DIARIO_ARTIGOS", "10"))
NOTICIA_CORTE_RELATIVO = float(env("NOTICIA_CORTE_RELATIVO", "0.5"))
DIAS_PRIMEIRA_COLETA = int(env("DIAS_PRIMEIRA_COLETA", "7"))
LIMITE_CARACTERES_TRADUCAO_DIA = int(env("LIMITE_CARACTERES_TRADUCAO_DIA", "20000"))

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "conteudo",
    "coleta",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
if not DEBUG and not EM_TESTE:
    # WhiteNoise serve os arquivos estáticos em produção (depois do collectstatic).
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

ROOT_URLCONF = "config.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

if DATABASE_URL.startswith(("postgres://", "postgresql://")):
    banco = urlparse(DATABASE_URL)
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": unquote(banco.path.lstrip("/")),
            "USER": unquote(banco.username or ""),
            "PASSWORD": unquote(banco.password or ""),
            "HOST": banco.hostname or "",
            "PORT": banco.port or "",
            "CONN_MAX_AGE": 60,
            "OPTIONS": {"sslmode": "require"} if DATABASE_SSL else {},
        },
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        },
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG or EM_TESTE
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        ),
    },
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": env("LOG_LEVEL", "INFO")},
}
