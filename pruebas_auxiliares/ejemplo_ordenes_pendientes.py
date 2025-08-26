#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejemplo de uso de las nuevas funciones de órdenes pendientes
para cuando se activa una orden a mercado

Este script demuestra cómo usar las nuevas funciones:
- place_pending_orders_for_buy_market()
- place_pending_orders_for_sell_market()
- place_pending_orders_for_market_order()

Autor: Sistema de Trading
Fecha: 2024
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def ejemplo_ordenes_pendientes_buy():
    """
    Ejemplo de órdenes pendientes para cuando se activa una orden BUY a mercado
    """
    print("=== EJEMPLO: Órdenes Pendientes para BUY a mercado ===")
    
    # Crear instancia del operador
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar que NinjaTrader esté ejecutándose
    if not oif_operator._is_ninja_trader_running():
        print("⚠ NinjaTrader 8 no está ejecutándose. Ejecutando en modo simulación...")
    
    # Simular que se ejecutó una orden BUY a mercado
    print("\n📝 Simulando orden BUY a mercado ejecutada:")
    print("   - Asset: MNQ SEP25")
    print("   - Precio de ejecución: 20000.0")
    print("   - Cantidad: 1 contrato")
    
    # Colocar órdenes pendientes para BUY
    print("\n🔄 Colocando órdenes pendientes para BUY...")
    try:
        pending_orders = oif_operator.place_pending_orders_for_buy_market(
            asset="MNQ SEP25",
            entry_price=20000.0,  # Precio real de ejecución
            stop_loss_points=-100,  # 100 puntos por debajo
            take_profit_points=200,  # 200 puntos por encima
            order_id="BUY_ORDER_123"
        )
        
        print("✅ Órdenes pendientes para BUY colocadas exitosamente:")
        print(pending_orders)
        
        print("\n📋 Resumen de órdenes colocadas:")
        print("   - BUY LIMIT: Para recomprar si el precio baja a 19975.0")
        print("   - SELL STOP: Para vender si el precio sube a 20050.0")
        
    except Exception as e:
        print(f"❌ Error al colocar órdenes pendientes: {e}")


def ejemplo_ordenes_pendientes_sell():
    """
    Ejemplo de órdenes pendientes para cuando se activa una orden SELL a mercado
    """
    print("\n=== EJEMPLO: Órdenes Pendientes para SELL a mercado ===")
    
    # Crear instancia del operador
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar que NinjaTrader esté ejecutándose
    if not oif_operator._is_ninja_trader_running():
        print("⚠ NinjaTrader 8 no está ejecutándose. Ejecutando en modo simulación...")
    
    # Simular que se ejecutó una orden SELL a mercado
    print("\n📝 Simulando orden SELL a mercado ejecutada:")
    print("   - Asset: MNQ SEP25")
    print("   - Precio de ejecución: 20000.0")
    print("   - Cantidad: 1 contrato")
    
    # Colocar órdenes pendientes para SELL
    print("\n🔄 Colocando órdenes pendientes para SELL...")
    try:
        pending_orders = oif_operator.place_pending_orders_for_sell_market(
            asset="MNQ SEP25",
            entry_price=20000.0,  # Precio real de ejecución
            stop_loss_points=100,   # 100 puntos por encima
            take_profit_points=-200, # 200 puntos por debajo
            order_id="SELL_ORDER_123"
        )
        
        print("✅ Órdenes pendientes para SELL colocadas exitosamente:")
        print(pending_orders)
        
        print("\n📋 Resumen de órdenes colocadas:")
        print("   - SELL LIMIT: Para revender si el precio sube a 20025.0")
        print("   - BUY STOP: Para recomprar si el precio baja a 19950.0")
        
    except Exception as e:
        print(f"❌ Error al colocar órdenes pendientes: {e}")


