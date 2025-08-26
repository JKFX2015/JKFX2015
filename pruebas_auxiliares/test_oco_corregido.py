#!/usr/bin/env python3
"""
Test del método corregido de órdenes OCO
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def test_oco_corregido():
    """
    Test del método corregido de órdenes OCO
    """
    print("🧪 TEST DEL MÉTODO CORREGIDO DE ÓRDENES OCO")
    print("=" * 60)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # Test 1: Orden de VENTA con órdenes OCO corregidas
        print("\n1️⃣ Test: Orden de VENTA con órdenes OCO corregidas")
        print("   Posición: SELL (vendemos)")
        print("   SL: +25 puntos (por encima)")
        print("   TP: -50 puntos (por debajo)")
        print("   Órdenes OCO esperadas: BUY para cerrar posición")
        
        entry_price = 20000.0
        
        try:
            oco_orders = oif_operator.place_oco_orders_corrected(
                asset="MNQ SEP25",
                direction="SELL",
                entry_price=entry_price,
                stop_loss_points=25,  # Por encima para cerrar venta
                take_profit_points=-50,  # Por debajo para cerrar venta
                qty=1,
                order_id="TEST_SELL_1"
            )
            
            print("\n✅ Órdenes OCO para VENTA exitosas:")
            print(oco_orders)
            
        except Exception as e:
            print(f"❌ Error en órdenes OCO para VENTA: {e}")
        
        # Test 2: Orden de COMPRA con órdenes OCO corregidas
        print("\n2️⃣ Test: Orden de COMPRA con órdenes OCO corregidas")
        print("   Posición: BUY (compramos)")
        print("   SL: -25 puntos (por debajo)")
        print("   TP: +50 puntos (por encima)")
        print("   Órdenes OCO esperadas: SELL para cerrar posición")
        
        try:
            oco_orders = oif_operator.place_oco_orders_corrected(
                asset="MNQ SEP25",
                direction="BUY",
                entry_price=entry_price,
                stop_loss_points=-25,  # Por debajo para cerrar compra
                take_profit_points=50,  # Por encima para cerrar compra
                qty=1,
                order_id="TEST_BUY_1"
            )
            
            print("\n✅ Órdenes OCO para COMPRA exitosas:")
            print(oco_orders)
            
        except Exception as e:
            print(f"❌ Error en órdenes OCO para COMPRA: {e}")
        
        # Test 3: Flujo completo corregido
        print("\n3️⃣ Test: Flujo completo corregido (orden de venta)")
        print("   Método: place_market_order_then_sl_tp_corrected")
        
        try:
            order = oif_operator.place_market_order_then_sl_tp_corrected(
                asset="MNQ SEP25",
                direction="SELL",
                stop_loss_points=25,  # Conservador
                take_profit_points=-50,  # Conservador
                wait_seconds=2.0,
                max_wait_for_execution=5.0
            )
            
            print("\n✅ Flujo completo exitoso:")
            print(order)
            
        except Exception as e:
            print(f"❌ Error en flujo completo: {e}")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETADO")
        
    except Exception as e:
        print(f"\n❌ Error en test: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_oco_corregido()
