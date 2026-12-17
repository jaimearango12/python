# funciones/gestor.py
from datetime import date
import json
import os 
from typing import Any 

from funciones.utilidades import (
    ESTADOS_VALIDOS,
    esta_vencida,
    limpiar_texto,
    parsear_fecha_limite,
    resolver_departamento,
)

from funciones.excepciones import (
    TareaNoEncontradaError, 
    FechaVencidaError,
    ValidacionTareaError,
)

CICLO_ESTADOS: list[str] = ["Pendiente","En proceso","Completada"]

    
class GestorTareas:
    """Gestiona las tareas de DevNova con Persistencia JSON, Sprints y fechas"""
    def __init__(self, archivo_nombre: str= "tareas.json") -> None:
        self.archivo_nombre = str(archivo_nombre)
        self.tareas: list[dict[str, Any]] = self.cargar_tareas()
        
    # --- Persistencia JSON ---    
    
    def cargar_tareas(self) -> list[dict[str,Any]]:
        if os.path.exists(self.archivo_nombre) and os.path.getsize(self.archivo_nombre) > 0:
            try:
                with open(self.archivo_nombre, "r", encoding="utf-8") as archivo:
                    datos = json.load(archivo)
                    if isinstance(datos, list):
                        return datos
            except (json.JSONDecodeError, OSError):
                return []
        return[]
            
    def guardar_tareas(self) -> None:
        with open(self.archivo_nombre, "w", encoding="utf-8") as archivo:
            json.dump(self.tareas, archivo, ensure_ascii=False, indent=4)
            
    # --- Ayudas internas ---
    
    def _siguiente_id(self) -> int:
        return max((int(t.get("id", 0 )) for t in self.tareas ), default=0) + 1
        
    def _sincronizar_estado(self, tarea: dict[str, Any]) -> dict[str, Any]:
            estado_actual = str(tarea.get("estado", "Pendiente"))
            fecha_str = str(tarea.get("fecha_limite", ""))
            completada = estado_actual == "Completada"

            vencida_flag = False
            if fecha_str:
                try:
                    fecha_obj = parsear_fecha_limite(fecha_str)
                    vencida_flag = esta_vencida(fecha_obj, completada)
                except ValidacionTareaError:
                    vencida_flag = False

            tarea["vencida"] = vencida_flag
            if vencida_flag and not completada:
                tarea["estado"] = "Vencida"
            elif estado_actual == "Vencida" and not vencida_flag:
                tarea["estado"] = "Pendiente"

            return tarea

    def _validar_tarea(
        self,
        titulo: str,
        sprint: str,
        departamento: str,
        fecha_limite_str: str,
        estado: str = "Pendiente",
        permitir_vencida: bool = False,
    ) -> dict[str, Any]:
        titulo_limpio = limpiar_texto(titulo)
        sprint_limpio = limpiar_texto(sprint).upper()
        depto_resuelto = resolver_departamento(departamento)
        fecha_obj = parsear_fecha_limite(fecha_limite_str)

        if len(titulo_limpio) < 3:
            raise ValidacionTareaError("El título debe tener al menos 3 caracteres.")

        if not sprint_limpio:
            raise ValidacionTareaError("El Sprint es obligatorio (ejemplo: SP-01).")

        estado_limpio = limpiar_texto(estado)
        if estado_limpio not in ESTADOS_VALIDOS.values():
            if estado_limpio in ESTADOS_VALIDOS:
                estado_limpio = ESTADOS_VALIDOS[estado_limpio]
            else:
                raise ValidacionTareaError("Estado de tarea no válido.")

        vencida = esta_vencida(fecha_obj, estado_limpio == "Completada")
        if vencida:
            if not permitir_vencida:
                raise FechaVencidaError(
                    f"La fecha límite ({fecha_obj.isoformat()}) ya pasó respecto a hoy ({date.today().isoformat()})."
                )
            estado_limpio = "Vencida"

        return {
            "titulo": titulo_limpio,
            "sprint": sprint_limpio,
            "departamento": depto_resuelto,
            "fecha_limite": fecha_obj.isoformat(),
            "estado": estado_limpio,
            "vencida": vencida,
        }

        # --- Operaciones CRUD ---

    def listar_tareas(
        self,
        sprint: str | None = None,
        estado: str | None = None,
    ) -> list[dict[str, Any]]:
        self.tareas = self.cargar_tareas()
        resultado: list[dict[str, Any]] = []

        sprint_filtro = limpiar_texto(sprint).upper() if sprint else ""
        estado_filtro = limpiar_texto(estado) if estado else ""

        for tarea in self.tareas:
            actualizada = self._sincronizar_estado(dict(tarea))
            if sprint_filtro and str(actualizada.get("sprint", "")).upper() != sprint_filtro:
                continue
            if estado_filtro and str(actualizada.get("estado", "")) != estado_filtro:
                continue
            resultado.append(actualizada)

        return resultado

    def crear_tarea(
        self,
        titulo: str,
        sprint: str,
        departamento: str,
        fecha_limite: str,
        estado: str = "Pendiente",
        permitir_vencida: bool = False,
    ) -> dict[str, Any]:
        datos = self._validar_tarea(
            titulo=titulo,
            sprint=sprint,
            departamento=departamento,
            fecha_limite_str=fecha_limite,
            estado=estado,
            permitir_vencida=permitir_vencida,
        )
        self.tareas = self.cargar_tareas()
        nueva_tarea: dict[str, Any] = {
            "id": self._siguiente_id(),
            **datos,
        }
        self.tareas.append(nueva_tarea)
        self.guardar_tareas()
        return nueva_tarea

    def cambiar_estado_por_indice(self, indice: int) -> dict[str, Any]:
        self.tareas = self.cargar_tareas()
        if indice < 0 or indice >= len(self.tareas):
            raise TareaNoEncontradaError("La tarea seleccionada no existe.")

        tarea = self._sincronizar_estado(self.tareas[indice])
        estado_actual = str(tarea.get("estado", "Pendiente"))

        if estado_actual in CICLO_ESTADOS:
            idx_siguiente = (CICLO_ESTADOS.index(estado_actual) + 1) % len(CICLO_ESTADOS)
            nuevo_estado = CICLO_ESTADOS[idx_siguiente]
        else:
            # Si estaba Vencida, pasa a En proceso o Completada
            nuevo_estado = "En proceso"

        tarea["estado"] = nuevo_estado
        tarea["vencida"] = False if nuevo_estado == "Completada" else tarea.get("vencida", False)
        self.tareas[indice] = tarea
        self.guardar_tareas()
        return tarea

    def eliminar_por_indice(self, indice: int) -> dict[str, Any]:
        self.tareas = self.cargar_tareas()
        if indice < 0 or indice >= len(self.tareas):
            raise TareaNoEncontradaError("La tarea seleccionada no existe.")

        eliminada = self.tareas.pop(indice)
        self.guardar_tareas()
        return eliminada

    # --- Consultas y estadísticas ---

    def obtener_resumen(self) -> dict[str, Any]:
        tareas_actuales = self.listar_tareas()
        total = len(tareas_actuales)
        pendientes = sum(1 for t in tareas_actuales if t.get("estado") == "Pendiente")
        en_proceso = sum(1 for t in tareas_actuales if t.get("estado") == "En proceso")
        completadas = sum(1 for t in tareas_actuales if t.get("estado") == "Completada")
        vencidas = sum(1 for t in tareas_actuales if t.get("estado") == "Vencida")
        sprints = sorted({str(t.get("sprint", "")) for t in tareas_actuales if t.get("sprint")})

        return {
            "total": total,
            "pendientes": pendientes,
            "en_proceso": en_proceso,
            "completadas": completadas,
            "vencidas": vencidas,
            "sprints": sprints,
        }