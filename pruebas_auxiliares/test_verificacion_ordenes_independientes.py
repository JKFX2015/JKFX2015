#!/usr/bin/env python3
"""
Script de verificación para órdenes independientes sin oco_id
Verifica que las órdenes de SL y TP se envían correctamente y no se cancelan
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced

def test_ordenes_independientes():
    """Prueba las órdenes independientes sin oco_id"""
    
    print("=" * 60)
    print("VERIFICACIÓN DE ÓRDENES INDEPENDIENTES SIN OCO_ID")
    print("=" * 60)
    
    try:
        # Inicializar el operador OIF
        oif_operator = NinjaOIFEnhanced()
        
        print(f"📁 Directorio de entrada: {oif_operator.incoming_path}")
        print(f"✅ NinjaTrader 8 está ejecutándose: {oif_operator._is_ninja_trader_running()}")
        
        # Configuración de prueba
        asset = "MNQ SEP25"
        entry_price = 20000.0
        stop_loss_points = -100  # 100 puntos por debajo
        take_profit_points = 200  # 200 puntos por encima
        order_id = f"TEST_INDEP_{int(time.time())}"
        
        print(f"\n📊 Configuración de prueba:")
        print(f"   Asset: {asset}")
        print(f"   Precio de entrada: {entry_price}")
        print(f"   Stop Loss: {stop_loss_points} puntos")
        print(f"   Take Profit: {take_profit_points} puntos")
        print(f"   Order ID: {order_id}")
        
        # Obtener información del instrumento
        instrument_info = oif_operator._get_instrument_info(asset)
        print(f"\n📋 Información del instrumento:")
        print(f"   Tick Size: {instrument_info.get('tick_size', 'N/A')}")
        print(f"   Point Value: {instrument_info.get('point_value', 'N/A')}")
        
        # Calcular precios
        stop_loss_price = oif_operator._calculate_price_from_points(
            entry_price, stop_loss_points, "BUY", instrument_info
        )
        take_profit_price = oif_operator._calculate_price_from_points(
            entry_price, take_profit_points, "BUY", instrument_info
        )
        
        print(f"\n💰 Precios calculados:")
        print(f"   Stop Loss Price: {stop_loss_price}")
        print(f"   Take Profit Price: {take_profit_price}")
        
        # Probar órdenes pendientes para compra
        print(f"\n🔄 Enviando órdenes pendientes para BUY...")
        
        pending_orders = oif_operator.place_pending_orders_for_buy_market(
            asset=asset,
            entry_price=entry_price,
            stop_loss_points=stop_loss_points,
            take_profit_points=take_profit_points,
            order_id=order_id
        )
        
        print(f"✅ Órdenes enviadas exitosamente")
        print(f"\n📋 Información de órdenes pendientes:")
        print(pending_orders)
        
        # Verificar archivos OIF creados
        print(f"\n📁 Verificando archivos OIF creados...")
        
        # Buscar archivos recientes en el directorio de entrada
        import glob
        oif_files = glob.glob(os.path.join(oif_operator.incoming_path, "*.txt"))
        
        # Ordenar por fecha de modificación (más recientes primero)
        oif_files.sort(key=os.path.getmtime, reverse=True)
        
        print(f"📂 Archivos OIF encontrados (últimos 5):")
        for i, file_path in enumerate(oif_files[:5]):
            mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
            file_size = os.path.getsize(file_path)
            print(f"   {i+1}. {os.path.basename(file_path)}")
            print(f"      Modificado: {mod_time}")
            print(f"      Tamaño: {file_size} bytes")
            
            # Leer contenido del archivo
            try:
                with open(file_path, 'r') as f:
                    content = f.read().strip()
                    print(f"      Contenido: {content}")
                    
                    # Verificar si tiene oco_id vacío
                    if 'oco_id' in content:
                        parts = content.split(';')
                        if len(parts) >= 9:  # oco_id está en la posición 8
                            oco_id_value = parts[8]
                            if oco_id_value == "":
                                print(f"      ✅ oco_id está vacío (correcto)")
                            else:
                                print(f"      ❌ oco_id no está vacío: '{oco_id_value}'")
                    
            except Exception as e:
                print(f"      ❌ Error leyendo archivo: {e}")
            print()
        
        print("=" * 60)
        print("VERIFICACIÓN COMPLETADA")
        print("=" * 60)
        print("📝 Instrucciones para verificar en NinjaTrader 8:")
        print("1. Abre NinjaTrader 8")
        print("2. Ve a la pestaña 'Orders'")
        print("3. Busca las órdenes con IDs que contengan 'TEST_INDEP'")
        print("4. Verifica que:")
        print("   - Las órdenes aparecen como 'Working' (no 'Cancelled')")
        print("   - La columna 'OCO' está vacía (no muestra 'PENDING_')")
        print("   - Las órdenes permanecen activas")
        print("5. Si las órdenes se cancelan, el problema persiste")
        print("6. Si las órdenes permanecen activas, la solución funciona")
        
    except Exception as e:
        print(f"❌ Error durante la verificación: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ordenes_independientes()
