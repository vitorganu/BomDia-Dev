"""Orquestra coleta TabNews, filtros, seleção e persistência."""
from conteudo.models import Fonte, ItemConteudo
from coleta.coletores.tabnews import ColetorTabNews, url_http_valida
from coleta.filtros import categorias_do_item
from coleta.selecao import selecionar


def salvar_itens(itens, fonte):
    salvos = []
    for coletado, categorias in itens:
        if not url_http_valida(coletado.url_original):
            continue
        item, criado = ItemConteudo.objects.get_or_create(
            url_original=coletado.url_original[:1000],
            defaults={"tipo": ItemConteudo.Tipo.ARTIGO,
                      "titulo_original": coletado.titulo_original[:300], "titulo_pt": "",
                      "resumo_original": coletado.resumo_original[:300], "resumo_pt": "",
                      "idioma_original": "pt-BR", "traduzido": False,
                      "autor": coletado.autor[:160], "fonte": fonte,
                      "publicado_em": coletado.publicado_em,
                      "relevancia": max(0, coletado.relevancia)},
        )
        if criado:
            item.categorias.set(categorias)
        elif coletado.relevancia > item.relevancia:
            ItemConteudo.objects.filter(pk=item.pk).update(relevancia=coletado.relevancia)
            item.relevancia = coletado.relevancia
        salvos.append((item, criado))
    return salvos


def obter_fonte_tabnews(criar=True):
    fonte = Fonte.objects.filter(nome="TabNews").first()
    if fonte or not criar:
        return fonte
    return Fonte.objects.create(nome="TabNews", url="https://www.tabnews.com.br",
        tipo=Fonte.Tipo.API, idioma="pt-BR", ativa=False, termos_verificados=False)


def processar_tabnews(dry_run=False, coletor=None):
    if dry_run:
        fonte = obter_fonte_tabnews(False) or Fonte(nome="TabNews",
            url="https://www.tabnews.com.br", tipo=Fonte.Tipo.API, idioma="pt-BR")
    else:
        fonte = obter_fonte_tabnews()
        if not fonte.ativa or not fonte.termos_verificados:
            raise ValueError("Fonte TabNews inativa ou termos não verificados. Confira os termos e habilite no admin.")
    coletados = (coletor or ColetorTabNews()).coletar()
    candidatos = [(item, categorias_do_item(item)) for item in coletados
                  if url_http_valida(item.url_original)]
    candidatos = [(item, cats) for item, cats in candidatos if cats]
    # Só entram na seleção itens que ainda não estão no banco. Sem isso, os itens
    # antigos de maior relevância ocupariam o topo todo dia e nada novo seria publicado.
    existentes = set(ItemConteudo.objects.filter(
        url_original__in=[item.url_original for item, _ in candidatos],
    ).values_list("url_original", flat=True))
    candidatos = [(item, cats) for item, cats in candidatos if item.url_original not in existentes]
    melhores = selecionar([item for item, _ in candidatos], ItemConteudo.Tipo.ARTIGO)
    cats_por_url = {item.url_original: cats for item, cats in candidatos}
    selecionados = [(item, cats_por_url[item.url_original]) for item in melhores]
    salvos = [] if dry_run else salvar_itens(selecionados, fonte)
    return {"fonte": fonte, "itens": selecionados, "salvos": salvos}


def coletar(fonte="tabnews", dry_run=False):
    if fonte not in {"tabnews", "todas"}:
        raise ValueError(f"Fonte não suportada nesta etapa: {fonte}")
    return processar_tabnews(dry_run=dry_run)
