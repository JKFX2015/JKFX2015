#!/usr/bin/env python3
"""
Ejemplo de uso de NINJA_OIF_Enhanced con Stop Loss y Take Profit en puntos

Este archivo muestra las diferentes formas de colocar órdenes con SL y TP:

1. MÉTODO SEGURO (RECOMENDADO): Enviar orden principal + OCO por separado
2. MÉTODO EXPERIMENTAL: Enviar todo junto (puede causar cancelaciones)

Autor: Sistema de Trading
Fecha: 2025
"""

import polars
from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def main():
    # Configurar Polars para mejor visualización
    set_polars_config(rows=20, cols=150)
    
    print("=" * 80)
    print("EJEMPLO DE USO: NINJA_OIF_Enhanced con Stop Loss y Take Profit")
    print("=" * 80)
    
    # Crear instancia del operador OIF
    oif = NinjaOIFEnhanced()
    
    # Verificar estado de NinjaTrader
    print("\n1. VERIFICACIÓN DE ESTADO")
    print("-" * 40)
    status = oif.check_ninja_status()
    if not status["ninja_trader_running"]:
        print("❌ NinjaTrader no está ejecutándose. Los ejemplos no enviarán órdenes reales.")
        print("   Los archivos OIF se crearán pero no serán procesados.")
    
    # Mostrar instrumentos disponibles
    print("\n2. INSTRUMENTOS DISPONIBLES")
    print("-" * 40)
    instruments = oif.list_available_instruments(only_active=True)
    print(instruments)
    
    print("\n" + "=" * 80)
    print("MÉTODO 1: SEGURO (RECOMENDADO) - Orden principal + OCO por separado")
    print("=" * 80)
    
    print("\n📋 PASO 1: Enviar orden principal de mercado")
    print("-" * 50)
    
    # Enviar orden principal (solo la orden de mercado)
    order_main = oif.place_market_order_with_sl_tp_points(
        asset="MNQ SEP25",
        direction="BUY",
        entry_price=20000.0,  # Precio de entrada
        stop_loss_points=-100,    # 100 puntos por debajo (SL)
        take_profit_points=200,   # 200 puntos por encima (TP)
        qty=1
    )
    
    print("✅ Orden principal enviada:")
    print(order_main)
    
    print("\n📋 PASO 2: Verificar ejecución en NinjaTrader")
    print("-" * 50)
    print("⚠️  IMPORTANTE: Debes verificar en NinjaTrader que la orden se ejecutó")
    print("   - Ve a la pestaña 'Positions' en NinjaTrader")
    print("   - Confirma que tienes una posición larga en MNQ SEP25")
    print("   - Anota el precio de ejecución real")
    
    print("\n📋 PASO 3: Enviar órdenes OCO (SL y TP)")
    print("-" * 50)
    
    # Obtener el ID de la orden principal
    order_id = order_main["order_id"][0]
    
    # Enviar órdenes OCO después de la ejecución
    oco_orders = oif.place_oco_orders(
        asset="MNQ SEP25",
        direction="BUY",  # Dirección de la posición principal
        entry_price=20000.0,  # Precio real de ejecución (ajustar según sea necesario)
        stop_loss_points=-100,
        take_profit_points=200,
        order_id=order_id,  # ID de la orden principal
        qty=1
    )
    
    print("✅ Órdenes OCO enviadas:")
    print(oco_orders)
    
    print("\n" + "=" * 80)
    print("MÉTODO 2: EXPERIMENTAL - Todo junto (puede causar cancelaciones)")
    print("=" * 80)
    
    print("\n⚠️  ADVERTENCIA: Este método envía todo junto pero puede causar cancelaciones")
    print("   si las órdenes OCO se envían antes de que la posición principal se ejecute.")
    
    # Enviar todo junto (orden principal + SL + TP)
    order_all_together = oif.place_market_order_with_sl_tp_included(
        asset="ES SEP25",
        direction="BUY",
        entry_price=4500.0,
        stop_loss_points=-50,     # 50 puntos por debajo
        take_profit_points=100,   # 100 puntos por encima
        qty=1
    )
    
    print("\n✅ Orden completa enviada (principal + SL + TP):")
    print(order_all_together)
    
    print("\n" + "=" * 80)
    print("MÉTODO 3: Orden límite con SL y TP")
    print("=" * 80)
    
    print("\n📋 Orden límite (solo orden principal)")
    print("-" * 50)
    
    # Orden límite con SL y TP calculados
    order_limit = oif.place_limit_order_with_sl_tp_points(
        asset="YM SEP25",
        direction="BUY",
        limit_price=40000.0,  # Precio límite
        stop_loss_points=-200,    # 200 puntos por debajo
        take_profit_points=400,   # 400 puntos por encima
        qty=1
    )
    
    print("✅ Orden límite enviada:")
    print(order_limit)
    
    print("\n" + "=" * 80)
    print("INFORMACIÓN ADICIONAL")
    print("=" * 80)
    
    print("\n📊 Cálculo de precios:")
    print("-" * 30)
    print("Para MNQ (tick_size=0.25, point_value=5.0):")
    print("  - 1 punto = 0.25 ticks = $1.25")
    print("  - 100 puntos = 25 ticks = $125")
    print("  - 200 puntos = 50 ticks = $250")
    
    print("\n📊 Direcciones de trading:")
    print("-" * 30)
    print("Para órdenes BUY (compra):")
    print("  - Stop Loss: puntos NEGATIVOS (por debajo del precio de entrada)")
    print("  - Take Profit: puntos POSITIVOS (por encima del precio de entrada)")
    print("\nPara órdenes SELL (venta):")
    print("  - Stop Loss: puntos POSITIVOS (por encima del precio de entrada)")
    print("  - Take Profit: puntos NEGATIVOS (por debajo del precio de entrada)")
    
    print("\n📊 Flujo recomendado:")
    print("-" * 30)
    print("1. place_market_order_with_sl_tp_points() - Enviar orden principal")
    print("2. Verificar ejecución en NinjaTrader")
    print("3. place_oco_orders() - Enviar SL y TP después de la ejecución")
    
    print("\n" + "=" * 80)
    print("ESTADO FINAL")
    print("=" * 80)
    
    # Verificar estado final
    print("\n📊 Estado de instrumentos:")
    instruments_status = oif.check_instruments_status()
    
    print("\n📊 Estado de direcciones de trading:")
    trading_status = oif.check_trading_directions_status()
    
    print("\n✅ Ejemplo completado. Revisa los archivos OIF generados en la carpeta incoming.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Error en la ejecución: {e}")
        print("   Verifica la configuración y los permisos")
