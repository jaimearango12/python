from rest_framework import viewsets, permissions
from .models import Grupo, Trimestre, Tarea
from .serializers import GrupoSerializer, TrimestreSerializer, TareaSerializer


class GrupoViewSet(viewsets.ModelViewSet):
    queryset = Grupo.objects.prefetch_related("tareas").order_by("nombre")
    serializer_class = GrupoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class TrimestreViewSet(viewsets.ModelViewSet):
    queryset = Trimestre.objects.prefetch_related("tareas").order_by("-creado_en")
    serializer_class = TrimestreSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class TareaViewSet(viewsets.ModelViewSet):
    serializer_class = TareaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = (
            Tarea.objects.select_related("grupo")
            .prefetch_related("trimestres")
            .order_by("-creado_en")
        )
        
        grupo_id = self.request.query_params.get("grupo")
        if grupo_id and grupo_id.isdigit():
            queryset = queryset.filter(grupo_id=int(grupo_id))

        estado = self.request.query_params.get("estado")
        if estado in {
            Tarea.ESTADO_PENDIENTE,
            Tarea.ESTADO_EN_PROCESO,
            Tarea.ESTADO_COMPLETADA,
        }:
            queryset = queryset.filter(estado=estado)

        sprint = self.request.query_params.get("sprint")
        if sprint:
            queryset = queryset.filter(sprint__iexact=sprint.strip())

        trimestre_id = self.request.query_params.get("trimestre")
        if trimestre_id and trimestre_id.isdigit():
            queryset = queryset.filter(trimestres__id=int(trimestre_id)).distinct()

        return queryset