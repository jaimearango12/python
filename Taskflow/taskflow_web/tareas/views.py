from datetime import date

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Grupo, Tarea, Trimestre


class TareaValidationError(Exception):
    """Error de validación de datos para operaciones sobre tareas."""


def index(request):
    return redirect("listar")


def listar_tareas(request):
    grupo_id = request.GET.get("grupo", "").strip()
    sprint_filtro = request.GET.get("sprint", "").strip()
    estado_filtro = request.GET.get("estado", "").strip()

    tareas = (
        Tarea.objects.select_related("grupo")
        .prefetch_related("trimestres")
        .order_by("-creado_en")
    )

    if grupo_id and grupo_id.isdigit():
        tareas = tareas.filter(grupo_id=int(grupo_id))

    if sprint_filtro:
        tareas = tareas.filter(sprint__iexact=sprint_filtro)

    if estado_filtro in {
        Tarea.ESTADO_PENDIENTE,
        Tarea.ESTADO_EN_PROCESO,
        Tarea.ESTADO_COMPLETADA,
    }:
        tareas = tareas.filter(estado=estado_filtro)

    total = tareas.count()
    pendientes = tareas.filter(estado=Tarea.ESTADO_PENDIENTE).count()
    en_proceso = tareas.filter(estado=Tarea.ESTADO_EN_PROCESO).count()
    completadas = tareas.filter(estado=Tarea.ESTADO_COMPLETADA).count()

    contexto = {
        "tareas": tareas,
        "grupos": Grupo.objects.order_by("nombre"),
        "trimestres": Trimestre.objects.order_by("-creado_en"),
        "grupo_activo": grupo_id,
        "sprint_activo": sprint_filtro,
        "estado_activo": estado_filtro,
        "total": total,
        "pendientes": pendientes,
        "en_proceso": en_proceso,
        "completadas": completadas,
    }
    return render(request, "tareas/listar.html", contexto)


@login_required
def crear_tarea(request):
    grupos = Grupo.objects.order_by("nombre")
    trimestres = Trimestre.objects.order_by("-creado_en")
    fecha_hoy = timezone.localdate()
    error = None

    if request.method == "POST":
        titulo = request.POST.get("titulo", "").strip()
        descripcion = request.POST.get("descripcion", "").strip()
        sprint = request.POST.get("sprint", "").strip()
        departamento = request.POST.get("departamento", "").strip() or "General"
        fecha_limite_str = request.POST.get("fecha_limite", "").strip()
        estado = request.POST.get("estado", Tarea.ESTADO_PENDIENTE).strip() or Tarea.ESTADO_PENDIENTE
        grupo_id = request.POST.get("grupo_id", "").strip()
        trimestres_ids = request.POST.getlist("trimestres")

        try:
            if len(titulo) < 2:
                raise TareaValidationError("El título debe tener al menos 2 caracteres.")
            if not fecha_limite_str:
                raise TareaValidationError("Debes indicar una fecha límite.")

            try:
                fecha_limite = date.fromisoformat(fecha_limite_str)
            except ValueError:
                raise TareaValidationError("Ingresa una fecha límite válida.")

            if fecha_limite < fecha_hoy:
                raise TareaValidationError("La fecha límite no puede ser anterior a hoy.")

            if estado not in {
                Tarea.ESTADO_PENDIENTE,
                Tarea.ESTADO_EN_PROCESO,
                Tarea.ESTADO_COMPLETADA,
            }:
                raise TareaValidationError("Estado de tarea no válido.")

            grupo_obj = None
            if grupo_id and grupo_id.isdigit():
                grupo_obj = Grupo.objects.filter(id=int(grupo_id)).first()

            if not sprint and trimestres_ids:
                primer_tri = Trimestre.objects.filter(id__in=trimestres_ids).first()
                if primer_tri:
                    sprint = primer_tri.nombre

            tarea = Tarea.objects.create(
                titulo=titulo,
                descripcion=descripcion,
                sprint=sprint or "General",
                departamento=departamento,
                fecha_limite=fecha_limite,
                estado=estado,
                grupo=grupo_obj,
            )

            if trimestres_ids:
                ids_validos = [int(x) for x in trimestres_ids if x.isdigit()]
                if ids_validos:
                    tarea.trimestres.set(ids_validos)

            return redirect("listar")

        except TareaValidationError as exc:
            error = str(exc)

    contexto = {
        "grupos": grupos,
        "trimestres": trimestres,
        "estados": Tarea.ESTADO_CHOICES,
        "fecha_minima": fecha_hoy.isoformat(),
        "error": error,
    }
    return render(request, "tareas/crear.html", contexto)


