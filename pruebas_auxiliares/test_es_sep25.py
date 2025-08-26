#!/usr/bin/env python3
"""
Test ES SEP25 - Verificación de órdenes para E-mini S&P 500
===========================================================

Este script verifica que ES SEP25 esté configurado correctamente y permite
enviar órdenes de prueba.
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def main():
    # Configurar Polars
    set_polars_config()
    
    # Crear instancia
    oif = NinjaOIFEnhanced()
    
    print("🚀 TEST ES SEP25 - Verificación de Configuración")
    print("=" * 60)
    
    # Verificar estado de NinjaTrader
    print("\n1️⃣ Verificando estado de NinjaTrader...")
    status = oif.check_ninja_status()
    if not status['ninja_trader_running']:
        print("❌ NinjaTrader no está ejecutándose. Abortando...")
        return
    
    print("✅ NinjaTrader está ejecutándose correctamente")
    
    # Verificar configuración de instrumentos
    print("\n2️⃣ Verificando configuración de instrumentos...")
    instruments_status = oif.check_instruments_status()
    
    # Verificar específicamente ES
    print("\n3️⃣ Verificando configuración de ES...")
    es_info = oif.get_instrument_info("ES")
    print(f"   Símbolo: ES")
    print(f"   Activo: {es_info.get('active', False)}")
    print(f"   Nombre: {es_info.get('name', 'N/A')}")
    print(f"   Tick Size: {es_info.get('tick_size', 0)}")
    print(f"   Point Value: {es_info.get('point_value', 0)}")
    
    if not es_info.get('active', False):
        print("❌ ES está desactivado en la configuración")
        print("   Para activarlo, cambia 'active: false' a 'active: true' en config_ninja.yaml")
        return
    
    print("✅ ES está activo y configurado correctamente")
    
    # Verificar direcciones de trading
    print("\n4️⃣ Verificando direcciones de trading...")
    trading_status = oif.check_trading_directions_status()
    
    # Probar orden de compra
    print("\n5️⃣ Probando orden de compra ES SEP25...")
    try:
        order = oif.place_market_order_with_auto_oco(
            asset="ES SEP25",
            direction="BUY",
            entry_price=4500.0,
            stop_loss_points=-50,   # 50 puntos por debajo
            take_profit_points=100,  # 100 puntos por encima
            oco_delay_ms=2
        )
        
        print("✅ Orden de compra ES SEP25 enviada correctamente:")
        print(order)
        
    except Exception as e:
        print(f"❌ Error al enviar orden de compra: {e}")
    
    # Probar orden de venta (si está habilitada)
    if oif.sell_enabled:
        print("\n6️⃣ Probando orden de venta ES SEP25...")
        try:
            order = oif.place_market_order_with_auto_oco(
                asset="ES SEP25",
                direction="SELL",
                entry_price=4500.0,
                stop_loss_points=50,    # 50 puntos por encima (para venta)
                take_profit_points=-100, # 100 puntos por debajo (para venta)
                oco_delay_ms=2
            )
            
            print("✅ Orden de venta ES SEP25 enviada correctamente:")
            print(order)
            
        except Exception as e:
            print(f"❌ Error al enviar orden de venta: {e}")
    else:
        print("\n6️⃣ Orden de venta omitida (sell_enabled: false)")
    
    # Mostrar información de configuración actual
    print("\n7️⃣ Configuración actual:")
    print(f"   - ES activo: {es_info.get('active', False)}")
    print(f"   - Compras habilitadas: {oif.buy_enabled}")
    print(f"   - Ventas habilitadas: {oif.sell_enabled}")
    print(f"   - OCO automático: {oif.auto_oco_enabled}")
    print(f"   - Delay OCO: {oif.auto_oco_delay_ms}ms")
    print(f"   - SL por defecto: {oif.default_sl_points} puntos")
    print(f"   - TP por defecto: {oif.default_tp_points} puntos")
    
    print("\n✅ Test completado. Verifica en NinjaTrader que las órdenes se enviaron correctamente.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Error en la ejecución: {e}")
        print("   Verifica la configuración y los permisos")
