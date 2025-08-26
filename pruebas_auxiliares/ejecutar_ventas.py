#!/usr/bin/env python3
"""
Script para ejecutar ejemplos de órdenes de venta desde NINJA_OIF_Enhanced.py
"""

from NINJA_OIF_Enhanced import ejemplo_ordenes_venta, test_ordenes_venta

if __name__ == '__main__':
    print("🚀 EJECUTANDO EJEMPLOS DE ÓRDENES DE VENTA")
    print("=" * 60)
    
    # Ejecutar ejemplo de órdenes de venta
    print("\n📝 EJECUTANDO EJEMPLO DE ÓRDENES DE VENTA:")
    ejemplo_ordenes_venta()
    
    print("\n" + "=" * 60)
    
    # Ejecutar test de órdenes de venta
    print("\n🧪 EJECUTANDO TEST DE ÓRDENES DE VENTA:")
    test_ordenes_venta()
    
    print("\n🎉 TODOS LOS EJEMPLOS COMPLETADOS")
