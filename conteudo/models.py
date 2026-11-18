from django.core.exceptions import ValidationError
from django.db import models


class Fonte(models.Model):
    class Tipo(models.TextChoices):
        RSS = "rss", "RSS"
        API = "api", "API"
        MANUAL = "manual", "Manual"

    nome = models.CharField(max_length=120, unique=True)
    url = models.URLField(max_length=500)
    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    idioma = models.CharField(max_length=10, default="pt-BR")
    termos_verificados = models.BooleanField(default=False)
    ativa = models.BooleanField(default=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "fonte"
        verbose_name_plural = "fontes"

    def __str__(self):
        return self.nome


class Categoria(models.Model):
    nome = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=60, unique=True)
    ordem = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordem", "nome"]
        verbose_name = "categoria"
        verbose_name_plural = "categorias"

    def __str__(self):
        return self.nome


class PalavraChave(models.Model):
    palavra = models.CharField(max_length=80, unique=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name="palavras_chave")

    class Meta:
        ordering = ["palavra"]
        verbose_name = "palavra-chave"
        verbose_name_plural = "palavras-chave"

    def __str__(self):
        return self.palavra


class ItemConteudo(models.Model):
    class Tipo(models.TextChoices):
        NOTICIA = "noticia", "Notícia"
        ARTIGO = "artigo", "Artigo"

    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    titulo_original = models.CharField(max_length=300)
    titulo_pt = models.CharField(max_length=300, blank=True)
    resumo_original = models.CharField(max_length=300, blank=True)
    resumo_pt = models.CharField(max_length=300, blank=True)
    idioma_original = models.CharField(max_length=10, default="pt-BR")
    traduzido = models.BooleanField(default=False)
    autor = models.CharField(max_length=160, blank=True)
    fonte = models.ForeignKey(Fonte, on_delete=models.PROTECT, related_name="itens")
    url_original = models.URLField(max_length=1000, unique=True)
    publicado_em = models.DateTimeField()
    coletado_em = models.DateTimeField(auto_now_add=True)
    relevancia = models.PositiveIntegerField(default=0)
    categorias = models.ManyToManyField(Categoria, blank=True, related_name="itens")
    publicado = models.BooleanField(default=True)

    class Meta:
        ordering = ["-publicado_em", "-id"]
        indexes = [models.Index(fields=["tipo", "publicado", "-publicado_em"], name="item_tipo_pub_data_idx")]
        verbose_name = "item de conteúdo"
        verbose_name_plural = "itens de conteúdo"

    def __str__(self):
        return self.titulo_pt or self.titulo_original

    @staticmethod
    def url_valida(url):
        return (url or "").lower().startswith(("http://", "https://"))

    def clean(self):
        # A URL vira um link no site: esquemas como javascript: ou ftp: não são aceitos.
        if not self.url_valida(self.url_original):
            raise ValidationError({"url_original": "Use um endereço que comece com http:// ou https://."})

    def save(self, *args, **kwargs):
        if not self.url_valida(self.url_original):
            raise ValueError("url_original deve começar com http:// ou https://.")
        super().save(*args, **kwargs)

    @property
    def autor_exibicao(self):
        return self.autor or "Não informado"

    @property
    def titulo_exibicao(self):
        return self.titulo_pt or self.titulo_original

    @property
    def resumo_exibicao(self):
        return self.resumo_pt or self.resumo_original
