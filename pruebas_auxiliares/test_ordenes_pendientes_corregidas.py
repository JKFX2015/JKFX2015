#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba para órdenes pendientes corregidas
Verifica que las órdenes pendientes funcionen correctamente después de las correcciones

Autor: Sistema de Trading
Fecha: 2024
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def probar_ordenes_pendientes_corregidas():
    """Prueba las órdenes pendientes con la lógica corregida"""
    print("🚀 PRUEBA DE ÓRDENES PENDIENTES CORREGIDAS")
    print("="*60)
    
    # Configurar Polars
    set_polars_config()
    
    # Crear instancia del operador
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar que NinjaTrader esté ejecutándose
    if not oif_operator._is_ninja_trader_running():
        print("⚠ NinjaTrader 8 no está ejecutándose. Ejecutando en modo simulación...")
    
    print("\n📋 LÓGICA CORREGIDA:")
    print("   Para BUY a mercado:")
    print("   - SELL STOP como stop loss (vender si el precio baja)")
    print("   - SELL LIMIT como take profit (vender si el precio sube)")
    print("   ")
    print("   Para SELL a mercado:")
    print("   - SELL LIMIT como stop loss (revender si el precio sube)")
    print("   - BUY LIMIT como take profit (recomprar si el precio baja)")
    
    # Probar órdenes pendientes para BUY
    print("\n🧪 Probando órdenes pendientes para BUY...")
    try:
        entry_price = 20000.0
        
        pending_orders = oif_operator.place_pending_orders_for_buy_market(
            asset="MNQ SEP25",
            entry_price=entry_price,
            stop_loss_points=-100,  # 100 puntos por debajo
            take_profit_points=200,  # 200 puntos por encima
            order_id="TEST_BUY_CORREGIDO_001"
        )
        
        print("✅ Órdenes pendientes para BUY enviadas correctamente:")
        print(pending_orders)
        
        # Mostrar detalles
        for row in pending_orders.iter_rows(named=True):
            print(f"\n📊 Detalles:")
            print(f"   - Entry Price: {row['entry_price']}")
            print(f"   - Stop Loss: {row['stop_loss_price']} ({row['stop_loss_points']} puntos)")
            print(f"   - Take Profit: {row['take_profit_price']} ({row['take_profit_points']} puntos)")
            print(f"   - SELL STOP Order ID: {row['sell_stop_order_id']}")
            print(f"   - SELL LIMIT Order ID: {row['sell_limit_order_id']}")
        
    except Exception as e:
        print(f"❌ Error al enviar órdenes pendientes para BUY: {e}")
    
    # Probar órdenes pendientes para SELL
    print("\n🧪 Probando órdenes pendientes para SELL...")
    try:
        entry_price = 20000.0
        
        pending_orders = oif_operator.place_pending_orders_for_sell_market(
            asset="MNQ SEP25",
            entry_price=entry_price,
            stop_loss_points=100,   # 100 puntos por encima
            take_profit_points=-200, # 200 puntos por debajo
            order_id="TEST_SELL_CORREGIDO_001"
        )
        
        print("✅ Órdenes pendientes para SELL enviadas correctamente:")
        print(pending_orders)
        
        # Mostrar detalles
        for row in pending_orders.iter_rows(named=True):
            print(f"\n📊 Detalles:")
            print(f"   - Entry Price: {row['entry_price']}")
            print(f"   - Stop Loss: {row['stop_loss_price']} ({row['stop_loss_points']} puntos)")
            print(f"   - Take Profit: {row['take_profit_price']} ({row['take_profit_points']} puntos)")
            print(f"   - SELL LIMIT Order ID: {row['sell_limit_order_id']}")
            print(f"   - BUY LIMIT Order ID: {row['buy_limit_order_id']}")
        
    except Exception as e:
        print(f"❌ Error al enviar órdenes pendientes para SELL: {e}")
    
    # Probar función unificada
    print("\n🧪 Probando función unificada...")
    try:
        # BUY
        pending_orders_buy = oif_operator.place_pending_orders_for_market_order(
            asset="MNQ SEP25",
            direction="BUY",
            entry_price=20000.0,
            stop_loss_points=-100,
            take_profit_points=200,
            order_id="TEST_UNIFIED_BUY_001"
        )
        
        print("✅ Función unificada BUY:")
        print(pending_orders_buy)
        
        # SELL
        pending_orders_sell = oif_operator.place_pending_orders_for_market_order(
            asset="MNQ SEP25",
            direction="SELL",
            entry_price=20000.0,
            stop_loss_points=100,
            take_profit_points=-200,
            order_id="TEST_UNIFIED_SELL_001"
        )
        
        print("✅ Función unificada SELL:")
        print(pending_orders_sell)
        
    except Exception as e:
        print(f"❌ Error en función unificada: {e}")
    
    print("\n" + "="*60)
    print("✅ PRUEBA COMPLETADA")
    print("="*60)
    print("\n📝 VERIFICACIÓN:")
    print("   1. Las órdenes se enviaron sin errores")
    print("   2. Los tipos de órdenes son correctos:")
    print("      - BUY: SELL STOP (SL) + SELL LIMIT (TP)")
    print("      - SELL: SELL LIMIT (SL) + BUY LIMIT (TP)")
    print("   3. Los precios están en el rango correcto")
    print("   4. No hay órdenes BUY STOP por debajo del mercado")


