from funciones.utilidades import limpiar_pantalla
from funciones.gestor import GestorTareas

def mostrar_menu():
    print("\n==GESTOR DE TAREAS DEL EQUIPO==\n")
    print("1. Agregar nueva Tarea")
    print("2. Ver todas las tareas")
    print("3. Marcar una tarea como completada")
    print("4. Eliminar una tarea")
    print("5. Consultar estadísticas")
    print("6. Salir")

def main():
    # Instanciamos nuestra clase principal (aca se cargan las tareas automaticamente)
    sistema = GestorTareas()
    opcion = ""
    
    while opcion !="6":
        limpiar_pantalla()
        mostrar_menu()
        opcion= input("Elije una opcion (1-6): ")
        
        if opcion == "1":
            sistema.agregar_tarea()
        elif opcion == "2":
            sistema.ver_tareas()
        elif opcion == "3":
            sistema.marcar_completada()
        elif opcion == "4":
            sistema.eliminar_tarea()
        elif opcion == "5":
            sistema.consultar_estadisticas()
        elif opcion == "6":
            limpiar_pantalla()
            sistema.salir_guardando()
        else:
            print("\n Opcion invalida. Elige un numero del 1 al 6.")
            input("\n Presiona Enter para continuar...")
            
if __name__ == "__main__":
    main()