#!/usr/bin/env python3
"""
Test Básico - Verificación paso a paso
=====================================

Script básico para probar el envío de órdenes.
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def main():
    # Configurar Polars
    set_polars_config()
    
    # Crear instancia
    oif = NinjaOIFEnhanced()
    
    print("🚀 TEST BÁSICO")
    print("=" * 30)
    
    # 1. Probar orden simple sin OCO
    print("\n1️⃣ Probando orden simple...")
    
    try:
        order_simple = oif.place_market_order(
            asset="ES SEP25",
            direction="BUY",
            qty=1
        )
        print("✅ Orden simple enviada:")
        print(order_simple)
    except Exception as e:
        print(f"❌ Error en orden simple: {e}")
    
    # 2. Probar orden con SL/TP (sin OCO automático)
    print("\n2️⃣ Probando orden con SL/TP (sin OCO automático)...")
    
    try:
        order_sl_tp = oif.place_market_order_with_sl_tp_points(
            asset="ES SEP25",
            direction="BUY",
            entry_price=4500.0,
            stop_loss_points=-50,
            take_profit_points=100
        )
        print("✅ Orden con SL/TP enviada:")
        print(order_sl_tp)
    except Exception as e:
        print(f"❌ Error en orden con SL/TP: {e}")
    
    # 3. Probar orden con OCO automático
    print("\n3️⃣ Probando orden con OCO automático...")
    
    try:
        order_auto_oco = oif.place_market_order_with_auto_oco(
            asset="ES SEP25",
            direction="BUY",
            entry_price=4500.0,
            stop_loss_points=-50,
            take_profit_points=100,
            oco_delay_ms=2
        )
        print("✅ Orden con OCO automático enviada:")
        print(order_auto_oco)
    except Exception as e:
        print(f"❌ Error en orden con OCO automático: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n✅ Test básico completado")

if __name__ == "__main__":
    main()