@login_required
def cambiar_estado_tarea(request, pk: int):
    if request.method == "POST":
        tarea = get_object_or_404(Tarea, pk=pk)
        orden_estados = [
            Tarea.ESTADO_PENDIENTE,
            Tarea.ESTADO_EN_PROCESO,
            Tarea.ESTADO_COMPLETADA,
        ]
        try:
            idx = orden_estados.index(tarea.estado)
            tarea.estado = orden_estados[(idx + 1) % len(orden_estados)]
        except ValueError:
            tarea.estado = Tarea.ESTADO_PENDIENTE
        tarea.save(update_fields=["estado"])
    return redirect("listar")


@login_required
def eliminar_tarea(request, pk: int):
    if request.method == "POST":
        tarea = get_object_or_404(Tarea, pk=pk)
        tarea.delete()
    return redirect("listar")


@login_required
def gestionar_relaciones(request):
    error = None
    mensaje = None

    if request.method == "POST":
        accion = request.POST.get("accion", "").strip()

        if accion == "crear_grupo":
            nombre = request.POST.get("nombre", "").strip()
            jornada = request.POST.get("jornada", "General").strip() or "General"
            if len(nombre) >= 2:
                Grupo.objects.get_or_create(
                    nombre=nombre,
                    defaults={"jornada": jornada},
                )
                mensaje = f"Grupo '{nombre}' listo."
            else:
                error = "El nombre del grupo debe tener al menos 2 caracteres."

        elif accion == "crear_trimestre":
            nombre = request.POST.get("nombre", "").strip()
            fecha_inicio = request.POST.get("fecha_inicio", "").strip() or None
            fecha_fin = request.POST.get("fecha_fin", "").strip() or None
            estado = request.POST.get("estado", Trimestre.ESTADO_EN_CURSO).strip() or Trimestre.ESTADO_EN_CURSO
            seleccionados = request.POST.getlist("tareas")

            if len(nombre) >= 2:
                trimestre, _ = Trimestre.objects.get_or_create(
                    nombre=nombre,
                    defaults={
                        "fecha_inicio": fecha_inicio,
                        "fecha_fin": fecha_fin,
                        "estado": estado,
                    },
                )
                if fecha_inicio:
                    trimestre.fecha_inicio = fecha_inicio
                if fecha_fin:
                    trimestre.fecha_fin = fecha_fin
                trimestre.estado = estado
                trimestre.save()

                ids_validos = [int(x) for x in seleccionados if x.isdigit()]
                trimestre.tareas.set(ids_validos)
                mensaje = f"Periodo / Sprint '{nombre}' guardado."
            else:
                error = "El nombre del trimestre / sprint debe tener al menos 2 caracteres."

    contexto = {
        "grupos": Grupo.objects.prefetch_related("tareas").order_by("nombre"),
        "trimestres": Trimestre.objects.prefetch_related("tareas").order_by("-creado_en"),
        "tareas": Tarea.objects.select_related("grupo").order_by("-creado_en"),
        "estados_periodo": Trimestre.ESTADO_PERIODO_CHOICES,
        "error": error,
        "mensaje": mensaje,
    }
    return render(request, "tareas/relaciones.html", contexto)


def panel_frontend(request):
    return render(request, "tareas/panel_frontend.html")