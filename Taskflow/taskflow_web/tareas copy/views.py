from datetime import date, datetime

from django.shortcuts import get_object_or_404, redirect, render

from .excepciones import FechaVencidaError, ValidacionTareaError
from .models import Tarea
from .utilidades import normalizar_departamento

ESTADOS_VALIDOS = ("Pendiente", "En proceso", "Completada")
SIGUIENTE_ESTADO = {
    "Pendiente": "En proceso",
    "En proceso": "Completada",
    "Completada": "Pendiente",
}


def inicio(request):
    tareas = Tarea.objects.all().order_by("-creado_en")
    total = tareas.count()
    pendientes = tareas.filter(estado="Pendiente").count()
    en_proceso = tareas.filter(estado="En proceso").count()
    completadas = tareas.filter(estado="Completada").count()

    contexto = {
        "tareas": tareas,
        "total": total,
        "pendientes": pendientes,
        "en_proceso": en_proceso,
        "completadas": completadas,
    }
    return render(request, "tareas/index.html", contexto)


def listar_tareas(request):
    sprint_filtro = request.GET.get("sprint", "").strip()
    estado_filtro = request.GET.get("estado", "").strip()

    todas_las_tareas = Tarea.objects.all().order_by("-creado_en")
    tareas = todas_las_tareas

    if sprint_filtro:
        tareas = tareas.filter(sprint__iexact=sprint_filtro)
    if estado_filtro in ESTADOS_VALIDOS:
        tareas = tareas.filter(estado=estado_filtro)

    sprints_disponibles = sorted(
        {t.sprint for t in todas_las_tareas if t.sprint}
    )

    total = todas_las_tareas.count()
    pendientes = todas_las_tareas.filter(estado="Pendiente").count()
    en_proceso = todas_las_tareas.filter(estado="En proceso").count()
    completadas = todas_las_tareas.filter(estado="Completada").count()

    contexto = {
        "tareas": tareas,
        "total": total,
        "pendientes": pendientes,
        "en_proceso": en_proceso,
        "completadas": completadas,
        "sprint_filtro": sprint_filtro,
        "estado_filtro": estado_filtro,
        "sprints_disponibles": sprints_disponibles,
        "estados_validos": ESTADOS_VALIDOS,
    }
    return render(request, "tareas/listar.html", contexto)


def crear_tarea(request):
    error = None
    valores = {
        "titulo": "",
        "descripcion": "",
        "sprint": "",
        "departamento": "",
        "fecha_limite": "",
        "estado": "Pendiente",
    }

    if request.method == "POST":
        valores["titulo"] = request.POST.get("titulo", "").strip()
        valores["descripcion"] = request.POST.get("descripcion", "").strip()
        valores["sprint"] = request.POST.get("sprint", "").strip()
        valores["departamento"] = request.POST.get("departamento", "").strip()
        valores["fecha_limite"] = request.POST.get("fecha_limite", "").strip()
        estado_ingresado = request.POST.get("estado", "Pendiente").strip()
        valores["estado"] = (
            estado_ingresado if estado_ingresado in ESTADOS_VALIDOS else "Pendiente"
        )

        try:
            if len(valores["titulo"]) < 3:
                raise ValidacionTareaError("El título debe tener al menos 3 caracteres.")

            if not valores["sprint"]:
                raise ValidacionTareaError("El sprint es obligatorio.")

            dept_limpio = normalizar_departamento(valores["departamento"])
            if not dept_limpio:
                raise ValidacionTareaError("El departamento es obligatorio.")

            if not valores["fecha_limite"]:
                raise ValidacionTareaError("La fecha límite es obligatoria.")

            try:
                fecha_obj = datetime.strptime(valores["fecha_limite"], "%Y-%m-%d").date()
            except ValueError as exc:
                raise ValidacionTareaError(
                    "La fecha límite debe tener el formato AAAA-MM-DD."
                ) from exc

            if fecha_obj < date.today():
                raise FechaVencidaError(
                    "La fecha límite no puede ser anterior a la fecha actual."
                )

            Tarea.objects.create(
                titulo=valores["titulo"],
                descripcion=valores["descripcion"],
                sprint=valores["sprint"],
                departamento=dept_limpio,
                fecha_limite=fecha_obj,
                estado=valores["estado"],
            )
            return redirect("listar")

        except (ValidacionTareaError, FechaVencidaError) as err:
            error = str(err)

    contexto = {
        "error": error,
        "valores": valores,
        "estados_validos": ESTADOS_VALIDOS,
    }
    return render(request, "tareas/crear.html", contexto)


def cambiar_estado_tarea(request, pk: int):
    if request.method == "POST":
        tarea = get_object_or_404(Tarea, pk=pk)
        tarea.estado = SIGUIENTE_ESTADO.get(tarea.estado, "Pendiente")
        tarea.save()
    return redirect("listar")


def eliminar_tarea(request, pk: int):
    if request.method == "POST":
        tarea = get_object_or_404(Tarea, pk=pk)
        tarea.delete()
    return redirect("listar")