def ejemplo_funcion_unificada():
    """
    Ejemplo de la función unificada que maneja automáticamente BUY y SELL
    """
    print("\n=== EJEMPLO: Función Unificada para Órdenes Pendientes ===")
    
    # Crear instancia del operador
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar que NinjaTrader esté ejecutándose
    if not oif_operator._is_ninja_trader_running():
        print("⚠ NinjaTrader 8 no está ejecutándose. Ejecutando en modo simulación...")
    
    # Ejemplo 1: BUY
    print("\n📝 Ejemplo 1: Orden BUY a mercado ejecutada")
    try:
        pending_orders_buy = oif_operator.place_pending_orders_for_market_order(
            asset="MNQ SEP25",
            direction="BUY",
            entry_price=20000.0,
            stop_loss_points=-100,
            take_profit_points=200,
            order_id="UNIFIED_BUY_123"
        )
        
        print("✅ Órdenes pendientes para BUY (función unificada):")
        print(pending_orders_buy)
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Ejemplo 2: SELL
    print("\n📝 Ejemplo 2: Orden SELL a mercado ejecutada")
    try:
        pending_orders_sell = oif_operator.place_pending_orders_for_market_order(
            asset="MNQ SEP25",
            direction="SELL",
            entry_price=20000.0,
            stop_loss_points=100,
            take_profit_points=-200,
            order_id="UNIFIED_SELL_123"
        )
        
        print("✅ Órdenes pendientes para SELL (función unificada):")
        print(pending_orders_sell)
        
    except Exception as e:
        print(f"❌ Error: {e}")


def explicacion_tecnica():
    """
    Explicación técnica de cómo funcionan las órdenes pendientes
    """
    print("\n" + "="*80)
    print("📚 EXPLICACIÓN TÉCNICA DE ÓRDENES PENDIENTES")
    print("="*80)
    
    print("\n🎯 OBJETIVO:")
    print("   Cuando se ejecuta una orden a mercado, necesitamos colocar órdenes")
    print("   pendientes que actúen como stop loss y take profit.")
    
    print("\n📊 PARA ÓRDENES BUY a mercado:")
    print("   - BUY LIMIT como stop loss: Si el precio baja, recomprar")
    print("   - SELL STOP como take profit: Si el precio sube, vender")
    
    print("\n📊 PARA ÓRDENES SELL a mercado:")
    print("   - SELL LIMIT como stop loss: Si el precio sube, revender")
    print("   - BUY STOP como take profit: Si el precio baja, recomprar")
    
    print("\n⚙️ FUNCIONES DISPONIBLES:")
    print("   1. place_pending_orders_for_buy_market() - Solo para BUY")
    print("   2. place_pending_orders_for_sell_market() - Solo para SELL")
    print("   3. place_pending_orders_for_market_order() - Unificada (BUY/SELL)")
    
    print("\n🔧 FLUJO DE TRABAJO:")
    print("   1. Enviar orden a mercado (MARKET)")
    print("   2. Esperar ejecución en NinjaTrader")
    print("   3. Usar una de las funciones de órdenes pendientes")
    print("   4. Verificar que las órdenes se colocaron correctamente")
    
    print("\n⚠️ CONSIDERACIONES:")
    print("   - Las órdenes pendientes usan OCO (One-Cancels-Other)")
    print("   - Solo una orden se ejecutará, la otra se cancelará")
    print("   - Los precios se calculan automáticamente basándose en puntos")
    print("   - Se requiere el ID de la orden principal para tracking")


def main():
    """
    Función principal que ejecuta todos los ejemplos
    """
    print("🚀 EJEMPLO DE ÓRDENES PENDIENTES PARA NINJA TRADER 8")
    print("="*60)
    
    # Configurar Polars
    set_polars_config()
    
    # Ejecutar ejemplos
    ejemplo_ordenes_pendientes_buy()
    ejemplo_ordenes_pendientes_sell()
    ejemplo_funcion_unificada()
    explicacion_tecnica()
    
    print("\n" + "="*60)
    print("✅ EJEMPLOS COMPLETADOS")
    print("="*60)
    print("\n📝 Para usar en tu código:")
    print("""
# Después de que se ejecute una orden a mercado:
oif_operator = NinjaOIFEnhanced()

# Para BUY:
pending_orders = oif_operator.place_pending_orders_for_buy_market(
    asset="MNQ SEP25",
    entry_price=20000.0,
    stop_loss_points=-100,
    take_profit_points=200,
    order_id="MI_ORDEN_BUY"
)

# Para SELL:
pending_orders = oif_operator.place_pending_orders_for_sell_market(
    asset="MNQ SEP25",
    entry_price=20000.0,
    stop_loss_points=100,
    take_profit_points=-200,
    order_id="MI_ORDEN_SELL"
)

# Función unificada:
pending_orders = oif_operator.place_pending_orders_for_market_order(
    asset="MNQ SEP25",
    direction="BUY",  # o "SELL"
    entry_price=20000.0,
    stop_loss_points=-100,
    take_profit_points=200,
    order_id="MI_ORDEN"
)
    """)


if __name__ == "__main__":
    main()
