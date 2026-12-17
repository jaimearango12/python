from django.db import models


class Tarea(models.Model):
    ESTADO_PENDIENTE = "Pendiente"
    ESTADO_EN_PROCESO = "En proceso"
    ESTADO_COMPLETADA = "Completada"

    ESTADO_CHOICES = [
        (ESTADO_PENDIENTE, "Pendiente"),
        (ESTADO_EN_PROCESO, "En proceso"),
        (ESTADO_COMPLETADA, "Completada"),
    ]

    titulo = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    sprint = models.CharField(max_length=50)
    departamento = models.CharField(max_length=50)
    fecha_limite = models.DateField()
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default=ESTADO_PENDIENTE,
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.id}. {self.titulo} ({self.sprint}) [{self.estado}]"