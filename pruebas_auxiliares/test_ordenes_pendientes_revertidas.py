#!/usr/bin/env python3
"""
Script de prueba para verificar que las órdenes pendientes han sido revertidas 
a la lógica original después de que el usuario reportó que la última modificación "no funciona"
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced
import polars as pl

def test_ordenes_pendientes_revertidas():
    """Prueba que las órdenes pendientes usen la lógica original"""
    
    print("🔍 VERIFICANDO LÓGICA ORIGINAL DE ÓRDENES PENDIENTES")
    print("=" * 60)
    
    # Inicializar el operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # Configuración de prueba
    asset = "MNQ SEP25"
    entry_price = 20000.0
    stop_loss_points = 100
    take_profit_points = 200
    order_id = "TEST_REVERT_123"
    
    print(f"📊 Configuración de prueba:")
    print(f"   Asset: {asset}")
    print(f"   Precio de entrada: {entry_price}")
    print(f"   Stop Loss points: {stop_loss_points}")
    print(f"   Take Profit points: {take_profit_points}")
    print(f"   Order ID: {order_id}")
    print()
    
    # Prueba 1: Órdenes pendientes para BUY market
    print("🟢 PRUEBA 1: Órdenes pendientes para BUY market")
    print("-" * 40)
    
    try:
        pending_orders_buy = oif_operator.place_pending_orders_for_buy_market(
            asset=asset,
            entry_price=entry_price,
            stop_loss_points=stop_loss_points,
            take_profit_points=take_profit_points,
            order_id=f"{order_id}_BUY"
        )
        
        print("✅ Órdenes pendientes para BUY creadas exitosamente")
        print("📋 Detalles de las órdenes:")
        
        for row in pending_orders_buy.iter_rows(named=True):
            print(f"   - Pending ID: {row['pending_id']}")
            print(f"   - Dirección principal: {row['direction']}")
            print(f"   - Precio de entrada: {row['entry_price']}")
            print(f"   - Stop Loss price: {row['stop_loss_price']}")
            print(f"   - Take Profit price: {row['take_profit_price']}")
            print(f"   - BUY LIMIT order ID: {row['buy_limit_order_id']}")
            print(f"   - SELL STOP order ID: {row['sell_stop_order_id']}")
            print()
            
            # Verificar que los IDs de orden reflejen la lógica original
            assert "BUY_LIMIT" in row['buy_limit_order_id'], "❌ Error: Debe ser BUY_LIMIT para stop loss"
            assert "SELL_STOP" in row['sell_stop_order_id'], "❌ Error: Debe ser SELL_STOP para take profit"
            print("✅ Verificación de IDs de orden: CORRECTO")
            
    except Exception as e:
        print(f"❌ Error en prueba BUY: {e}")
        return False
    
    # Prueba 2: Órdenes pendientes para SELL market
    print("🔴 PRUEBA 2: Órdenes pendientes para SELL market")
    print("-" * 40)
    
    try:
        pending_orders_sell = oif_operator.place_pending_orders_for_sell_market(
            asset=asset,
            entry_price=entry_price,
            stop_loss_points=stop_loss_points,
            take_profit_points=-take_profit_points,  # Negativo para SELL
            order_id=f"{order_id}_SELL"
        )
        
        print("✅ Órdenes pendientes para SELL creadas exitosamente")
        print("📋 Detalles de las órdenes:")
        
        for row in pending_orders_sell.iter_rows(named=True):
            print(f"   - Pending ID: {row['pending_id']}")
            print(f"   - Dirección principal: {row['direction']}")
            print(f"   - Precio de entrada: {row['entry_price']}")
            print(f"   - Stop Loss price: {row['stop_loss_price']}")
            print(f"   - Take Profit price: {row['take_profit_price']}")
            print(f"   - SELL LIMIT order ID: {row['sell_limit_order_id']}")
            print(f"   - BUY STOP order ID: {row['buy_stop_order_id']}")
            print()
            
            # Verificar que los IDs de orden reflejen la lógica original
            assert "SELL_LIMIT" in row['sell_limit_order_id'], "❌ Error: Debe ser SELL_LIMIT para stop loss"
            assert "BUY_STOP" in row['buy_stop_order_id'], "❌ Error: Debe ser BUY_STOP para take profit"
            print("✅ Verificación de IDs de orden: CORRECTO")
            
    except Exception as e:
        print(f"❌ Error en prueba SELL: {e}")
        return False
    
    # Prueba 3: Función unificada
    print("🔄 PRUEBA 3: Función unificada place_pending_orders_for_market_order")
    print("-" * 40)
    
    try:
        # Probar con dirección BUY
        pending_orders_unified_buy = oif_operator.place_pending_orders_for_market_order(
            asset=asset,
            entry_price=entry_price,
            direction="BUY",
            stop_loss_points=stop_loss_points,
            take_profit_points=take_profit_points,
            order_id=f"{order_id}_UNIFIED_BUY"
        )
        
        print("✅ Función unificada BUY ejecutada exitosamente")
        
        # Probar con dirección SELL
        pending_orders_unified_sell = oif_operator.place_pending_orders_for_market_order(
            asset=asset,
            entry_price=entry_price,
            direction="SELL",
            stop_loss_points=stop_loss_points,
            take_profit_points=take_profit_points,
            order_id=f"{order_id}_UNIFIED_SELL"
        )
        
        print("✅ Función unificada SELL ejecutada exitosamente")
        
    except Exception as e:
        print(f"❌ Error en función unificada: {e}")
        return False
    
    print()
    print("🎯 RESUMEN DE LA LÓGICA ORIGINAL RESTAURADA:")
    print("=" * 60)
    print("📈 Para órdenes BUY a mercado:")
    print("   - Stop Loss: BUY LIMIT (recomprar si el precio baja)")
    print("   - Take Profit: SELL STOP (vender si el precio sube)")
    print()
    print("📉 Para órdenes SELL a mercado:")
    print("   - Stop Loss: SELL LIMIT (revender si el precio sube)")
    print("   - Take Profit: BUY STOP (recomprar si el precio baja)")
    print()
    print("✅ TODAS LAS PRUEBAS COMPLETADAS EXITOSAMENTE")
    print("✅ LÓGICA ORIGINAL RESTAURADA CORRECTAMENTE")
    
    return True

if __name__ == "__main__":
    success = test_ordenes_pendientes_revertidas()
    if success:
        print("\n🎉 ¡REVERTIDO EXITOSAMENTE! Las órdenes pendientes ahora usan la lógica original.")
    else:
        print("\n❌ Error durante la verificación de la reversión.")
        sys.exit(1)
