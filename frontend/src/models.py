class Cita(TenantModel):
    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        CONFIRMADA = "confirmada", "Confirmada"
        ATENDIDA = "atendida", "Atendida"
        CANCELADA = "cancelada", "Cancelada"

    titulo = models.CharField(max_length=200)
    fecha_hora_inicio = models.DateTimeField()
    fecha_hora_fin = models.DateTimeField()
    estado = models.CharField(
        max_length=20, choices=Estado.choices, default=Estado.PENDIENTE
    )
    notas = models.TextField(blank=True)

    cliente = models.ForeignKey(
        Cliente, on_delete=models.SET_NULL, null=True, blank=True, related_name="citas"
    )
    prospecto = models.ForeignKey(
        Prospecto, on_delete=models.SET_NULL, null=True, blank=True, related_name="citas"
    )
    asignado_a = models.ForeignKey(
        Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name="citas"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cita"
        verbose_name_plural = "Citas"
        ordering = ["fecha_hora_inicio"]
        indexes = [
            models.Index(fields=["empresa", "fecha_hora_inicio"]),
            models.Index(fields=["empresa", "estado"]),
        ]

    def __str__(self):
        return f"{self.titulo} ({self.fecha_hora_inicio:%d/%m/%Y %H:%M})"