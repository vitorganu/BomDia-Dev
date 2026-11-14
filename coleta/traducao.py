"""Tradução de títulos e resumos via Cloud Translation Basic v2/NMT."""
import logging
import os

from django.conf import settings

logger = logging.getLogger(__name__)
_caracteres_usados = 0
_cache = {}


def limpar_contador():
    """Reinicia o contador por execução diária (útil no início da coleta)."""
    global _caracteres_usados
    _caracteres_usados = 0


def traduzir(textos, idioma_origem):
    """Traduz uma lista de strings para pt-BR; retorna (textos, traduziu)."""
    global _caracteres_usados
    textos = list(textos)
    credenciais = settings.GOOGLE_APPLICATION_CREDENTIALS or os.getenv(
        "GOOGLE_APPLICATION_CREDENTIALS", ""
    )
    if not credenciais or idioma_origem.lower().startswith("pt"):
        return textos, False
    chaves = [(idioma_origem, texto) for texto in textos]
    pendentes = list(dict.fromkeys(
        chave for chave in chaves if chave[1] and chave not in _cache
    ))
    limite = getattr(settings, "LIMITE_CARACTERES_TRADUCAO_DIA", 20000)
    custo = sum(len(texto) for idioma, texto in pendentes)
    if _caracteres_usados + custo > limite:
        logger.warning("Teto diário de tradução atingido; restante será salvo sem tradução.")
        return textos, False
    if pendentes:
        from google.cloud import translate_v2

        cliente = translate_v2.Client()
        resposta = cliente.translate(
            [texto for _idioma, texto in pendentes],
            target_language="pt",
            source_language=idioma_origem,
            format_="text",
            model="nmt",
        )
        for chave, resultado in zip(pendentes, resposta):
            _cache[chave] = resultado["translatedText"]
        _caracteres_usados += custo
    return [_cache.get(chave, chave[1]) for chave in chaves], True
