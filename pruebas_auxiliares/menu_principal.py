#!/usr/bin/env python3
"""
Menú principal para ejecutar diferentes ejemplos del sistema NINJA OIF Enhanced
"""

from NINJA_OIF_Enhanced import ejemplo_principal, ejemplo_ordenes_venta, test_ordenes_venta

def mostrar_menu():
    """Muestra el menú principal"""
    print("🚀 SISTEMA NINJA OIF ENHANCED")
    print("=" * 60)
    print("Opciones disponibles:")
    print("1. Ejemplo principal (órdenes de compra)")
    print("2. Ejemplo de órdenes de venta")
    print("3. Test completo de órdenes de venta")
    print("4. Ejecutar todos los ejemplos")
    print("5. Salir")
    print("=" * 60)

def ejecutar_opcion(opcion):
    """Ejecuta la opción seleccionada"""
    if opcion == "1":
        print("\n📝 EJECUTANDO EJEMPLO PRINCIPAL (ÓRDENES DE COMPRA):")
        ejemplo_principal()
    elif opcion == "2":
        print("\n📝 EJECUTANDO EJEMPLO DE ÓRDENES DE VENTA:")
        ejemplo_ordenes_venta()
    elif opcion == "3":
        print("\n🧪 EJECUTANDO TEST COMPLETO DE ÓRDENES DE VENTA:")
        test_ordenes_venta()
    elif opcion == "4":
        print("\n🚀 EJECUTANDO TODOS LOS EJEMPLOS:")
        print("\n" + "=" * 60)
        print("1️⃣ EJEMPLO PRINCIPAL:")
        ejemplo_principal()
        print("\n" + "=" * 60)
        print("2️⃣ EJEMPLO DE ÓRDENES DE VENTA:")
        ejemplo_ordenes_venta()
        print("\n" + "=" * 60)
        print("3️⃣ TEST DE ÓRDENES DE VENTA:")
        test_ordenes_venta()
        print("\n🎉 TODOS LOS EJEMPLOS COMPLETADOS")
    elif opcion == "5":
        print("👋 ¡Hasta luego!")
        return False
    else:
        print("❌ Opción no válida. Por favor, elige 1, 2, 3, 4 o 5.")
    
    return True

def main():
    """Función principal del menú"""
    while True:
        mostrar_menu()
        opcion = input("Elige una opción (1-5): ").strip()
        
        if not ejecutar_opcion(opcion):
            break
        
        print("\n" + "=" * 60)
        continuar = input("¿Deseas ejecutar otro ejemplo? (s/n): ").strip().lower()
        if continuar not in ['s', 'si', 'sí', 'y', 'yes']:
            print("👋 ¡Hasta luego!")
            break

if __name__ == '__main__':
    main()
