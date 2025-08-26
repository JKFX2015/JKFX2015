#!/usr/bin/env python3
"""
Script final para probar órdenes simples
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import time

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== PRUEBA FINAL DE ÓRDENES SIMPLES ===\n")
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar estado
    print("Estado de NinjaTrader:")
    status = oif_operator.check_ninja_status()
    print(f"   - Ejecutándose: {status['ninja_trader_running']}")
    print()
    
    # Probar orden simple sin SL/TP
    print("Enviando orden simple (sin SL/TP):")
    try:
        order = oif_operator.place_market_order(
            asset="MNQ SEP25",
            direction="BUY",
            qty=1
        )
        print("✅ Orden simple enviada")
        print(f"   - Order ID: {order['order_id'].item()}")
        print(f"   - Asset: {order['asset'].item()}")
        print(f"   - Direction: {order['direction'].item()}")
        print(f"   - Quantity: {order['qty'].item()}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()
    
    # Instrucciones para el usuario
    print("=== INSTRUCCIONES PARA VERIFICAR ===")
    print("1. Revisa NinjaTrader 8 inmediatamente después de este mensaje")
    print("2. Ve a la ventana 'Orders' o 'Trades'")
    print("3. Busca una orden con:")
    print("   - Instrument: MNQ SEP25")
    print("   - Action: BUY")
    print("   - Type: MARKET")
    print("   - Quantity: 1")
    print("   - Account: Sim101")
    print()
    print("4. Si la orden aparece pero se cancela, verifica:")
    print("   - ¿Está conectado al broker?")
    print("   - ¿Está en horario de mercado?")
    print("   - ¿La cuenta Sim101 tiene fondos?")
    print("   - ¿La cuenta está habilitada para trading?")
    print()
    print("5. Horarios de mercado MNQ:")
    print("   - Domingo 6:00 PM - Viernes 5:00 PM ET")
    print("   - (Horario de verano: 6:00 PM - 5:00 PM EDT)")
    print("   - (Horario estándar: 6:00 PM - 5:00 PM EST)")
    print()
    print("6. Si la orden no aparece en absoluto:")
    print("   - Verifica que NinjaTrader esté procesando archivos OIF")
    print("   - Revisa los logs de NinjaTrader")
    print("   - Verifica la configuración de OIF en NinjaTrader")

if __name__ == "__main__":
    main()
