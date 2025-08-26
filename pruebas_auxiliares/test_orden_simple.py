#!/usr/bin/env python3
"""
Script simple para probar órdenes y verificar problemas de cancelación
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import time
import os

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== PRUEBA DE ORDEN SIMPLE ===\n")
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar estado
    print("Estado de NinjaTrader:")
    status = oif_operator.check_ninja_status()
    print(f"   - Ejecutándose: {status['ninja_trader_running']}")
    print(f"   - Rutas existentes: {status['paths_exist']}")
    print()
    
    # Probar orden simple sin SL/TP
    print("Enviando orden simple (sin SL/TP):")
    try:
        order = oif_operator.place_market_order(
            asset="MNQ SEP25",
            direction="BUY",
            qty=1
        )
        print("✅ Orden simple enviada")
        print(f"   - Order ID: {order['order_id'].iloc[0]}")
        print(f"   - Asset: {order['asset'].iloc[0]}")
        print(f"   - Direction: {order['direction'].iloc[0]}")
        print(f"   - Quantity: {order['qty'].iloc[0]}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()
    
    # Esperar un momento
    print("Esperando 3 segundos...")
    time.sleep(3)
    
    # Verificar archivos generados
    print("Verificando archivos OIF:")
    if os.path.exists(oif_operator.incoming_path):
        files = [f for f in os.listdir(oif_operator.incoming_path) if f.endswith('.txt')]
        print(f"   - Archivos encontrados: {len(files)}")
        
        if files:
            # Mostrar los últimos 3 archivos
            files.sort(key=lambda x: os.path.getctime(os.path.join(oif_operator.incoming_path, x)), reverse=True)
            for i, file in enumerate(files[:3], 1):
                file_path = os.path.join(oif_operator.incoming_path, file)
                file_time = time.ctime(os.path.getctime(file_path))
                print(f"   {i}. {file} (creado: {file_time})")
                
                # Leer contenido
                try:
                    with open(file_path, 'r') as f:
                        content = f.read().strip()
                    print(f"      Contenido: {content}")
                except Exception as e:
                    print(f"      Error al leer: {e}")
                print()
    else:
        print("   - Directorio incoming no existe")
    
    print("=== FIN DE PRUEBA ===")
    print("\nINSTRUCCIONES:")
    print("1. Revisa NinjaTrader 8 para ver si la orden aparece")
    print("2. Verifica si la orden se ejecuta o se cancela")
    print("3. Revisa los logs de NinjaTrader para errores")

if __name__ == "__main__":
    main()
