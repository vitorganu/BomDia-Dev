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


class Tag(models.Model):
    nome = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=60, unique=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "tag"
        verbose_name_plural = "tags"

    def __str__(self):
        return self.nome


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
    tags = models.ManyToManyField(Tag, blank=True, related_name="itens")
    publicado = models.BooleanField(default=True)

    class Meta:
        ordering = ["-publicado_em", "-id"]
        indexes = [models.Index(fields=["tipo", "publicado", "-publicado_em"], name="item_tipo_pub_data_idx")]
        verbose_name = "item de conteúdo"
        verbose_name_plural = "itens de conteúdo"

    def __str__(self):
        return self.titulo_pt or self.titulo_original

    @property
    def autor_exibicao(self):
        return self.autor or "Não informado"
