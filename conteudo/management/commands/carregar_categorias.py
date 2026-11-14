import json
from pathlib import Path

from django.core.management.base import BaseCommand

from conteudo.models import Categoria, PalavraChave

FIXTURE = Path(__file__).resolve().parents[2] / "fixtures" / "categorias_iniciais.json"


class Command(BaseCommand):
    help = (
        "Carrega as categorias e palavras-chave iniciais. Pode rodar várias vezes: "
        "só cria o que falta e não sobrescreve o que o autor editou no painel."
    )

    def handle(self, *args, **opcoes):
        registros = json.loads(FIXTURE.read_text(encoding="utf-8"))
        categorias = {}
        novas_categorias = 0
        for registro in registros:
            if registro["model"] != "conteudo.categoria":
                continue
            campos = registro["fields"]
            categoria, criada = Categoria.objects.get_or_create(
                slug=campos["slug"],
                defaults={"nome": campos["nome"], "ordem": campos["ordem"]},
            )
            categorias[registro["pk"]] = categoria
            novas_categorias += criada

        novas_palavras = 0
        for registro in registros:
            if registro["model"] != "conteudo.palavrachave":
                continue
            campos = registro["fields"]
            _, criada = PalavraChave.objects.get_or_create(
                palavra=campos["palavra"],
                defaults={"categoria": categorias[campos["categoria"]]},
            )
            novas_palavras += criada

        self.stdout.write(
            f"Categorias novas: {novas_categorias}. Palavras-chave novas: {novas_palavras}."
        )
