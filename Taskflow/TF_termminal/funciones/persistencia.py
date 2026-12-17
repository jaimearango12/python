import json
import os
from typing import List, Dict, Any

ARCHIVO_TAREAS = "tareas.json"

def cargar_tareas_json():
    """Carga las tareas desde el archivo JSON si existe."""
    if os.path.exists(ARCHIVO_TAREAS):
        try:
            with open(ARCHIVO_TAREAS, "r", encoding="utf-8") as archivo:
                return json.load(archivo)
        except Exception:
            return []
    return []

def guardar_tareas_json(lista_tareas: List[Dict[str, Any]])->None:
    """guarda la lista de tareas actual ene l archivo JSON."""
    with open(ARCHIVO_TAREAS, "w", encoding="utf-8") as archivo:
        json.dump(lista_tareas, archivo, indent=4, ensure_ascii=False)