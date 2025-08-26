#!/usr/bin/env python3
"""
Ejemplo de uso de verificación de estado de NinjaTrader 8
Este script muestra cómo verificar que NinjaTrader esté ejecutándose antes de enviar órdenes
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import time

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== Ejemplo de Verificación de Estado de NinjaTrader 8 ===\n")
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # 1. Verificar estado inicial
    print("1. Verificación inicial del estado:")
    status = oif_operator.check_ninja_status()
    print(f"   Estado: {status['ninja_trader_running']}")
    print(f"   Rutas existentes: {status['paths_exist']}")
    print()
    
    # 2. Intentar enviar una orden (se verificará automáticamente)
    print("2. Intentando enviar una orden de prueba:")
    try:
        order_result = oif_operator.place_market_order(
            asset="MNQ SEP25",
            direction="BUY",
            qty=1
        )
        print(f"   Resultado: {order_result}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # 3. Verificar estado manualmente antes de enviar órdenes
    print("3. Verificación manual antes de enviar órdenes:")
    if oif_operator.ensure_ninja_trader_running():
        print("   ✓ NinjaTrader está ejecutándose, se pueden enviar órdenes")
        
        # Enviar orden con SL/TP
        order_with_sl_tp = oif_operator.place_market_order_with_sl_tp_points(
            asset="ES SEP25",
            direction="BUY",
            entry_price=4500.0,
            stop_loss_points=-100,
            take_profit_points=200
        )
        print(f"   Orden enviada: {order_with_sl_tp}")
    else:
        print("   ❌ NinjaTrader no está ejecutándose, no se pueden enviar órdenes")
        print("   Por favor, inicie NinjaTrader 8 y vuelva a ejecutar este script")
    print()
    
    # 4. Monitoreo continuo del estado
    print("4. Monitoreo continuo del estado (5 segundos):")
    for i in range(5):
        is_running = oif_operator._is_ninja_trader_running()
        status_icon = "✓" if is_running else "❌"
        print(f"   {status_icon} Segundo {i+1}: NinjaTrader {'ejecutándose' if is_running else 'no ejecutándose'}")
        time.sleep(1)
    print()
    
    # 5. Información de instrumentos disponibles
    print("5. Instrumentos disponibles:")
    instruments = oif_operator.list_available_instruments()
    print(instruments)
    print()
    
    print("=== Fin del ejemplo ===")
    print("\nNotas importantes:")
    print("- NinjaTrader 8 debe estar ejecutándose para procesar órdenes")
    print("- El sistema verifica automáticamente el estado antes de enviar órdenes")
    print("- Use check_ninja_status() para verificar el estado en cualquier momento")
    print("- Use ensure_ninja_trader_running() para verificar antes de enviar órdenes")

if __name__ == "__main__":
    main()
