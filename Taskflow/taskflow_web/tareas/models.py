from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class Grupo(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    jornada = models.CharField(max_length=50, blank=True, default="General")
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.nombre} ({self.jornada})"


class Trimestre(models.Model):
    ESTADO_PROGRAMADO = "programado"
    ESTADO_EN_CURSO = "en_curso"
    ESTADO_CERRADO = "cerrado"

    ESTADO_PERIODO_CHOICES = [
        (ESTADO_PROGRAMADO, "Programado"),
        (ESTADO_EN_CURSO, "En curso"),
        (ESTADO_CERRADO, "Cerrado"),
    ]

    nombre = models.CharField(max_length=100, unique=True)
    fecha_inicio = models.DateField(null=True, blank=True)
    fecha_fin = models.DateField(null=True, blank=True)
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_PERIODO_CHOICES,
        default=ESTADO_EN_CURSO,
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.nombre} ({self.estado})"


class Tarea(models.Model):
    ESTADO_PENDIENTE = "Pendiente"
    ESTADO_EN_PROCESO = "En proceso"
    ESTADO_COMPLETADA = "Completada"

    ESTADO_CHOICES = [
        (ESTADO_PENDIENTE, "Pendiente"),
        (ESTADO_EN_PROCESO, "En proceso"),
        (ESTADO_COMPLETADA, "Completada"),
    ]

    DEP_BACKEND = "Backend"
    DEP_FRONTEND = "Frontend"
    DEP_QA = "QA"
    DEP_DEVOPS = "DevOps"
    DEP_PRODUCTO = "Producto"

    DEPARTAMENTO_CHOICES = [
        (DEP_BACKEND, "Backend"),
        (DEP_FRONTEND, "Frontend"),
        (DEP_QA, "QA"),
        (DEP_DEVOPS, "DevOps"),
        (DEP_PRODUCTO, "Producto"),
    ]

    # ... tus demás campos ...
    departamento = models.CharField(
        max_length=50,
        choices=DEPARTAMENTO_CHOICES,
        default=DEP_BACKEND,
    )

    def clean(self):
        super().clean()
        if self.fecha_limite and self.fecha_limite < timezone.localdate():
            raise ValidationError({"fecha_limite": "La fecha límite no puede ser anterior a hoy."})
    
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    sprint = models.CharField(max_length=50, blank=True, default="")
    departamento = models.CharField(max_length=50)
    fecha_limite = models.DateField()
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default=ESTADO_PENDIENTE,
    )
    grupo = models.ForeignKey(
        Grupo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tareas",
    )
    trimestres = models.ManyToManyField(
        Trimestre,
        related_name="tareas",
        blank=True,
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        etiqueta_sprint = self.sprint or ", ".join(t.nombre for t in self.trimestres.all()) or "Sin sprint"
        return f"{self.id}. {self.titulo} ({etiqueta_sprint}) [{self.estado}]"