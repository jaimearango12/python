from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("listar/", views.listar_tareas, name="listar"),
    path("nueva/", views.crear_tarea, name="crear"),
    path("estado/<int:pk>/", views.cambiar_estado_tarea, name="cambiar_estado"),
    path("eliminar/<int:pk>/", views.eliminar_tarea, name="eliminar_tarea"),
]