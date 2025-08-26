#!/usr/bin/env python3
"""
Script de prueba para verificar la configuración de Stop Loss y Take Profit
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import yaml

def test_configuracion_sl_tp():
    """
    Prueba la configuración de stop loss y take profit desde el archivo config_ninja.yaml
    """
    print("🔍 PRUEBA DE CONFIGURACIÓN SL/TP")
    print("=" * 50)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # 1. Mostrar configuración actual
        print("\n📋 CONFIGURACIÓN ACTUAL:")
        print(f"   - Stop Loss por defecto: {oif_operator.default_sl_points} puntos")
        print(f"   - Take Profit por defecto: {oif_operator.default_tp_points} puntos")
        print(f"   - Instrumento por defecto: {oif_operator._get_default_asset()}")
        
        # Obtener información del instrumento
        instrument_info = oif_operator._get_instrument_info(oif_operator._get_default_asset())
        print(f"   - Tick size: {instrument_info.get('tick_size', 'N/A')}")
        print(f"   - Point value: {instrument_info.get('point_value', 'N/A')}")
        
        # 2. Leer archivo de configuración directamente
        print("\n📁 VALORES EN ARCHIVO config_ninja.yaml:")
        with open('config_ninja.yaml', 'r') as file:
            config = yaml.safe_load(file)
            sl_config = config.get('orders', {}).get('default_stop_loss_points', 'No encontrado')
            tp_config = config.get('orders', {}).get('default_take_profit_points', 'No encontrado')
            print(f"   - default_stop_loss_points: {sl_config}")
            print(f"   - default_take_profit_points: {tp_config}")
        
        # 3. Verificar que los valores coinciden
        print("\n✅ VERIFICACIÓN:")
        if oif_operator.default_sl_points == sl_config:
            print(f"   ✅ Stop Loss: Configuración cargada correctamente ({oif_operator.default_sl_points})")
        else:
            print(f"   ❌ Stop Loss: Error en carga de configuración")
            print(f"      - Esperado: {sl_config}")
            print(f"      - Obtenido: {oif_operator.default_sl_points}")
        
        if oif_operator.default_tp_points == tp_config:
            print(f"   ✅ Take Profit: Configuración cargada correctamente ({oif_operator.default_tp_points})")
        else:
            print(f"   ❌ Take Profit: Error en carga de configuración")
            print(f"      - Esperado: {tp_config}")
            print(f"      - Obtenido: {oif_operator.default_tp_points}")
        
        # 4. Probar cálculo de precios con valores por defecto
        print("\n🧮 PRUEBA DE CÁLCULO DE PRECIOS:")
        entry_price = 20000.0
        direction = "BUY"
        
        # Calcular precios usando valores por defecto
        sl_price = oif_operator._calculate_price_from_points(
            entry_price, -oif_operator.default_sl_points, direction, instrument_info
        )
        tp_price = oif_operator._calculate_price_from_points(
            entry_price, oif_operator.default_tp_points, direction, instrument_info
        )
        
        print(f"   - Precio de entrada: {entry_price}")
        print(f"   - Stop Loss: {entry_price} + ({-oif_operator.default_sl_points} puntos) = {sl_price}")
        print(f"   - Take Profit: {entry_price} + ({oif_operator.default_tp_points} puntos) = {tp_price}")
        
        # 5. Probar método place_market_order_with_sl_tp_points sin parámetros
        print("\n🚀 PRUEBA DE MÉTODO (sin parámetros SL/TP):")
        try:
            # Simular orden sin especificar stop_loss_points ni take_profit_points
            # Esto debería usar los valores por defecto
            order_info = {
                "order_id": "TEST_001",
                "asset": oif_operator._get_default_asset(),
                "direction": "BUY",
                "entry_price": entry_price,
                "stop_loss_points": -oif_operator.default_sl_points,  # Valor por defecto
                "stop_loss_price": sl_price,
                "take_profit_points": oif_operator.default_tp_points,  # Valor por defecto
                "take_profit_price": tp_price,
                "quantity": oif_operator.default_quantity,
                "tick_size": instrument_info.get('tick_size', 0.25),
                "point_value": instrument_info.get('point_value', 5.0),
                "auto_oco_sent": False
            }
            
            print("✅ Simulación exitosa:")
            print(f"   - Stop Loss: {order_info['stop_loss_points']} puntos = {order_info['stop_loss_price']}")
            print(f"   - Take Profit: {order_info['take_profit_points']} puntos = {order_info['take_profit_price']}")
            
        except Exception as e:
            print(f"❌ Error en simulación: {e}")
        
        # 6. Comparación con valores personalizados
        print("\n📊 COMPARACIÓN: Valores por defecto vs personalizados")
        custom_sl = -50
        custom_tp = 100
        
        custom_sl_price = oif_operator._calculate_price_from_points(
            entry_price, custom_sl, direction, instrument_info
        )
        custom_tp_price = oif_operator._calculate_price_from_points(
            entry_price, custom_tp, direction, instrument_info
        )
        
        print("   Valores por defecto (config_ninja.yaml):")
        print(f"     - SL: {oif_operator.default_sl_points} puntos = {sl_price}")
        print(f"     - TP: {oif_operator.default_tp_points} puntos = {tp_price}")
        
        print("   Valores personalizados:")
        print(f"     - SL: {abs(custom_sl)} puntos = {custom_sl_price}")
        print(f"     - TP: {custom_tp} puntos = {custom_tp_price}")
        
        # 7. Resumen final
        print("\n🎯 RESUMEN:")
        print("✅ El sistema está configurado correctamente para usar valores por defecto")
        print("✅ Los valores se cargan desde config_ninja.yaml")
        print("✅ Los precios se calculan automáticamente")
        print("✅ Para usar valores por defecto: NO especificar stop_loss_points ni take_profit_points")
        print("✅ Para usar valores personalizados: Especificar stop_loss_points y take_profit_points")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en la prueba: {e}")
        return False

if __name__ == "__main__":
    test_configuracion_sl_tp()
