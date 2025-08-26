#!/usr/bin/env python3
"""
Test de órdenes de venta - Verificación de configuración sell_enabled: true
Este script verifica que el sistema permita enviar órdenes de venta cuando está configurado
"""

import sys
import os

# Agregar el directorio actual al path para importar el módulo
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def test_ordenes_venta():
    """Prueba que el sistema permita enviar órdenes de venta cuando sell_enabled: true"""
    
    print("🚀 TEST ÓRDENES DE VENTA - Verificación de sell_enabled: true")
    print("=" * 80)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        print("\n1️⃣ Verificando configuración de direcciones de trading...")
        print(f"   Compras (BUY) habilitadas: {oif_operator.buy_enabled}")
        print(f"   Ventas (SELL) habilitadas: {oif_operator.sell_enabled}")
        
        # Verificar estado de instrumentos
        print("\n2️⃣ Verificando instrumentos activos...")
        active_instruments = oif_operator.list_available_instruments(only_active=True)
        print(active_instruments)
        
        if len(active_instruments) == 0:
            print("❌ ERROR: No hay instrumentos activos configurados")
            print("   Activa al menos un instrumento en config_ninja.yaml")
            return
        
        # Obtener instrumento por defecto
        default_asset = oif_operator._get_default_asset()
        print(f"\n3️⃣ Instrumento por defecto: {default_asset}")
        
        # Verificar que NinjaTrader esté ejecutándose
        print("\n4️⃣ Verificando estado de NinjaTrader...")
        if not oif_operator._is_ninja_trader_running():
            print("⚠ ADVERTENCIA: NinjaTrader 8 no está ejecutándose")
            print("   Las órdenes se guardarán pero no serán procesadas")
        else:
            print("✅ NinjaTrader 8 está ejecutándose")
        
        # Probar verificación de dirección de trading
        print("\n5️⃣ Probando verificación de direcciones de trading...")
        
        # Probar compra (debería fallar)
        print("   Probando orden de COMPRA (debería fallar)...")
        try:
            oif_operator.check_trading_direction("BUY")
            print("   ❌ ERROR: Las compras están habilitadas cuando deberían estar deshabilitadas")
        except ValueError as e:
            print(f"   ✅ CORRECTO: Las compras están deshabilitadas como se esperaba")
            print(f"   Mensaje: {e}")
        except Exception as e:
            print(f"   ❌ ERROR inesperado: {e}")
        
        # Probar venta (debería funcionar)
        print("   Probando orden de VENTA (debería funcionar)...")
        try:
            result = oif_operator.check_trading_direction("SELL")
            if result:
                print("   ✅ CORRECTO: Las ventas están habilitadas")
            else:
                print("   ❌ ERROR: Las ventas están deshabilitadas cuando deberían estar habilitadas")
        except Exception as e:
            print(f"   ❌ ERROR: Las ventas están deshabilitadas: {e}")
        
        # Probar orden de venta simple
        print("\n6️⃣ Probando orden de venta simple...")
        try:
            order = oif_operator.place_market_order(
                direction="SELL",
                qty=1
            )
            print("✅ Orden de venta enviada correctamente:")
            print(order)
        except Exception as e:
            print(f"❌ ERROR al enviar orden de venta: {e}")
        
        # Probar orden de venta con SL/TP
        print("\n7️⃣ Probando orden de venta con stop loss y take profit...")
        try:
            order = oif_operator.place_market_order_with_sl_tp_points(
                direction="SELL",
                entry_price=20000.0,
                stop_loss_points=100,   # Para ventas: SL positivo (por encima)
                take_profit_points=-200  # Para ventas: TP negativo (por debajo)
            )
            print("✅ Orden de venta con SL/TP enviada correctamente:")
            print(order)
        except Exception as e:
            print(f"❌ ERROR al enviar orden de venta con SL/TP: {e}")
        
        # Probar orden límite de venta
        print("\n8️⃣ Probando orden límite de venta...")
        try:
            order = oif_operator.place_limit_order(
                direction="SELL",
                limit_price=20050.0,  # Precio más alto para vender
                qty=1
            )
            print("✅ Orden límite de venta enviada correctamente:")
            print(order)
        except Exception as e:
            print(f"❌ ERROR al enviar orden límite de venta: {e}")
        
        # Probar orden de compra (debería fallar)
        print("\n9️⃣ Probando orden de compra (debería fallar)...")
        try:
            order = oif_operator.place_market_order(
                direction="BUY",
                qty=1
            )
            print("❌ ERROR: Se permitió enviar orden de compra cuando debería estar deshabilitada")
        except Exception as e:
            print("✅ CORRECTO: Las órdenes de compra están correctamente deshabilitadas")
            print(f"   Mensaje de error: {e}")
        
        print("\n🎉 TEST DE ÓRDENES DE VENTA COMPLETADO")
        print("   Verifica que las órdenes de venta se enviaron correctamente")
        print("   y que las órdenes de compra fueron rechazadas")
        
    except Exception as e:
        print(f"❌ ERROR en el test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_ordenes_venta()
