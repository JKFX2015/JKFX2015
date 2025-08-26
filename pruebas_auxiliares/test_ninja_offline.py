#!/usr/bin/env python3
"""
Script de prueba para simular el comportamiento cuando NinjaTrader no está ejecutándose
Este script muestra cómo el sistema maneja las órdenes cuando NinjaTrader está cerrado
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import time

def test_ninja_offline_scenario():
    """Simula el escenario donde NinjaTrader no está ejecutándose"""
    
    print("=== Prueba: Comportamiento cuando NinjaTrader NO está ejecutándose ===\n")
    
    # Configurar Polars
    set_polars_config()
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar estado inicial
    print("1. Estado inicial:")
    status = oif_operator.check_ninja_status()
    if status['ninja_trader_running']:
        print("   ✓ NinjaTrader está ejecutándose")
        print("   Para probar el escenario offline, cierre NinjaTrader y ejecute este script nuevamente")
        return
    else:
        print("   ❌ NinjaTrader NO está ejecutándose")
        print("   Perfecto para probar el comportamiento offline")
    print()
    
    # 2. Intentar enviar órdenes (debería mostrar advertencias)
    print("2. Intentando enviar órdenes con NinjaTrader cerrado:")
    
    # Orden de mercado simple
    print("\n   a) Orden de mercado simple:")
    order1 = oif_operator.place_market_order(
        asset="MNQ SEP25",
        direction="BUY",
        qty=1
    )
    print(f"   Resultado: {order1}")
    
    # Orden con SL/TP
    print("\n   b) Orden con stop loss y take profit:")
    order2 = oif_operator.place_market_order_with_sl_tp_points(
        asset="ES SEP25",
        direction="SELL",
        entry_price=4500.0,
        stop_loss_points=100,
        take_profit_points=-200
    )
    print(f"   Resultado: {order2}")
    
    # Orden usando estrategia
    print("\n   c) Orden usando estrategia predefinida:")
    order3 = oif_operator.place_order_with_strategy(
        asset="NQ SEP25",
        direction="BUY",
        strategy_name="SWING_TRADING"
    )
    print(f"   Resultado: {order3}")
    print()
    
    # 3. Verificar estado manualmente
    print("3. Verificación manual del estado:")
    if oif_operator.ensure_ninja_trader_running():
        print("   ✓ NinjaTrader está ejecutándose")
    else:
        print("   ❌ NinjaTrader no está ejecutándose")
        print("   Las órdenes se guardaron pero no serán procesadas hasta que NinjaTrader se inicie")
    print()
    
    # 4. Mostrar información de las rutas
    print("4. Información de rutas:")
    print(f"   Ruta incoming: {oif_operator.incoming_path}")
    print(f"   Ruta outgoing: {oif_operator.outgoing_path}")
    print(f"   ¿Existe incoming?: {status['paths_exist']['incoming']}")
    print(f"   ¿Existe outgoing?: {status['paths_exist']['outgoing']}")
    print()
    
    # 5. Monitoreo del estado
    print("5. Monitoreo del estado (10 segundos):")
    print("   Inicie NinjaTrader durante este monitoreo para ver el cambio de estado")
    for i in range(10):
        is_running = oif_operator._is_ninja_trader_running()
        status_icon = "✓" if is_running else "❌"
        print(f"   {status_icon} Segundo {i+1}: NinjaTrader {'ejecutándose' if is_running else 'no ejecutándose'}")
        
        # Si NinjaTrader se inicia durante el monitoreo
        if is_running and i > 0:
            print("   🎉 ¡NinjaTrader se ha iniciado! Las órdenes guardadas serán procesadas")
            break
            
        time.sleep(1)
    print()
    
    print("=== Fin de la prueba ===")
    print("\nResumen del comportamiento:")
    print("- Las órdenes se guardan en archivos OIF incluso si NinjaTrader está cerrado")
    print("- El sistema muestra advertencias claras cuando NinjaTrader no está ejecutándose")
    print("- Las órdenes guardadas se procesarán automáticamente cuando NinjaTrader se inicie")
    print("- El sistema verifica continuamente el estado de NinjaTrader")

if __name__ == "__main__":
    test_ninja_offline_scenario()
