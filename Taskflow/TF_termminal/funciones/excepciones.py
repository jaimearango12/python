class TareaNoEncontradaError(Exception):
    """Excepcion para cuando no se encuentra una tarea."""
    pass

class EntradaVaciaError (Exception):
    """Excepcion para cuando un campo obliagatorio este vacio."""
    pass

class FechaVencidaError(Exception):
    """Excepcion para cuando una fecha limite ya venció o esta muy atras"""
    pass

class ValidacionTareaError(Exception):
    """Se lanza cuando falan datos obligatorios o tiene formato invalido."""
    pass 