from datetime import timedelta
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone
from conteudo.models import Categoria, Fonte, ItemConteudo


class Command(BaseCommand):
    help = "Cria dados fictícios para demonstração local."

    def handle(self, *args, **options):
        call_command("migrate", interactive=False, verbosity=0)
        fonte, _ = Fonte.objects.update_or_create(
            nome="Fonte de demonstração",
            defaults={"url": "https://example.invalid", "tipo": Fonte.Tipo.MANUAL,
                      "idioma": "pt-BR", "termos_verificados": False, "ativa": False},
        )
        if not Categoria.objects.exists():
            call_command("loaddata", "categorias_iniciais", verbosity=0)
        categorias = list(Categoria.objects.order_by("ordem")[:3])
        if not categorias:
            categorias = [Categoria.objects.create(nome="Tecnologia", slug="tecnologia")]
        for indice in range(30):
            tipo = ItemConteudo.Tipo.NOTICIA if indice < 15 else ItemConteudo.Tipo.ARTIGO
            numero = indice + 1
            nome_tipo = "Notícia" if tipo == ItemConteudo.Tipo.NOTICIA else "Artigo"
            titulo = f"[DEMO] {nome_tipo} fictício de tecnologia {numero:02d}"
            slug = f"item-demo-{numero:02d}"
            item, criado = ItemConteudo.objects.get_or_create(
                url_original=f"https://example.invalid/{slug}",
                defaults={"tipo": tipo, "titulo_original": titulo, "titulo_pt": titulo,
                          "resumo_original": "Conteúdo fictício de demonstração.",
                          "resumo_pt": "Conteúdo fictício de demonstração.",
                          "idioma_original": "pt-BR", "autor": "Exemplo",
                          "fonte": fonte,
                          "publicado_em": timezone.now() - timedelta(days=indice % 10),
                          "relevancia": (indice * 17) % 101},
            )
            item.categorias.add(categorias[indice % len(categorias)])
            self.stdout.write(f"{'criado' if criado else 'já existia'}: {item.titulo_pt}")
        self.stdout.write(self.style.SUCCESS("Dados de demonstração prontos."))
