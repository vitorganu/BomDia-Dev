"""Orquestra coleta, filtro, seleção, tradução e persistência."""
import logging
from collections import defaultdict
from datetime import datetime, time, timedelta

import requests
from django.conf import settings
from django.utils import timezone as fuso

from conteudo.models import Fonte, ItemConteudo
from coleta.coletores.hackernews import ColetorHackerNews
from coleta.coletores.tabnews import ColetorTabNews, url_http_valida
from coleta.filtros import categorias_do_item
from coleta.selecao import selecionar
from coleta.traducao import provedor_ativo, traduzir

logger = logging.getLogger(__name__)


def salvar_itens(itens, fonte):
    salvos = []
    for coletado, categorias in itens:
        if not url_http_valida(coletado.url_original):
            continue
        item, criado = ItemConteudo.objects.get_or_create(
            url_original=coletado.url_original[:1000],
            defaults={"tipo": coletado.tipo,
                "titulo_original": coletado.titulo_original[:300],
                "titulo_pt": coletado.titulo_pt[:300],
                "resumo_original": coletado.resumo_original[:300],
                "resumo_pt": coletado.resumo_pt[:300],
                "idioma_original": coletado.idioma_original[:10],
                "traduzido": coletado.traduzido,
                "autor": coletado.autor[:160], "fonte": fonte,
                "publicado_em": coletado.publicado_em,
                "relevancia": max(0, coletado.relevancia),
                "publicado": coletado.publicado},
        )
        if criado:
            item.categorias.set(categorias)
        elif coletado.relevancia > item.relevancia:
            ItemConteudo.objects.filter(pk=item.pk).update(relevancia=coletado.relevancia)
            item.relevancia = coletado.relevancia
        salvos.append((item, criado))
    return salvos


def _fonte(nome, url, idioma, dry_run):
    if dry_run:
        return Fonte.objects.filter(nome=nome).first() or Fonte(
            nome=nome, url=url, tipo=Fonte.Tipo.API, idioma=idioma,
            ativa=False, termos_verificados=False,
        )
    fonte, _ = Fonte.objects.get_or_create(nome=nome, defaults={
        "url": url, "tipo": Fonte.Tipo.API, "idioma": idioma,
        "ativa": False, "termos_verificados": False,
    })
    if not fonte.ativa or not fonte.termos_verificados:
        raise ValueError(f"Fonte {nome} inativa ou termos não verificados. Confira e habilite no admin.")
    return fonte


def _inicio_do_dia_local():
    return fuso.localtime().replace(hour=0, minute=0, second=0, microsecond=0)


def _escolher(itens, tipo, fonte, dias):
    """Escolhe os itens do dia respeitando o que a fonte já coletou hoje.

    Sem isso, rodar a coleta duas vezes no mesmo dia publicaria além do limite diário.
    """
    limite = (settings.LIMITE_DIARIO_NOTICIAS if tipo == ItemConteudo.Tipo.NOTICIA
              else settings.LIMITE_DIARIO_ARTIGOS)
    base = (ItemConteudo.objects.filter(fonte=fonte, tipo=tipo) if fonte.pk
            else ItemConteudo.objects.none())
    if dias <= 1 or tipo != ItemConteudo.Tipo.NOTICIA:
        ja_hoje = base.filter(coletado_em__gte=_inicio_do_dia_local()).count()
        return selecionar(itens, tipo, limite=max(0, limite - ja_hoje))
    escolhidos = []
    por_dia = defaultdict(list)
    for item in itens:
        por_dia[fuso.localtime(item.publicado_em).date()].append(item)
    for dia in sorted(por_dia):
        inicio = datetime.combine(dia, time.min, tzinfo=fuso.get_default_timezone())
        ja_no_dia = base.filter(
            publicado_em__gte=inicio, publicado_em__lt=inicio + timedelta(days=1)
        ).count()
        escolhidos += selecionar(por_dia[dia], tipo, limite=max(0, limite - ja_no_dia))
    return escolhidos


def _traduzir_um(item, idioma):
    try:
        saidas, ok = traduzir([item.titulo_original, item.resumo_original], idioma)
    except Exception as erro:
        logger.warning("Falha ao traduzir %s: %s", item.url_original, erro)
        return None
    return tuple(saidas) if ok else None


def _traduzir_grupo(pares, idioma):
    """Traduz todos os itens de um idioma numa só chamada. Devolve (título, resumo) ou None por item."""
    textos = [texto for item, _cats in pares
              for texto in (item.titulo_original, item.resumo_original)]
    try:
        saidas, ok = traduzir(textos, idioma)
    except ValueError as erro:  # resposta inválida do modelo: isola o item que atrapalha
        logger.warning("Lote de tradução recusado (%s); tentando item a item.", erro)
        return [_traduzir_um(item, idioma) for item, _cats in pares]
    except Exception as erro:  # serviço fora do ar, limite atingido etc.
        logger.warning("Falha ao traduzir o lote: %s", erro)
        return [None] * len(pares)
    if not ok:
        return [None] * len(pares)
    return [(saidas[2 * i], saidas[2 * i + 1]) for i in range(len(pares))]


