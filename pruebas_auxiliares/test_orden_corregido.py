#!/usr/bin/env python3
"""
Script de prueba corregido para verificar órdenes
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import time
import os

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== PRUEBA DE ORDEN CORREGIDA ===\n")
    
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
        # Usar .item() en lugar de .iloc[0]
        print(f"   - Order ID: {order['order_id'].item()}")
        print(f"   - Asset: {order['asset'].item()}")
        print(f"   - Direction: {order['direction'].item()}")
        print(f"   - Quantity: {order['qty'].item()}")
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
                file_size = os.path.getsize(file_path)
                print(f"   {i}. {file} (creado: {file_time}, tamaño: {file_size} bytes)")
                
                # Leer contenido
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                    print(f"      Contenido: {content}")
                except Exception as e:
                    print(f"      Error al leer: {e}")
                print()
        else:
            print("   - No se encontraron archivos OIF")
            print("   - Verificando permisos del directorio...")
            try:
                test_file = os.path.join(oif_operator.incoming_path, "test.txt")
                with open(test_file, 'w') as f:
                    f.write("test")
                os.remove(test_file)
                print("   - Permisos OK (se puede escribir en el directorio)")
            except Exception as e:
                print(f"   - Error de permisos: {e}")
    else:
        print("   - Directorio incoming no existe")
    
    print("=== FIN DE PRUEBA ===")
    print("\nINSTRUCCIONES:")
    print("1. Revisa NinjaTrader 8 para ver si la orden aparece")
    print("2. Verifica si la orden se ejecuta o se cancela")
    print("3. Revisa los logs de NinjaTrader para errores")
    print("4. Si la orden se cancela, revisa:")
    print("   - Horarios de mercado")
    print("   - Conectividad con el broker")
    print("   - Configuración de la cuenta Sim101")

if __name__ == "__main__":
    main()
