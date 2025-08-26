#!/usr/bin/env python3
"""
Script de diagnóstico para identificar problemas con órdenes que se cancelan inmediatamente
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import os

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== DIAGNÓSTICO DE ÓRDENES QUE SE CANCELAN ===\n")
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # 1. Verificar configuración actual
    print("1. CONFIGURACIÓN ACTUAL:")
    print(f"   - Stop Loss por defecto: {oif_operator.default_sl_points} puntos")
    print(f"   - Take Profit por defecto: {oif_operator.default_tp_points} puntos")
    print(f"   - Cuenta por defecto: {oif_operator.default_account}")
    print(f"   - TIF por defecto: {oif_operator.default_tif}")
    print()
    
    # 2. Verificar información del instrumento MNQ
    print("2. INFORMACIÓN DEL INSTRUMENTO MNQ:")
    mnq_info = oif_operator.get_instrument_info("MNQ SEP25")
    print(f"   - Tick Size: {mnq_info.get('tick_size', 'N/A')}")
    print(f"   - Point Value: {mnq_info.get('point_value', 'N/A')}")
    print(f"   - Margin Requirement: {mnq_info.get('margin_requirement', 'N/A')}")
    print()
    
    # 3. Calcular precios de ejemplo
    print("3. CÁLCULO DE PRECIOS DE EJEMPLO:")
    entry_price = 20000.0
    sl_points = -100
    tp_points = 200
    
    sl_price = oif_operator._calculate_price_from_points(
        entry_price, sl_points, "BUY", mnq_info
    )
    tp_price = oif_operator._calculate_price_from_points(
        entry_price, tp_points, "BUY", mnq_info
    )
    
    print(f"   - Precio de entrada: {entry_price}")
    print(f"   - Stop Loss: {sl_points} puntos = {sl_price}")
    print(f"   - Take Profit: {tp_points} puntos = {tp_price}")
    print()
    
    # 4. Verificar si las rutas existen
    print("4. VERIFICACIÓN DE RUTAS:")
    print(f"   - Ruta incoming: {oif_operator.incoming_path}")
    print(f"   - ¿Existe incoming?: {os.path.exists(oif_operator.incoming_path)}")
    print(f"   - Ruta outgoing: {oif_operator.outgoing_path}")
    print(f"   - ¿Existe outgoing?: {os.path.exists(oif_operator.outgoing_path)}")
    print()
    
    # 5. Verificar estado de NinjaTrader
    print("5. ESTADO DE NINJATRADER:")
    ninja_status = oif_operator.check_ninja_status()
    print(f"   - NinjaTrader ejecutándose: {ninja_status['ninja_trader_running']}")
    print()
    
    # 6. Probar orden simple sin SL/TP
    print("6. PRUEBA DE ORDEN SIMPLE (sin SL/TP):")
    try:
        simple_order = oif_operator.place_market_order(
            asset="MNQ SEP25",
            direction="BUY",
            qty=1
        )
        print("   ✅ Orden simple enviada correctamente")
    except Exception as e:
        print(f"   ❌ Error en orden simple: {e}")
    print()
    
    # 7. Probar orden con SL/TP pequeños
    print("7. PRUEBA DE ORDEN CON SL/TP PEQUEÑOS:")
    try:
        small_sl_tp_order = oif_operator.place_market_order_with_sl_tp_points(
            asset="MNQ SEP25",
            direction="BUY",
            entry_price=20000.0,
            stop_loss_points=-10,  # Solo 10 puntos
            take_profit_points=20  # Solo 20 puntos
        )
        print("   ✅ Orden con SL/TP pequeños enviada correctamente")
        print(f"   - SL Price: {small_sl_tp_order['stop_loss_price'].iloc[0]}")
        print(f"   - TP Price: {small_sl_tp_order['take_profit_price'].iloc[0]}")
    except Exception as e:
        print(f"   ❌ Error en orden con SL/TP pequeños: {e}")
    print()
    
    # 8. Verificar archivos OIF generados
    print("8. VERIFICACIÓN DE ARCHIVOS OIF:")
    if os.path.exists(oif_operator.incoming_path):
        oif_files = [f for f in os.listdir(oif_operator.incoming_path) if f.endswith('.txt')]
        print(f"   - Archivos OIF encontrados: {len(oif_files)}")
        if oif_files:
            latest_file = max(oif_files, key=lambda x: os.path.getctime(os.path.join(oif_operator.incoming_path, x)))
            print(f"   - Último archivo: {latest_file}")
            
            # Leer contenido del último archivo
            latest_path = os.path.join(oif_operator.incoming_path, latest_file)
            try:
                with open(latest_path, 'r') as f:
                    content = f.read()
                print(f"   - Contenido del último archivo:")
                for i, line in enumerate(content.split('\n'), 1):
                    if line.strip():
                        print(f"     Línea {i}: {line}")
            except Exception as e:
                print(f"   - Error al leer archivo: {e}")
    else:
        print("   - Directorio incoming no existe")
    print()
    
    print("=== FIN DEL DIAGNÓSTICO ===")
    print("\nPOSIBLES CAUSAS DE CANCELACIÓN INMEDIATA:")
    print("1. Precios de SL/TP muy lejanos del mercado actual")
    print("2. Problemas de conectividad con el broker")
    print("3. Configuración incorrecta de la cuenta")
    print("4. Horarios de mercado cerrados")
    print("5. Problemas con el formato OIF")
    print("6. Stop Loss y Take Profit muy cercanos entre sí")

if __name__ == "__main__":
    main()