def _traduzir_itens(selecionados, stats):
    """Traduz os itens escolhidos e devolve os que devem ser salvos.

    - Item em português: não precisa de tradução.
    - Sem nenhum provedor configurado: o item de outro idioma vai como rascunho e o autor
      traduz no painel (RG2: o site só publica em português).
    - Com provedor configurado, uma falha de tradução (serviço ocupado, limite) NÃO salva o
      item: a próxima coleta tenta de novo, e nada fica preso como rascunho.
    """
    configurado = provedor_ativo() is not None
    a_salvar = []
    por_idioma = defaultdict(list)
    for item, categorias in selecionados:
        if item.idioma_original.lower().startswith("pt"):
            item.titulo_pt, item.resumo_pt = item.titulo_original, item.resumo_original
            a_salvar.append((item, categorias))
        else:
            por_idioma[item.idioma_original].append((item, categorias))
    for idioma, pares in por_idioma.items():
        for (item, categorias), traduzido in zip(pares, _traduzir_grupo(pares, idioma)):
            if traduzido:
                item.titulo_pt, item.resumo_pt = traduzido
                item.traduzido = True
                stats["traduzidos"] += 1
                a_salvar.append((item, categorias))
            elif configurado:
                stats["falhas_traducao"] += 1
            else:
                item.publicado = False
                stats["sem_traducao"] += 1
                a_salvar.append((item, categorias))
    return a_salvar


def processar_fonte(nome, dry_run=False, dias=1, coletor=None, buscar_pagina=None):
    fontes = {
        "hackernews": ("Hacker News", "https://news.ycombinator.com", "en", ItemConteudo.Tipo.NOTICIA),
        "tabnews": ("TabNews", "https://www.tabnews.com.br", "pt-BR", ItemConteudo.Tipo.ARTIGO),
    }
    if nome == "devto":
        raise ValueError("Dev.to não foi habilitado: os termos atuais proíbem exibição pública dos materiais sem autorização.")
    if nome not in fontes:
        raise ValueError(f"Fonte não implementada ou indisponível nesta etapa: {nome}")
    nome_fonte, url_fonte, idioma, tipo = fontes[nome]
    fonte = _fonte(nome_fonte, url_fonte, idioma, dry_run)
    cliente = coletor or (ColetorHackerNews() if nome == "hackernews" else ColetorTabNews())
    coletados = cliente.coletar(dias=dias) if nome == "hackernews" else cliente.coletar()
    stats = {"fonte": nome_fonte, "buscados": len(coletados), "filtrados": 0,
             "ja_existentes": 0, "escolhidos": 0, "traduzidos": 0, "sem_traducao": 0, "falhas_traducao": 0,
             "salvos": 0}
    candidatos = [(item, categorias_do_item(item)) for item in coletados
                  if url_http_valida(item.url_original)]
    candidatos = [(item, cats) for item, cats in candidatos if cats]
    stats["filtrados"] = len(candidatos)
    urls = [item.url_original[:1000] for item, _cats in candidatos]
    existentes = set(ItemConteudo.objects.filter(url_original__in=urls)
                     .values_list("url_original", flat=True)) if urls else set()
    stats["ja_existentes"] = sum(url in existentes for url in urls)
    novos = [(item, cats) for item, cats in candidatos
             if item.url_original[:1000] not in existentes]
    itens_novos = [item for item, _cats in novos]
    escolhidos = _escolher(itens_novos, tipo, fonte, dias)
    cats_por_url = {item.url_original: cats for item, cats in novos}
    selecionados = [(item, cats_por_url[item.url_original]) for item in escolhidos]
    stats["escolhidos"] = len(selecionados)
    if nome == "tabnews" and hasattr(cliente, "completar"):
        for item, _cats in selecionados:
            if item.resumo_original:
                continue
            try:
                cliente.completar(item)
            except (requests.RequestException, ValueError) as erro:
                logger.warning("Não foi possível buscar o resumo de %s: %s", item.url_original, erro)
    if nome == "hackernews":
        from coleta.pagina import buscar_resumo
        buscar = buscar_pagina or buscar_resumo
        for item, _cats in selecionados:
            try:
                item.resumo_original = buscar(item.url_original) or ""
            except (ValueError, OSError):
                item.resumo_original = ""
    if not dry_run:
        a_salvar = _traduzir_itens(selecionados, stats)
        salvos = salvar_itens(a_salvar, fonte)
        stats["salvos"] = sum(criado for _item, criado in salvos)
    return stats, selecionados


def processar_tabnews(dry_run=False, coletor=None):
    """Compatibilidade com o ponto de entrada introduzido na Etapa 1."""
    stats, itens = processar_fonte("tabnews", dry_run=dry_run, coletor=coletor)
    return {"fonte": Fonte.objects.filter(nome="TabNews").first(),
            "itens": itens, "salvos": [], "stats": stats}


def coletar(fonte="todas", dry_run=False, dias=1):
    # O Dev.to fica de fora de "todas" até haver autorização (termos de uso).
    nomes = ["hackernews", "tabnews"] if fonte == "todas" else [fonte]
    resultados, erros = [], []
    for nome in nomes:
        try:
            resultados.append(processar_fonte(nome, dry_run=dry_run, dias=dias))
        except Exception as erro:
            erros.append(nome)
            resultados.append(({"fonte": nome, "erro": str(erro), "buscados": 0,
                "filtrados": 0, "ja_existentes": 0, "escolhidos": 0,
                "traduzidos": 0, "sem_traducao": 0, "falhas_traducao": 0, "salvos": 0}, []))
    return resultados, erros
