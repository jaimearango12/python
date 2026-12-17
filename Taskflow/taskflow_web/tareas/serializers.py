from rest_framework import serializers
from .models import Grupo, Trimestre, Tarea
from django.utils import timezone
from rest_framework import serializers


class GrupoSerializer(serializers.ModelSerializer):
    total_tareas = serializers.IntegerField(source="tareas.count", read_only=True)

    class Meta:
        model = Grupo
        fields = ["id", "nombre", "jornada", "total_tareas", "creado_en"]
        read_only_fields = ["id", "creado_en"]


class TrimestreSerializer(serializers.ModelSerializer):
    total_tareas = serializers.IntegerField(source="tareas.count", read_only=True)

    class Meta:
        model = Trimestre
        fields = [
            "id",
            "nombre",
            "fecha_inicio",
            "fecha_fin",
            "estado",
            "total_tareas",
            "creado_en",
        ]
        read_only_fields = ["id", "creado_en"]


class TareaSerializer(serializers.ModelSerializer):
    grupo_nombre = serializers.CharField(source="grupo.nombre", read_only=True)
    trimestres_info = serializers.StringRelatedField(
        source="trimestres",
        many=True,
        read_only=True,
    )
    
    def validate_fecha_limite(self, value):
            if value and value < timezone.localdate():
                raise serializers.ValidationError("La fecha límite no puede ser anterior a hoy.")
            return value
    
    class Meta:
        model = Tarea
        fields = [
            "id",
            "titulo",
            "descripcion",
            "sprint",
            "departamento",
            "fecha_limite",
            "estado",
            "grupo",
            "grupo_nombre",
            "trimestres",
            "trimestres_info",
            "creado_en",
        ]
        read_only_fields = ["id", "creado_en"]

    def validate_titulo(self, value: str) -> str:
        limpio = value.strip()
        if len(limpio) < 2:
            raise serializers.ValidationError("El título debe tener al menos 2 caracteres.")
        return limpio
    
class TrimestreSerializer(serializers.ModelSerializer):
    tareas = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tarea.objects.all(),
        required=False,
    )
    total_tareas = serializers.IntegerField(source="tareas.count", read_only=True)

    class Meta:
        model = Trimestre
        fields = [
            "id",
            "nombre",
            "fecha_inicio",
            "fecha_fin",
            "estado",
            "tareas",
            "total_tareas",
            "creado_en",
        ]
        read_only_fields = ["id", "creado_en"]