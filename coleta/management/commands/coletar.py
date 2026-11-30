"""Comando para executar a coleta disponível."""

import logging

from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from coleta.servicos import coletar

logger = logging.getLogger(__name__)


def _enviar_aviso(assunto, mensagem):
    destinatario = getattr(settings, "ALERTA_EMAIL", "")
    if not destinatario:
        logger.error("ALERTA_EMAIL não configurado. %s: %s", assunto, mensagem)
        return
    try:
        send_mail(assunto, mensagem, settings.DEFAULT_FROM_EMAIL, [destinatario], fail_silently=False)
    except Exception:
        logger.exception("Não foi possível enviar o aviso de coleta por e-mail.")


class Command(BaseCommand):
    help = "Coleta notícias e artigos das fontes disponíveis."

    def add_arguments(self, parser):
        parser.add_argument("--fonte", choices=("hackernews", "devto", "tabnews", "todas"), default="todas")
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--dias", type=int, default=1)

    def handle(self, *args, **options):
        resultados = []
        erros = []
        try:
            resultados, erros = coletar(
                options["fonte"], options["dry_run"], options["dias"]
            )
        except Exception as erro:
            if not options["dry_run"]:
                resumo = [f"Falha geral: {type(erro).__name__}: {erro}"]
                resumo.extend(self._linhas_resumo(resultados))
                resumo.append(f"Data e hora: {timezone.localtime():%d/%m/%Y %H:%M:%S %Z}")
                _enviar_aviso("Falha na coleta diária — Bom Dia, Dev", "\n".join(resumo))
            if isinstance(erro, CommandError):
                raise
            raise CommandError(f"Falha na coleta: {erro}") from erro
        rascunhos = sum(stats.get("sem_traducao", 0) for stats, _itens in resultados)
        if rascunhos and not options["dry_run"]:
            _enviar_aviso(
                "Itens aguardando revisão no Bom Dia, Dev",
                f"{rascunhos} item(ns) foram salvos como rascunho por falta de tradução. "
                "O autor decide se deseja publicá-los no painel de administração.",
            )
        falhas_traducao = sum(stats.get("falhas_traducao", 0) for stats, _itens in resultados)
        if falhas_traducao and not options["dry_run"]:
            _enviar_aviso(
                "Tradução indisponível — Bom Dia, Dev",
                f"{falhas_traducao} item(ns) não foram traduzidos e, por isso, não foram salvos. "
                "A próxima coleta tentará de novo. Se o aviso se repetir, confira a chave e o limite "
                "do provedor de tradução.",
            )
        for stats, itens in resultados:
            self.stdout.write(
                f"{stats['fonte']}: buscados={stats['buscados']}, "
                f"filtrados={stats['filtrados']}, já existentes={stats['ja_existentes']}, "
                f"escolhidos={stats['escolhidos']}, traduzidos={stats['traduzidos']}, "
                f"rascunhos sem tradução={stats.get('sem_traducao', 0)}, "
                f"falhas na tradução={stats.get('falhas_traducao', 0)}, "
                f"salvos={stats['salvos']}"
            )
            if stats.get("erro"):
                self.stderr.write(f"Falha em {stats['fonte']}: {stats['erro']}")
            elif options["dry_run"]:
                for item, _cats in itens:
                    self.stdout.write(f"[DRY-RUN] {item.titulo_original} | {item.url_original}")
        if erros:
            if not options["dry_run"]:
                detalhes = [f"Fonte: {stats['fonte']}\nErro: {stats['erro']}"
                            for stats, _itens in resultados if stats.get("erro")]
                mensagem = ["A coleta diária teve falhas.", "", *detalhes, "",
                            "Resumo por fonte:", *self._linhas_resumo(resultados), "",
                            f"Data e hora: {timezone.localtime():%d/%m/%Y %H:%M:%S %Z}"]
                _enviar_aviso("Falha na coleta diária — Bom Dia, Dev", "\n".join(mensagem))
            raise CommandError(f"Falha nas fontes: {', '.join(erros)}")
        if options["dry_run"]:
            self.stdout.write("Dry-run concluído; nenhum dado foi gravado.")
            return
    @staticmethod
    def _linhas_resumo(resultados):
        linhas = []
        for stats, _itens in resultados:
            linhas.append(
                f"{stats['fonte']}: buscados={stats.get('buscados', 0)}, "
                f"filtrados={stats.get('filtrados', 0)}, já existentes={stats.get('ja_existentes', 0)}, "
                f"escolhidos={stats.get('escolhidos', 0)}, traduzidos={stats.get('traduzidos', 0)}, "
                f"rascunhos sem tradução={stats.get('sem_traducao', 0)}, "
                f"falhas na tradução={stats.get('falhas_traducao', 0)}, salvos={stats.get('salvos', 0)}"
            )
        return linhas or ["Nenhuma fonte foi concluída."]
