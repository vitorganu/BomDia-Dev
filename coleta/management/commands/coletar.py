"""Comando para executar a coleta disponível."""

from django.core.management.base import BaseCommand, CommandError
from requests import RequestException

from coleta.servicos import coletar


class Command(BaseCommand):
    help = "Coleta notícias e artigos das fontes disponíveis."

    def add_arguments(self, parser):
        parser.add_argument("--fonte", choices=("hackernews", "devto", "tabnews", "todas"), default="todas")
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--dias", type=int, default=1)

    def handle(self, *args, **options):
        try:
            resultados, erros = coletar(
                options["fonte"], options["dry_run"], options["dias"]
            )
        except (RequestException, ValueError) as erro:
            raise CommandError(f"Falha na coleta: {erro}") from erro
        for stats, itens in resultados:
            self.stdout.write(
                f"{stats['fonte']}: buscados={stats['buscados']}, "
                f"filtrados={stats['filtrados']}, já existentes={stats['ja_existentes']}, "
                f"escolhidos={stats['escolhidos']}, traduzidos={stats['traduzidos']}, "
                f"rascunhos sem tradução={stats.get('sem_traducao', 0)}, "
                f"salvos={stats['salvos']}"
            )
            if stats.get("erro"):
                self.stderr.write(f"Falha em {stats['fonte']}: {stats['erro']}")
            elif options["dry_run"]:
                for item, _cats in itens:
                    self.stdout.write(f"[DRY-RUN] {item.titulo_original} | {item.url_original}")
        if erros:
            raise CommandError(f"Falha nas fontes: {', '.join(erros)}")
        if options["dry_run"]:
            self.stdout.write("Dry-run concluído; nenhum dado foi gravado.")
