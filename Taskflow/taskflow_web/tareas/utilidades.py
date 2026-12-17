from datetime import date, datetime

from .excepciones import FechaVencidaError, ValidacionTareaError


def normalizar_departamento(departamento: str) -> str:
    return " ".join((departamento or "").strip().split()).title()

DEPARTAMENTOS: dict[str, str] = {
    "1": "Backend",
    "2": "Frontend",
    "3": "QA",
    "4": "DevOps",
    "5": "Producto",
}

ESTADOS_VALIDOS: dict[str, str] = {
    "pendiente": "Pendiente",
    "en_proceso": "En Proceso",
    "completada": "Completada",
    "vencida": "vencida",
}

def limpiar_texto(valor: str | None) -> str:
    return valor.strip() if isinstance(valor, str) else ""
    
    
def resolver_departamento(valor: str | None) -> str:
    limpio = limpiar_texto(valor)
    if limpio in DEPARTAMENTOS:
        return DEPARTAMENTOS[limpio]
    if limpio in DEPARTAMENTOS.values():
        return limpio 
    raise ValidacionTareaError(
        "Departamento invalido. Elige entre Backend, Fronted, QA, DevOps o Producto"
    )
    
def parsear_fecha_limite(fecha_texto: str | None) -> date:
    limpio = limpiar_texto(fecha_texto)
    if not limpio:
        raise ValidacionTareaError("la fecha limite es obligatoria (formato YYYY-MM-DD).")
    for formato in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(limpio, formato).date()
        except ValueError:
            continue
    raise ValidacionTareaError("formato de fecha invalido. Usa YYYY-MM-DD (ejemplo: 2026-11-20)")
    
def esta_vencida(fecha_limite: date, completada: bool) -> bool:
    if completada:
        return False
    return fecha_limite < date.today()