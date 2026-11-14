"""Comando para executar a coleta disponível."""

from django.core.management.base import BaseCommand, CommandError
from requests import RequestException

from coleta.servicos import coletar


class Command(BaseCommand):
    help = "Coleta conteúdo do TabNews."

    def add_arguments(self, parser):
        parser.add_argument("--fonte", default="todas")
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        try:
            resultado = coletar(options["fonte"], options["dry_run"])
        except (RequestException, ValueError) as erro:
            raise CommandError(f"Falha na coleta do TabNews: {erro}") from erro
        if options["dry_run"]:
            for item, _cats in resultado["itens"]:
                self.stdout.write(f"[DRY-RUN] {item.titulo_original} | {item.url_original}")
            self.stdout.write(f"Dry-run: {len(resultado['itens'])} item(ns); nada gravado.")
        else:
            novos = sum(criado for _item, criado in resultado["salvos"])
            self.stdout.write(f"Coleta concluída: {novos} novos de {len(resultado['itens'])} selecionados.")
