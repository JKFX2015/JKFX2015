#!/usr/bin/env python3
"""
Script de prueba para órdenes de VENTA (SELL) con configuración correcta
Verifica que el stop loss y take profit se coloquen correctamente para posiciones SELL
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced

def test_venta_corregido():
    """Prueba órdenes de venta con configuración correcta"""
    
    print("=" * 70)
    print("PRUEBA DE ÓRDENES DE VENTA (SELL) CON CONFIGURACIÓN CORRECTA")
    print("=" * 70)
    
    try:
        # Inicializar el operador OIF
        oif_operator = NinjaOIFEnhanced()
        
        print(f"📁 Directorio de entrada: {oif_operator.incoming_path}")
        print(f"✅ NinjaTrader 8 está ejecutándose: {oif_operator._is_ninja_trader_running()}")
        
        # Verificar configuración
        print(f"\n📊 Configuración actual:")
        print(f"   Compras (BUY) habilitadas: {oif_operator.buy_enabled}")
        print(f"   Ventas (SELL) habilitadas: {oif_operator.sell_enabled}")
        
        if not oif_operator.sell_enabled:
            print("❌ ERROR: Las ventas están deshabilitadas en la configuración")
            return
        
        # Configuración para VENTA (SELL)
        asset = "MNQ SEP25"
        current_price = 23356.0  # Precio actual del mercado
        entry_price = 20000.0    # Precio de entrada original (venta en 20000)
        stop_loss_points = 100   # 100 puntos por encima del precio de entrada
        take_profit_points = 200 # 200 puntos por debajo del precio de entrada
        order_id = f"TEST_VENTA_{int(time.time())}"
        
        print(f"\n📊 Configuración para VENTA (SELL):")
        print(f"   Asset: {asset}")
        print(f"   Precio actual del mercado: {current_price}")
        print(f"   Precio de entrada original: {entry_price} (venta en este precio)")
        print(f"   Stop Loss: {stop_loss_points} puntos por encima de {entry_price}")
        print(f"   Take Profit: {take_profit_points} puntos por debajo de {entry_price}")
        print(f"   Order ID: {order_id}")
        
        # Obtener información del instrumento
        instrument_info = oif_operator._get_instrument_info(asset)
        print(f"\n📋 Información del instrumento:")
        print(f"   Tick Size: {instrument_info.get('tick_size', 'N/A')}")
        print(f"   Point Value: {instrument_info.get('point_value', 'N/A')}")
        
        # Calcular precios para VENTA (SELL)
        tick_size = instrument_info.get('tick_size', 0.25)
        price_change_sl = abs(stop_loss_points) * tick_size
        price_change_tp = abs(take_profit_points) * tick_size
        
        # Para una posición SELL (venta en corto):
        # - Stop Loss: por encima del precio de entrada (para limitar pérdidas)
        # - Take Profit: por debajo del precio de entrada (para tomar ganancias)
        stop_loss_price_correct = entry_price + price_change_sl
        take_profit_price_correct = entry_price - price_change_tp
        
        print(f"\n💰 Cálculo para VENTA (SELL):")
        print(f"   Cambio de precio SL: {price_change_sl} ({abs(stop_loss_points)} puntos × {tick_size})")
        print(f"   Cambio de precio TP: {price_change_tp} ({abs(take_profit_points)} puntos × {tick_size})")
        print(f"   Stop Loss Price: {entry_price} + {price_change_sl} = {stop_loss_price_correct}")
        print(f"   Take Profit Price: {entry_price} - {price_change_tp} = {take_profit_price_correct}")
        
        # Verificar con el método de la clase para SELL
        stop_loss_price_method = oif_operator._calculate_price_from_points(
            entry_price, stop_loss_points, "SELL", instrument_info
        )
        take_profit_price_method = oif_operator._calculate_price_from_points(
            entry_price, take_profit_points, "SELL", instrument_info
        )
        
        print(f"\n✅ Verificación con método de clase para SELL:")
        print(f"   Stop Loss Price (método): {stop_loss_price_method}")
        print(f"   Take Profit Price (método): {take_profit_price_method}")
        print(f"   SL coincide: {'✅' if abs(stop_loss_price_correct - stop_loss_price_method) < 0.01 else '❌'}")
        print(f"   TP coincide: {'✅' if abs(take_profit_price_correct - take_profit_price_method) < 0.01 else '❌'}")
        
        # Verificar que los precios tienen sentido para SELL
        print(f"\n🔍 Análisis de precios para VENTA:")
        print(f"   Precio de entrada (venta): {entry_price}")
        print(f"   Precio actual: {current_price}")
        print(f"   Stop Loss: {stop_loss_price_method} (por encima de entrada)")
        print(f"   Take Profit: {take_profit_price_method} (por debajo de entrada)")
        print(f"   Diferencia SL: {stop_loss_price_method - entry_price}")
        print(f"   Diferencia TP: {entry_price - take_profit_price_method}")
        
        # Verificar que TP < Entry < SL para SELL
        if take_profit_price_method < entry_price < stop_loss_price_method:
            print(f"   ✅ Orden de precios correcta para SELL: TP < Entry < SL")
        else:
            print(f"   ❌ ERROR: Orden de precios incorrecta para SELL")
        
        # Verificar si el stop loss está por debajo del precio actual
        if stop_loss_price_method < current_price:
            print(f"   ⚠️  ADVERTENCIA: Stop Loss ({stop_loss_price_method}) está por debajo del precio actual ({current_price})")
            print(f"      Esto significa que el stop loss se activará inmediatamente")
        else:
            print(f"   ✅ Stop Loss ({stop_loss_price_method}) está por encima del precio actual ({current_price})")
            print(f"      El stop loss esperará a que el precio suba")
        
        # Verificar si el take profit está por debajo del precio actual
        if take_profit_price_method < current_price:
            print(f"   ✅ Take Profit ({take_profit_price_method}) está por debajo del precio actual ({current_price})")
            print(f"      El take profit se activará cuando el precio baje")
        else:
            print(f"   ⚠️  ADVERTENCIA: Take Profit ({take_profit_price_method}) está por encima del precio actual ({current_price})")
            print(f"      Esto significa que el take profit se activará inmediatamente")
        
        # Probar órdenes pendientes para SELL
        print(f"\n🔄 Enviando órdenes pendientes para SELL...")
        
        pending_orders = oif_operator.place_pending_orders_for_sell_market(
            asset=asset,
            entry_price=entry_price,
            stop_loss_points=stop_loss_points,  # POSITIVO para stop loss por encima
            take_profit_points=take_profit_points,  # POSITIVO para take profit por debajo
            order_id=order_id
        )
        
        print(f"✅ Órdenes enviadas exitosamente")
        print(f"\n📋 Información de órdenes pendientes:")
        print(pending_orders)
        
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
                        stop_price = parts[7]
                        oco_id = parts[8] if len(parts) > 8 else ""
                        order_id_part = parts[9] if len(parts) > 9 else ""
                        
                        print(f"      Action: {action}")
                        print(f"      Direction: {direction}")
                        print(f"      Order Type: {order_type}")
                        print(f"      Limit Price: '{limit_price}'")
                        print(f"      Stop Price: '{stop_price}'")
                        print(f"      OCO ID: '{oco_id}' {'✅' if oco_id == '' else '❌'}")
                        print(f"      Order ID: {order_id_part}")
                        
                        # Verificar precios para SELL
                        if order_type == "LIMIT" and direction == "SELL":
                            if limit_price:
                                try:
                                    limit_price_float = float(limit_price)
                                    print(f"      ✅ Stop Loss Price (SELL LIMIT): {limit_price_float}")
                                    if limit_price_float > entry_price:
                                        print(f"      ✅ Stop Loss está por encima del precio de entrada (correcto para SELL)")
                                    else:
                                        print(f"      ❌ Stop Loss está por debajo del precio de entrada (incorrecto para SELL)")
                                except ValueError:
                                    print(f"      ❌ Error: Limit price no es un número válido: '{limit_price}'")
                        elif order_type == "LIMIT" and direction == "BUY":
                            if limit_price:
                                try:
                                    limit_price_float = float(limit_price)
                                    print(f"      ✅ Take Profit Price (BUY LIMIT): {limit_price_float}")
                                    if limit_price_float < entry_price:
                                        print(f"      ✅ Take Profit está por debajo del precio de entrada (correcto para SELL)")
                                    else:
                                        print(f"      ❌ Take Profit está por encima del precio de entrada (incorrecto para SELL)")
                                except ValueError:
                                    print(f"      ❌ Error: Limit price no es un número válido: '{limit_price}'")
                        
            except Exception as e:
                print(f"      ❌ Error leyendo archivo: {e}")
            print()
        
        # Análisis del problema
        print("=" * 70)
        print("ANÁLISIS PARA ÓRDENES DE VENTA (SELL)")
        print("=" * 70)
        print("🔍 Configuración correcta para VENTA:")
        print("   - Precio actual: 23356")
        print("   - Precio de entrada: 20000 (venta en este precio)")
        print("   - La posición está en pérdida (precio subió)")
        print("   - Stop Loss debe estar por ENCIMA del precio de entrada")
        print("   - Take Profit debe estar por DEBAJO del precio de entrada")
        print()
        print("✅ LÓGICA PARA VENTA (SELL):")
        print("   - Vendiste en 20000, precio actual 23356 = pérdida de 3356 puntos")
        print("   - Stop Loss: Se activa cuando el precio SUBE hasta el nivel de stop")
        print("   - Take Profit: Se activa cuando el precio BAJA hasta el nivel de take profit")
        print("   - Stop Loss debe estar por encima de 20000 para limitar pérdidas")
        print("   - Take Profit debe estar por debajo de 20000 para tomar ganancias")
        
        print("\n" + "=" * 70)
        print("RECOMENDACIONES PARA VENTA")
        print("=" * 70)
        print("1. ✅ Usar puntos POSITIVOS para stop loss en ventas")
        print("2. ✅ Usar puntos POSITIVOS para take profit en ventas")
        print("3. ✅ El stop loss debe estar por encima del precio de entrada")
        print("4. ✅ El take profit debe estar por debajo del precio de entrada")
        print("5. 📊 Para compras (BUY), usar puntos NEGATIVOS para stop loss")
        
    except Exception as e:
        print(f"❌ Error durante la prueba: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_venta_corregido()