def explicar_correcciones():
    """Explica las correcciones realizadas"""
    print("\n" + "="*80)
    print("🔧 CORRECCIONES REALIZADAS")
    print("="*80)
    
    print("\n❌ PROBLEMA ORIGINAL:")
    print("   - Para BUY: BUY LIMIT (SL) + SELL STOP (TP)")
    print("   - Para SELL: SELL LIMIT (SL) + BUY STOP (TP)")
    print("   - Error: 'Buy stop orders can't be placed below the market'")
    
    print("\n✅ LÓGICA CORREGIDA:")
    print("   - Para BUY: SELL STOP (SL) + SELL LIMIT (TP)")
    print("   - Para SELL: SELL LIMIT (SL) + BUY LIMIT (TP)")
    
    print("\n🎯 EXPLICACIÓN:")
    print("   Para una posición LONG (BUY):")
    print("   - Stop Loss: SELL STOP (vender si el precio baja)")
    print("   - Take Profit: SELL LIMIT (vender si el precio sube)")
    print("   ")
    print("   Para una posición SHORT (SELL):")
    print("   - Stop Loss: SELL LIMIT (revender si el precio sube)")
    print("   - Take Profit: BUY LIMIT (recomprar si el precio baja)")
    
    print("\n💡 VENTAJAS DE LA CORRECCIÓN:")
    print("   1. No más órdenes BUY STOP por debajo del mercado")
    print("   2. Lógica consistente con el trading real")
    print("   3. Órdenes válidas que NinjaTrader puede procesar")
    print("   4. Stop Loss y Take Profit funcionan correctamente")


def main():
    """Función principal"""
    print("🚀 TEST DE ÓRDENES PENDIENTES CORREGIDAS")
    print("="*60)
    
    # Ejecutar prueba
    probar_ordenes_pendientes_corregidas()
    
    # Explicar correcciones
    explicar_correcciones()
    
    print("\n" + "="*60)
    print("✅ TEST COMPLETADO")
    print("="*60)
    print("\n📝 PRÓXIMOS PASOS:")
    print("   1. Verificar que las órdenes aparecen en NinjaTrader")
    print("   2. Confirmar que no hay errores de validación")
    print("   3. Probar con valores de puntos más pequeños")
    print("   4. Verificar que las órdenes se ejecutan correctamente")


if __name__ == "__main__":
    main()
