#!/usr/bin/env python3
"""
Test con precio real del mercado (23253)
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def test_precio_real():
    """
    Test con precio real del mercado
    """
    print("🧪 TEST CON PRECIO REAL DEL MERCADO (23253)")
    print("=" * 60)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # Test: Orden de VENTA con precio real
        print("\n1️⃣ Test: Orden de VENTA con precio real (23253)")
        print("   Posición: SELL (vendemos)")
        print("   Precio actual: 23253")
        print("   SL: +50 puntos (por encima)")
        print("   TP: -100 puntos (por debajo)")
        
        try:
            order = oif_operator.place_market_order_then_sl_tp_corrected(
                asset="MNQ SEP25",
                direction="SELL",
                stop_loss_points=50,  # Conservador
                take_profit_points=-100,  # Conservador
                wait_seconds=2.0,
                max_wait_for_execution=5.0
            )
            
            print("\n✅ Orden con precio real exitosa:")
            print(order)
            
        except Exception as e:
            print(f"❌ Error en orden con precio real: {e}")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETADO")
        
    except Exception as e:
        print(f"\n❌ Error en test: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_precio_real()
