#!/usr/bin/env python3
"""
Script de revisión y validación de Stop Loss y Take Profit
Este script prueba diferentes escenarios para verificar que los cálculos de SL y TP sean correctos
"""

import sys
import os

# Agregar el directorio actual al path para importar el módulo
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def test_sl_tp_calculations():
    """
    Prueba exhaustiva de cálculos de Stop Loss y Take Profit
    """
    print("🔍 REVISIÓN COMPLETA DE STOP LOSS Y TAKE PROFIT")
    print("=" * 80)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF
        oif_operator = NinjaOIFEnhanced()
        
        # Obtener información del instrumento
        instrument_info = oif_operator._get_instrument_info("MNQ")
        print(f"📊 Instrumento: MNQ")
        print(f"   Tick Size: {instrument_info['tick_size']}")
        print(f"   Point Value: {instrument_info['point_value']}")
        
        # Precio base para las pruebas
        base_price = 20000.0
        print(f"\n💰 Precio base para pruebas: {base_price}")
        
        print("\n" + "="*80)
        print("🔴 PRUEBAS PARA ÓRDENES DE VENTA (SELL)")
        print("="*80)
        
        # Prueba 1: Orden de venta con SL y TP
        print("\n1️⃣ Orden de VENTA con SL=100 puntos (arriba) y TP=-200 puntos (abajo)")
        sl_points_sell = 100
        tp_points_sell = -200
        
        sl_price_sell = oif_operator._calculate_price_from_points(
            base_price, sl_points_sell, "SELL", instrument_info
        )
        tp_price_sell = oif_operator._calculate_price_from_points(
            base_price, tp_points_sell, "SELL", instrument_info
        )
        
        print(f"   📈 Precio de entrada: {base_price}")
        print(f"   🛑 Stop Loss ({sl_points_sell} puntos): {sl_price_sell}")
        print(f"   🎯 Take Profit ({tp_points_sell} puntos): {tp_price_sell}")
        print(f"   📏 Diferencia SL: {sl_price_sell - base_price:.2f} (debe ser +{sl_points_sell * instrument_info['tick_size']})")
        print(f"   📏 Diferencia TP: {base_price - tp_price_sell:.2f} (debe ser +{abs(tp_points_sell) * instrument_info['tick_size']})")
        
        # Validaciones para SELL
        expected_sl_diff = sl_points_sell * instrument_info['tick_size']
        expected_tp_diff = abs(tp_points_sell) * instrument_info['tick_size']
        actual_sl_diff = sl_price_sell - base_price
        actual_tp_diff = base_price - tp_price_sell
        
        print(f"\n   ✅ Validaciones SELL:")
        sl_ok = abs(actual_sl_diff - expected_sl_diff) < 0.01
        tp_ok = abs(actual_tp_diff - expected_tp_diff) < 0.01
        print(f"   {'✅' if sl_ok else '❌'} Stop Loss: Esperado +{expected_sl_diff}, Actual +{actual_sl_diff:.2f}")
        print(f"   {'✅' if tp_ok else '❌'} Take Profit: Esperado +{expected_tp_diff}, Actual +{actual_tp_diff:.2f}")
        
        print("\n" + "="*80)
        print("🟢 PRUEBAS PARA ÓRDENES DE COMPRA (BUY)")
        print("="*80)
        
        # Prueba 2: Orden de compra con SL y TP
        print("\n2️⃣ Orden de COMPRA con SL=-100 puntos (abajo) y TP=200 puntos (arriba)")
        sl_points_buy = -100
        tp_points_buy = 200
        
        sl_price_buy = oif_operator._calculate_price_from_points(
            base_price, sl_points_buy, "BUY", instrument_info
        )
        tp_price_buy = oif_operator._calculate_price_from_points(
            base_price, tp_points_buy, "BUY", instrument_info
        )
        
        print(f"   📈 Precio de entrada: {base_price}")
        print(f"   🛑 Stop Loss ({sl_points_buy} puntos): {sl_price_buy}")
        print(f"   🎯 Take Profit ({tp_points_buy} puntos): {tp_price_buy}")
        print(f"   📏 Diferencia SL: {base_price - sl_price_buy:.2f} (debe ser +{abs(sl_points_buy) * instrument_info['tick_size']})")
        print(f"   📏 Diferencia TP: {tp_price_buy - base_price:.2f} (debe ser +{tp_points_buy * instrument_info['tick_size']})")
        
        # Validaciones para BUY
        expected_sl_diff_buy = abs(sl_points_buy) * instrument_info['tick_size']
        expected_tp_diff_buy = tp_points_buy * instrument_info['tick_size']
        actual_sl_diff_buy = base_price - sl_price_buy
        actual_tp_diff_buy = tp_price_buy - base_price
        
        print(f"\n   ✅ Validaciones BUY:")
        sl_ok_buy = abs(actual_sl_diff_buy - expected_sl_diff_buy) < 0.01
        tp_ok_buy = abs(actual_tp_diff_buy - expected_tp_diff_buy) < 0.01
        print(f"   {'✅' if sl_ok_buy else '❌'} Stop Loss: Esperado +{expected_sl_diff_buy}, Actual +{actual_sl_diff_buy:.2f}")
        print(f"   {'✅' if tp_ok_buy else '❌'} Take Profit: Esperado +{expected_tp_diff_buy}, Actual +{actual_tp_diff_buy:.2f}")
        
        print("\n" + "="*80)
        print("🧪 PRUEBAS ADICIONALES - CASOS EXTREMOS")
        print("="*80)
        
        # Prueba 3: Diferentes tamaños de puntos
        test_cases = [
            {"points": 50, "direction": "SELL", "type": "SL"},
            {"points": -75, "direction": "SELL", "type": "TP"},
            {"points": -25, "direction": "BUY", "type": "SL"},
            {"points": 150, "direction": "BUY", "type": "TP"}
        ]
        
        for i, case in enumerate(test_cases, 3):
            print(f"\n{i}️⃣ {case['direction']} - {case['type']} con {case['points']} puntos")
            calculated_price = oif_operator._calculate_price_from_points(
                base_price, case['points'], case['direction'], instrument_info
            )
            expected_change = abs(case['points']) * instrument_info['tick_size']
            
            if case['direction'] == "SELL":
                if case['points'] > 0:  # SL para SELL
                    actual_change = calculated_price - base_price
                    direction_text = f"arriba (+{actual_change:.2f})"
                else:  # TP para SELL
                    actual_change = base_price - calculated_price
                    direction_text = f"abajo (+{actual_change:.2f})"
            else:  # BUY
                if case['points'] < 0:  # SL para BUY
                    actual_change = base_price - calculated_price
                    direction_text = f"abajo (+{actual_change:.2f})"
                else:  # TP para BUY
                    actual_change = calculated_price - base_price
                    direction_text = f"arriba (+{actual_change:.2f})"
            
            is_correct = abs(actual_change - expected_change) < 0.01
            print(f"   Precio calculado: {calculated_price}")
            print(f"   Cambio: {direction_text}")
            print(f"   {'✅' if is_correct else '❌'} Esperado: +{expected_change}, Actual: +{actual_change:.2f}")
        
        print("\n" + "="*80)
        print("📋 RESUMEN DE VALIDACIONES")
        print("="*80)
        
        all_tests_passed = sl_ok and tp_ok and sl_ok_buy and tp_ok_buy
        
        print(f"🔴 Órdenes de VENTA (SELL):")
        print(f"   {'✅' if sl_ok else '❌'} Stop Loss: {sl_points_sell} puntos → {sl_price_sell}")
        print(f"   {'✅' if tp_ok else '❌'} Take Profit: {tp_points_sell} puntos → {tp_price_sell}")
        
        print(f"\n🟢 Órdenes de COMPRA (BUY):")
        print(f"   {'✅' if sl_ok_buy else '❌'} Stop Loss: {sl_points_buy} puntos → {sl_price_buy}")
        print(f"   {'✅' if tp_ok_buy else '❌'} Take Profit: {tp_points_buy} puntos → {tp_price_buy}")
        
        print(f"\n🏆 RESULTADO GENERAL: {'✅ TODAS LAS PRUEBAS PASARON' if all_tests_passed else '❌ ALGUNAS PRUEBAS FALLARON'}")
        
        if all_tests_passed:
            print("\n🎉 La lógica de Stop Loss y Take Profit está funcionando correctamente!")
        else:
            print("\n⚠️ Se encontraron problemas en la lógica. Revisar los cálculos.")
        
        return all_tests_passed
        
    except Exception as e:
        print(f"❌ ERROR en las pruebas: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_order_execution_examples():
    """
    Prueba ejemplos reales de ejecución de órdenes
    """
    print("\n" + "="*80)
    print("🚀 EJEMPLOS REALES DE EJECUCIÓN DE ÓRDENES")
    print("="*80)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF
        oif_operator = NinjaOIFEnhanced()
        
        print("\n1️⃣ Ejemplo: Orden de VENTA con SL/TP")
        order_sell = oif_operator.place_market_order_with_sl_tp_points(
            asset="MNQ SEP25",
            direction="SELL",
            entry_price=20000.0,
            stop_loss_points=100,   # SL por encima
            take_profit_points=-200  # TP por debajo
        )
        print("✅ Orden de venta creada:")
        print(order_sell)
        
        # Solo probar BUY si está habilitado
        if oif_operator.buy_enabled:
            print("\n2️⃣ Ejemplo: Orden de COMPRA con SL/TP")
            order_buy = oif_operator.place_market_order_with_sl_tp_points(
                asset="MNQ SEP25",
                direction="BUY",
                entry_price=20000.0,
                stop_loss_points=-100,  # SL por debajo
                take_profit_points=200   # TP por encima
            )
            print("✅ Orden de compra creada:")
            print(order_buy)
        else:
            print("\n2️⃣ Orden de COMPRA saltada (buy_enabled=false)")
        
    except Exception as e:
        print(f"❌ ERROR en ejemplos de ejecución: {e}")

if __name__ == '__main__':
    # Ejecutar pruebas de cálculos
    tests_passed = test_sl_tp_calculations()
    
    # Ejecutar ejemplos de ejecución
    test_order_execution_examples()
    
    print(f"\n{'🎉' if tests_passed else '⚠️'} Revisión de Stop Loss y Take Profit completada")
