#!/usr/bin/env python3
"""
Script para verificar ensure_ninja_trader_running
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import os

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== VERIFICACIÓN DE ensure_ninja_trader_running ===\n")
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar estado de NinjaTrader
    print("1. VERIFICACIÓN DE NINJATRADER:")
    is_running = oif_operator._is_ninja_trader_running()
    print(f"   - _is_ninja_trader_running(): {is_running}")
    
    ensure_result = oif_operator.ensure_ninja_trader_running()
    print(f"   - ensure_ninja_trader_running(): {ensure_result}")
    print()
    
    # Probar write_oif_file directamente
    print("2. PRUEBA DIRECTA DE write_oif_file:")
    test_content = "PLACE;Sim101;MNQ SEP25;BUY;1;MARKET;;;GTC;;TEST_ENSURE;;"
    
    result = oif_operator.write_oif_file(test_content, "test_ensure.txt")
    print(f"   - Resultado: {result}")
    print()
    
    # Verificar si se creó el archivo
    print("3. VERIFICACIÓN DE ARCHIVO:")
    if result:
        if os.path.exists(result):
            print(f"   - ✅ Archivo creado: {result}")
            with open(result, 'r', encoding='utf-8') as f:
                content = f.read()
            print(f"   - Contenido: {content}")
        else:
            print(f"   - ❌ Archivo no existe: {result}")
    else:
        print(f"   - ❌ write_oif_file retornó None")
    
    print("\n=== FIN VERIFICACIÓN ===")

if __name__ == "__main__":
    main()
