from datetime import timedelta
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone
from conteudo.models import Fonte, ItemConteudo, Tag


class Command(BaseCommand):
    help = "Cria dados fictícios para demonstração local."

    def handle(self, *args, **options):
        call_command("migrate", interactive=False, verbosity=0)
        fonte, _ = Fonte.objects.update_or_create(nome="Fonte de demonstração", defaults={"url": "https://example.invalid", "tipo": Fonte.Tipo.MANUAL, "idioma": "pt-BR", "termos_verificados": False, "ativa": False})
        exemplos = [(ItemConteudo.Tipo.NOTICIA, "Exemplo: novidades em Python", "python-novidades"), (ItemConteudo.Tipo.ARTIGO, "Exemplo: introdução a bancos de dados", "bancos-dados-introducao")]
        tag, _ = Tag.objects.get_or_create(nome="Tecnologia", defaults={"slug": "tecnologia"})
        for dias, (tipo, titulo, slug) in enumerate(exemplos):
            item, criado = ItemConteudo.objects.get_or_create(url_original=f"https://example.invalid/{slug}", defaults={"tipo": tipo, "titulo_original": titulo, "titulo_pt": titulo, "resumo_original": "Conteúdo fictício para testar a instalação local.", "resumo_pt": "Conteúdo fictício para testar a instalação local.", "idioma_original": "pt-BR", "autor": "Exemplo", "fonte": fonte, "publicado_em": timezone.now() - timedelta(days=dias), "relevancia": 10 - dias})
            item.tags.add(tag)
            self.stdout.write(f"{'criado' if criado else 'já existia'}: {item.titulo_pt}")
        self.stdout.write(self.style.SUCCESS("Dados de demonstração prontos."))
