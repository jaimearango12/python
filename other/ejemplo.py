alumnos= []
opcion= ""

while opcion != "4":
    print("\n" * 2)
    
    print("\n---SISTEMA GESTION DE ALUMNOS\n")
    print("1. Ver lista de alumnos ")
    print("2. Agrear Alumno")
    print("3. Eliminar almuno")
    print("4. Salir ")
    
    opcion= input("ingrese la opcion deseada: ")
    
    if opcion == "1":
        print("\n Lista de Alumnos ")
        print(alumnos)
        input(" Presiona enter para continuar...")
    
    elif opcion == "2":
        nuevo_alumno= input ("Ingrese el nuevo alumno: ")
        if nuevo_alumno.strip():
            alumnos.append(nuevo_alumno)
            print(f"{nuevo_alumno} Agregado con exito!")
        else:
            print("El nombre no puede estar vacio") 
        input(" Presiona enter para continuar...")
        
    elif opcion == "3":
        eliminar= input("digite el alumno a eleminar: ")
        alumnos.remove(eliminar)
        
    elif opcion == "4":
        print("\nBye Bye ")
        
    else:
        print("\n Opcion invalida intente de nuevo")
        input(" Presiona enter para continuar...")