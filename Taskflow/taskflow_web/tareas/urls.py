from django.urls import path
from . import views

urlpatterns = [
    path("", views.listar_tareas, name="listar"),
    path("nueva/", views.crear_tarea, name="crear"),
    path("<int:pk>/estado/", views.cambiar_estado_tarea, name="cambiar_estado"),
    path("<int:pk>/eliminar/", views.eliminar_tarea, name="eliminar"),
    path("relaciones/", views.gestionar_relaciones, name="relaciones"),
    path("frontend/", views.panel_frontend, name="panel_frontend"),
]