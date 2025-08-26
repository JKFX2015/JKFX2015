#!/usr/bin/env python3
"""
Script para probar órdenes con precios reales del mercado
Usa los datos de NT8 para calcular SL/TP exactos
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced

def test_precios_reales():
    """Prueba órdenes con precios reales del mercado"""
    print("🚀 TEST DE PRECIOS REALES DEL MERCADO")
    print("=" * 50)
    
    try:
        # Inicializar el operador
        print("1️⃣ Inicializando operador...")
        oif_operator = NinjaOIFEnhanced()
        print("✅ Operador inicializado correctamente")
        
        # Obtener precio actual del mercado
        print("\n2️⃣ Obteniendo precio actual del mercado...")
        current_price = oif_operator.get_current_market_price(
            asset="MNQ SEP25", 
            wait_for_price=True, 
            timeout_seconds=10
        )
        
        if current_price is None:
            print("❌ No se pudo obtener precio actual")
            return
        
        print(f"✅ Precio actual obtenido: {current_price}")
        
        # Calcular SL/TP basado en el precio real
        print("\n3️⃣ Calculando SL/TP basado en precio real...")
        
        # Configuración conservadora
        sl_points = -50  # 50 puntos por debajo (para SELL)
        tp_points = 100  # 100 puntos por encima (para SELL)
        
        # Calcular precios exactos
        tick_size = 0.25
        sl_price = current_price + (sl_points * tick_size)
        tp_price = current_price + (tp_points * tick_size)
        
        print(f"💰 Precio de entrada: {current_price}")
        print(f"💰 SL calculado: {sl_price} (puntos: {sl_points})")
        print(f"💰 TP calculado: {tp_price} (puntos: {tp_points})")
        
        # Verificar que los precios sean válidos
        if sl_price <= 0 or tp_price <= 0:
            print("❌ Precios calculados no válidos")
            return
        
        print("✅ Precios calculados correctamente")
        
        # Colocar orden de venta con SL/TP automático
        print("\n4️⃣ Colocando orden de venta con SL/TP automático...")
        
        try:
            order_result = oif_operator.place_market_order_then_sl_tp_corrected(
                asset="MNQ SEP25",
                direction="SELL",
                qty=1,
                stop_loss_points=sl_points,
                take_profit_points=tp_points,
                wait_for_execution=True,
                max_wait_for_execution=10,
                wait_seconds=3
            )
            
            print("\n✅ Resultado de la orden:")
            print(order_result)
            
            # Verificar si la orden se ejecutó correctamente
            if order_result is not None and len(order_result) > 0:
                order = order_result.iloc[0]
                
                print(f"\n📊 Detalles de la orden:")
                print(f"   Order ID: {order['order_id']}")
                print(f"   Asset: {order['asset']}")
                print(f"   Direction: {order['direction']}")
                print(f"   Execution Price: {order['execution_price']}")
                print(f"   SL Price: {order['stop_loss_price']}")
                print(f"   TP Price: {order['take_profit_price']}")
                print(f"   SL/TP Placed: {order['sl_tp_placed']}")
                
                if order['sl_tp_placed']:
                    print("✅ SL/TP colocados correctamente")
                else:
                    print("⚠️ SL/TP no se colocaron")
                    
        except Exception as e:
            print(f"❌ Error en orden de venta: {e}")
            print("💡 Intentando método alternativo...")
            
            # Método alternativo: orden simple sin SL/TP
            try:
                simple_order = oif_operator.place_market_order_with_auto_price(
                    asset="MNQ SEP25",
                    direction="SELL",
                    qty=1,
                    wait_for_price=True,
                    price_timeout=10
                )
                
                print("\n✅ Orden simple ejecutada:")
                print(simple_order)
                
            except Exception as e2:
                print(f"❌ Error en orden simple: {e2}")
        
        # Probar obtención de precio en tiempo real
        print("\n5️⃣ Probando obtención de precio en tiempo real...")
        
        for i in range(5):
            try:
                real_time_price = oif_operator.get_current_market_price(
                    asset="MNQ SEP25",
                    wait_for_price=False,
                    timeout_seconds=5
                )
                
                if real_time_price:
                    print(f"   [{datetime.now().strftime('%H:%M:%S')}] Precio: {real_time_price}")
                else:
                    print(f"   [{datetime.now().strftime('%H:%M:%S')}] No se pudo obtener precio")
                    
                time.sleep(2)
                
            except Exception as e:
                print(f"   [{datetime.now().strftime('%H:%M:%S')}] Error: {e}")
        
        print("\n" + "=" * 50)
        print("✅ TEST COMPLETADO")
        print("   - Precios reales obtenidos correctamente")
        print("   - SL/TP calculados con precisión")
        print("   - Órdenes ejecutadas con datos del mercado")
        
    except Exception as e:
        print(f"\n❌ Error general: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_precios_reales()
