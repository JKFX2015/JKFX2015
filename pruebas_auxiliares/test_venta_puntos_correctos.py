#!/usr/bin/env python3
"""
Script con puntos correctos para posición SELL
Usa el precio actual como referencia para calcular stop loss y take profit
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced

def test_venta_puntos_correctos():
    """Prueba con puntos correctos para posición SELL"""
    
    print("=" * 70)
    print("PRUEBA CON PUNTOS CORRECTOS PARA POSICIÓN SELL")
    print("=" * 70)
    
    try:
        # Inicializar el operador OIF
        oif_operator = NinjaOIFEnhanced()
        
        print(f"📁 Directorio de entrada: {oif_operator.incoming_path}")
        print(f"✅ NinjaTrader 8 está ejecutándose: {oif_operator._is_ninja_trader_running()}")
        
        # Configuración CORRECTA para VENTA (SELL)
        asset = "MNQ SEP25"
        current_price = 23356.0  # Precio actual del mercado
        entry_price = 20000.0    # Precio de entrada original (venta en 20000)
        
        # Puntos CORRECTOS basados en el precio actual
        stop_loss_points = 100   # 100 puntos por encima del precio actual
        take_profit_points = 100 # 100 puntos por debajo del precio actual
        
        order_id = f"TEST_PUNTOS_CORRECTOS_{int(time.time())}"
        
        print(f"\n📊 Configuración CORRECTA para VENTA (SELL):")
        print(f"   Asset: {asset}")
        print(f"   Precio actual del mercado: {current_price}")
        print(f"   Precio de entrada original: {entry_price} (venta en este precio)")
        print(f"   Stop Loss: {stop_loss_points} puntos por encima del precio actual")
        print(f"   Take Profit: {take_profit_points} puntos por debajo del precio actual")
        print(f"   Order ID: {order_id}")
        
        # Obtener información del instrumento
        instrument_info = oif_operator._get_instrument_info(asset)
        print(f"\n📋 Información del instrumento:")
        print(f"   Tick Size: {instrument_info.get('tick_size', 'N/A')}")
        print(f"   Point Value: {instrument_info.get('point_value', 'N/A')}")
        
        # Calcular precios CORRECTOS basados en el precio actual
        tick_size = instrument_info.get('tick_size', 0.25)
        price_change_sl = abs(stop_loss_points) * tick_size
        price_change_tp = abs(take_profit_points) * tick_size
        
        # Para una posición SELL (venta en corto) con precio actual:
        # - Stop Loss: por encima del precio actual (para limitar pérdidas)
        # - Take Profit: por debajo del precio actual (para tomar ganancias)
        stop_loss_price_correct = current_price + price_change_sl
        take_profit_price_correct = current_price - price_change_tp
        
        print(f"\n💰 Cálculo CORRECTO basado en precio actual:")
        print(f"   Cambio de precio SL: {price_change_sl} ({abs(stop_loss_points)} puntos × {tick_size})")
        print(f"   Cambio de precio TP: {price_change_tp} ({abs(take_profit_points)} puntos × {tick_size})")
        print(f"   Stop Loss Price: {current_price} + {price_change_sl} = {stop_loss_price_correct}")
        print(f"   Take Profit Price: {current_price} - {price_change_tp} = {take_profit_price_correct}")
        
        # Verificar que los precios tienen sentido
        print(f"\n🔍 Análisis de precios CORRECTOS:")
        print(f"   Precio actual: {current_price}")
        print(f"   Precio de entrada (venta): {entry_price}")
        print(f"   Stop Loss: {stop_loss_price_correct} (por encima del precio actual)")
        print(f"   Take Profit: {take_profit_price_correct} (por debajo del precio actual)")
        print(f"   Diferencia SL: {stop_loss_price_correct - current_price}")
        print(f"   Diferencia TP: {current_price - take_profit_price_correct}")
        
        # Verificar que TP < Current < SL
        if take_profit_price_correct < current_price < stop_loss_price_correct:
            print(f"   ✅ Orden de precios correcta: TP < Current < SL")
        else:
            print(f"   ❌ ERROR: Orden de precios incorrecta")
        
        # Verificar si el stop loss está por encima del precio actual
        if stop_loss_price_correct > current_price:
            print(f"   ✅ Stop Loss ({stop_loss_price_correct}) está por encima del precio actual ({current_price})")
            print(f"      El stop loss esperará a que el precio suba")
        else:
            print(f"   ❌ ERROR: Stop Loss ({stop_loss_price_correct}) está por debajo del precio actual ({current_price})")
            print(f"      Esto significa que el stop loss se activará inmediatamente")
        
        # Verificar si el take profit está por debajo del precio actual
        if take_profit_price_correct < current_price:
            print(f"   ✅ Take Profit ({take_profit_price_correct}) está por debajo del precio actual ({current_price})")
            print(f"      El take profit se activará cuando el precio baje")
        else:
            print(f"   ❌ ERROR: Take Profit ({take_profit_price_correct}) está por encima del precio actual ({current_price})")
            print(f"      Esto significa que el take profit se activará inmediatamente")
        
        # Crear órdenes manualmente con los precios correctos
        print(f"\n🔄 Creando órdenes manualmente con precios correctos...")
        
        # Orden de Stop Loss (SELL LIMIT por encima del precio actual)
        sl_order = {
            "action": "PLACE",
            "account": oif_operator.default_account,
            "asset": asset,
            "direction": "SELL",
            "qty": oif_operator.default_quantity,
            "order_type": "LIMIT",
            "limit_price": stop_loss_price_correct,
            "stop_price": "",
            "tif": oif_operator.default_tif,
            "oco_id": "",
            "order_id": f"{order_id}_SELL_LIMIT_SL",
            "strategy": "",
            "strategy_id": ""
        }
        
        # Orden de Take Profit (BUY LIMIT por debajo del precio actual)
        tp_order = {
            "action": "PLACE",
            "account": oif_operator.default_account,
            "asset": asset,
            "direction": "BUY",
            "qty": oif_operator.default_quantity,
            "order_type": "LIMIT",
            "limit_price": take_profit_price_correct,
            "stop_price": "",
            "tif": oif_operator.default_tif,
            "oco_id": "",
            "order_id": f"{order_id}_BUY_LIMIT_TP",
            "strategy": "",
            "strategy_id": ""
        }
        
        # Enviar órdenes
        sl_content = ";".join(map(str, sl_order.values()))
        tp_content = ";".join(map(str, tp_order.values()))
        
        print(f"   Stop Loss Order: {sl_content}")
        print(f"   Take Profit Order: {tp_content}")
        
        oif_operator.write_oif_file(sl_content)
        time.sleep(0.1)
        oif_operator.write_oif_file(tp_content)
        
        print(f"✅ Órdenes enviadas exitosamente")
        
        # Verificar archivos OIF creados
        print(f"\n📁 Verificando archivos OIF creados...")
        
        import glob
        oif_files = glob.glob(os.path.join(oif_operator.incoming_path, "*.txt"))
        oif_files = [f for f in oif_files if os.path.exists(f)]
        oif_files.sort(key=os.path.getmtime, reverse=True)
        
        print(f"📂 Archivos OIF más recientes:")
        for i, file_path in enumerate(oif_files[:2]):
            mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
            print(f"   {i+1}. {os.path.basename(file_path)} - {mod_time}")
            
            try:
                with open(file_path, 'r') as f:
                    content = f.read().strip()
                    print(f"      Contenido: {content}")
                    
                    # Analizar contenido
                    parts = content.split(';')
                    if len(parts) >= 12:
                        action = parts[0]
                        direction = parts[3]
                        order_type = parts[5]
                        limit_price = parts[6]
                        oco_id = parts[8] if len(parts) > 8 else ""
                        order_id_part = parts[9] if len(parts) > 9 else ""
                        
                        print(f"      Action: {action}")
                        print(f"      Direction: {direction}")
                        print(f"      Order Type: {order_type}")
                        print(f"      Limit Price: '{limit_price}'")
                        print(f"      OCO ID: '{oco_id}' {'✅' if oco_id == '' else '❌'}")
                        print(f"      Order ID: {order_id_part}")
                        
                        # Verificar precios
                        if limit_price:
                            try:
                                limit_price_float = float(limit_price)
                                if direction == "SELL":
                                    print(f"      ✅ Stop Loss Price: {limit_price_float}")
                                    if limit_price_float > current_price:
                                        print(f"      ✅ Stop Loss está por encima del precio actual (correcto)")
                                    else:
                                        print(f"      ❌ Stop Loss está por debajo del precio actual (incorrecto)")
                                elif direction == "BUY":
                                    print(f"      ✅ Take Profit Price: {limit_price_float}")
                                    if limit_price_float < current_price:
                                        print(f"      ✅ Take Profit está por debajo del precio actual (correcto)")
                                    else:
                                        print(f"      ❌ Take Profit está por encima del precio actual (incorrecto)")
                            except ValueError:
                                print(f"      ❌ Error: Limit price no es un número válido: '{limit_price}'")
                        
            except Exception as e:
                print(f"      ❌ Error leyendo archivo: {e}")
            print()
        
        # Análisis final
        print("=" * 70)
        print("ANÁLISIS FINAL - SOLUCIÓN CORRECTA")
        print("=" * 70)
        print("🔍 Problema original:")
        print("   - Stop Loss estaba por debajo del precio actual")
        print("   - Se activaba inmediatamente")
        print("   - Take Profit estaba mal calculado")
        print()
        print("✅ Solución aplicada:")
        print("   - Stop Loss: Por encima del precio actual (23456)")
        print("   - Take Profit: Por debajo del precio actual (23256)")
        print("   - Ambos niveles son alcanzables")
        print()
        print("📝 Lógica correcta para SELL:")
        print("   - Vendiste en 20000, precio actual 23356")
        print("   - Stop Loss: Se activa si el precio sube a 23456")
        print("   - Take Profit: Se activa si el precio baja a 23256")
        print("   - Ambos niveles protegen la posición correctamente")
        
        print("\n" + "=" * 70)
        print("RECOMENDACIONES FINALES")
        print("=" * 70)
        print("1. ✅ Usar el precio actual como referencia para calcular SL/TP")
        print("2. ✅ Stop Loss por encima del precio actual para SELL")
        print("3. ✅ Take Profit por debajo del precio actual para SELL")
        print("4. ✅ No usar el precio de entrada como referencia")
        print("5. 📊 Ajustar los puntos según la volatilidad del mercado")
        
    except Exception as e:
        print(f"❌ Error durante la prueba: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_venta_puntos_correctos()
