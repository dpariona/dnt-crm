from django.db import models
from apps.tenancy.models import TenantModel


class Categoria(TenantModel):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(
                fields=["empresa", "nombre"], name="uniq_categoria_empresa_nombre"
            )
        ]

    def __str__(self):
        return self.nombre


class Producto(TenantModel):
    class Tipo(models.TextChoices):
        PRODUCTO = "producto", "Producto"
        SERVICIO = "servicio", "Servicio"

    categoria = models.ForeignKey(
        Categoria, on_delete=models.SET_NULL, null=True, blank=True, related_name="productos"
    )
    tipo = models.CharField(max_length=20, choices=Tipo.choices, default=Tipo.PRODUCTO)
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    imagen_url = models.URLField(blank=True)
    icono = models.CharField(
        max_length=10,
        blank=True,
        default="",
        help_text="Emoji o símbolo. Si se deja vacío, se asigna uno por defecto.",
    )
    activo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Producto / Servicio"
        verbose_name_plural = "Productos y Servicios"
        ordering = ["nombre"]
        indexes = [
            models.Index(fields=["empresa", "activo"]),
        ]

    def save(self, *args, **kwargs):
        if not self.icono:
            cat = (self.categoria.nombre.lower() if self.categoria else "")
            if "odonto" in cat or "dental" in cat:
                self.icono = "🦷"
            elif "estet" in cat:
                self.icono = "✨"
            elif "software" in cat or "sistema" in cat:
                self.icono = "💻"
            elif "soporte" in cat or "manten" in cat:
                self.icono = "🔧"
            elif "psic" in cat or "terapia" in cat:
                self.icono = "🧠"
            else:
                self.icono = "🛠️" if self.tipo == self.Tipo.SERVICIO else "📦"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} (S/ {self.precio})"