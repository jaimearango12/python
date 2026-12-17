from django.contrib import admin

from .models import Tarea


@admin.register(Tarea)
class TareaAdmin(admin.ModelAdmin):
    list_display = ("id", "titulo", "sprint", "departamento", "fecha_limite", "estado", "creado_en")
    list_filter = ("estado", "departamento", "sprint")
    search_fields = ("titulo", "descripcion", "sprint")