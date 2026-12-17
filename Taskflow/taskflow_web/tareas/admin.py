from django.contrib import admin
from .models import Grupo, Trimestre, Tarea


@admin.register(Grupo)
class GrupoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "jornada", "creado_en")
    search_fields = ("nombre", "jornada")
    ordering = ("nombre",)


@admin.register(Trimestre)
class TrimestreAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "fecha_inicio", "fecha_fin", "estado", "creado_en")
    list_filter = ("estado",)
    search_fields = ("nombre",)
    ordering = ("-creado_en",)


@admin.register(Tarea)
class TareaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "titulo",
        "sprint",
        "departamento",
        "grupo",
        "estado",
        "fecha_limite",
        "creado_en",
    )
    list_filter = ("estado", "departamento", "grupo", "trimestres")
    search_fields = ("titulo", "descripcion", "sprint", "departamento")
    filter_horizontal = ("trimestres",)
    ordering = ("-creado_en",)