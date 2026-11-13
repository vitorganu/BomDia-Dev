"""Comando de coleta ainda sem integração com fontes externas."""

from django.core.management.base import BaseCommand

from coleta.servicos import coletar


class Command(BaseCommand):
    help = "Executa a coleta (esqueleto sem chamadas externas)."

    def add_arguments(self, parser):
        parser.add_argument("--fonte", default="todas")
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        resultado = coletar(options["fonte"], options["dry_run"])
        self.stdout.write(
            f"Esqueleto de coleta: fonte={resultado['fonte']}, "
            f"dry_run={resultado['dry_run']}, itens={resultado['itens']}"
        )
