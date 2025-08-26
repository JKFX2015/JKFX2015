#!/usr/bin/env python3
"""
Script para probar la activación/desactivación de compras y ventas
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== PRUEBA DE DIRECCIONES DE TRADING ===\n")
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar estado de NinjaTrader
    print("1. ESTADO DE NINJATRADER:")
    ninja_status = oif_operator.check_ninja_status()
    print()
    
    # Verificar estado de instrumentos
    print("2. ESTADO DE INSTRUMENTOS:")
    instruments_status = oif_operator.check_instruments_status()
    print()
    
    # Verificar estado de direcciones de trading
    print("3. ESTADO DE DIRECCIONES DE TRADING:")
    trading_directions_status = oif_operator.check_trading_directions_status()
    print()
    
    # Probar orden de compra
    print("4. PRUEBA DE ORDEN DE COMPRA:")
    try:
        buy_order = oif_operator.place_market_order(
            asset="MNQ SEP25",
            direction="BUY",
            qty=1
        )
        print("   ✅ Orden de compra enviada correctamente")
        print(f"   - Order ID: {buy_order['order_id'].item()}")
    except Exception as e:
        print(f"   ❌ Error en orden de compra: {e}")
    print()
    
    # Probar orden de venta
    print("5. PRUEBA DE ORDEN DE VENTA:")
    try:
        sell_order = oif_operator.place_market_order(
            asset="MNQ SEP25",
            direction="SELL",
            qty=1
        )
        print("   ✅ Orden de venta enviada correctamente")
        print(f"   - Order ID: {sell_order['order_id'].item()}")
    except Exception as e:
        print(f"   ❌ Error en orden de venta: {e}")
    print()
    
    print("=== FIN DE PRUEBA ===")
    print("\nINSTRUCCIONES PARA CONFIGURAR:")
    print("1. Para desactivar compras: cambia 'buy_enabled: true' a 'buy_enabled: false'")
    print("2. Para desactivar ventas: cambia 'sell_enabled: true' a 'sell_enabled: false'")
    print("3. Para activar ambas: asegúrate de que ambos estén en 'true'")
    print("4. Si ambas están en 'false', no se podrán enviar órdenes")

if __name__ == "__main__":
    main()
