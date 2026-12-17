from funciones.utilidades import limpiar_pantalla

def ver_tareas(self):
    """Muestra todas las tareas y su estado actual."""
    limpiar_pantalla()
    print("--- LISTA DE TAREAS ---")
    if len(self.tareas) == 0:
        print("No hay tareas registradas por el momento")
    else:
        for t in self.tareas:
            if t["completada"]  == True:
                estado = "Completada"
            else:
                estado = "pendiente"
            print (f"ID: {t['id']} | [{estado}] - {t['titulo']}")
            
    input("presiona enter para continuar...")
            
def consultar_estadisticas(self):
    limpiar_pantalla()
    print("--- ESTADISTICAS ---")
    total = len(self.tareas)
    completadas = 0
    for t in self.tareas:
        if t["completada"] == True:
            completadas += 1
    
    pendientes = total - completadas
    
    print(f"- Total de tareas: {total}")
    print(f"- Tareas pendientes: {pendientes}")
    print(f"- Tareas completadas: {completadas}")
    
    input("presiona enter para continuar...")