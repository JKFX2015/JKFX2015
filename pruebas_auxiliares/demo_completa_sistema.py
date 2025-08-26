#!/usr/bin/env python3
"""
Demostración completa del sistema NinjaTrader 8 OIF Enhanced
Incluye todas las funcionalidades: instrumentos, direcciones de trading, etc.
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== DEMOSTRACIÓN COMPLETA DEL SISTEMA ===\n")
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # 1. Verificar estado general
    print("1. ESTADO GENERAL DEL SISTEMA:")
    print("   - NinjaTrader 8:", "✅ Ejecutándose" if oif_operator._is_ninja_trader_running() else "❌ No ejecutándose")
    print("   - Rutas:", "✅ Configuradas" if oif_operator.incoming_path else "❌ No configuradas")
    print()
    
    # 2. Verificar estado de instrumentos
    print("2. ESTADO DE INSTRUMENTOS:")
    instruments_status = oif_operator.check_instruments_status()
    print()
    
    # 3. Verificar estado de direcciones de trading
    print("3. ESTADO DE DIRECCIONES DE TRADING:")
    trading_directions_status = oif_operator.check_trading_directions_status()
    print()
    
    # 4. Listar instrumentos activos
    print("4. INSTRUMENTOS ACTIVOS:")
    active_instruments = oif_operator.list_available_instruments(only_active=True)
    print(active_instruments)
    print()
    
    # 5. Demostrar órdenes permitidas
    print("5. DEMOSTRACIÓN DE ÓRDENES:")
    
    # Probar orden de compra (debería funcionar)
    print("   A. Orden de COMPRA (debería funcionar):")
    try:
        buy_order = oif_operator.place_market_order(
            asset="MNQ SEP25",
            direction="BUY",
            qty=1
        )
        print("      ✅ COMPRA exitosa")
        print(f"      - Order ID: {buy_order['order_id'].item()}")
    except Exception as e:
        print(f"      ❌ Error en COMPRA: {e}")
    print()
    
    # Probar orden de venta (debería fallar)
    print("   B. Orden de VENTA (debería fallar):")
    try:
        sell_order = oif_operator.place_market_order(
            asset="MNQ SEP25",
            direction="SELL",
            qty=1
        )
        print("      ✅ VENTA exitosa")
        print(f"      - Order ID: {sell_order['order_id'].item()}")
    except Exception as e:
        print(f"      ❌ Error en VENTA: {e}")
    print()
    
    # 6. Probar con instrumento inactivo
    print("6. PRUEBA CON INSTRUMENTO INACTIVO:")
    try:
        inactive_order = oif_operator.place_market_order(
            asset="YM DEC25",  # YM está inactivo
            direction="BUY",
            qty=1
        )
        print("   ✅ Orden con instrumento inactivo enviada")
    except Exception as e:
        print(f"   ❌ Error con instrumento inactivo: {e}")
    print()
    
    # 7. Resumen de configuración
    print("7. RESUMEN DE CONFIGURACIÓN ACTUAL:")
    print(f"   - Cuenta por defecto: {oif_operator.default_account}")
    print(f"   - TIF por defecto: {oif_operator.default_tif}")
    print(f"   - Cantidad por defecto: {oif_operator.default_quantity}")
    print(f"   - SL por defecto: {oif_operator.default_sl_points} puntos")
    print(f"   - TP por defecto: {oif_operator.default_tp_points} puntos")
    print(f"   - Compras habilitadas: {oif_operator.buy_enabled}")
    print(f"   - Ventas habilitadas: {oif_operator.sell_enabled}")
    print()
    
    print("=== FIN DE DEMOSTRACIÓN ===")
    print("\nINSTRUCCIONES PARA CONFIGURAR:")
    print("📁 Archivo de configuración: config_ninja.yaml")
    print()
    print("🔧 CONFIGURACIÓN DE INSTRUMENTOS:")
    print("   - Para activar/desactivar instrumentos:")
    print("     active: true   # Activar")
    print("     active: false  # Desactivar")
    print()
    print("🔧 CONFIGURACIÓN DE DIRECCIONES:")
    print("   - Para activar/desactivar compras:")
    print("     buy_enabled: true   # Activar compras")
    print("     buy_enabled: false  # Desactivar compras")
    print("   - Para activar/desactivar ventas:")
    print("     sell_enabled: true   # Activar ventas")
    print("     sell_enabled: false  # Desactivar ventas")
    print()
    print("⚠️  NOTAS IMPORTANTES:")
    print("   - Si un instrumento está inactivo, mostrará advertencia pero permitirá órdenes")
    print("   - Si una dirección está desactivada, bloqueará completamente las órdenes")
    print("   - Los cambios en config_ninja.yaml requieren reiniciar el script")

if __name__ == "__main__":
    main()
