#!/usr/bin/env python3
"""
Script de prueba que usa precios reales del mercado para las órdenes
Combina el sistema de órdenes con el lector de precios en tiempo real
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced
from get_current_price import MarketPriceReader

def test_ordenes_con_precio_real():
    """Prueba órdenes usando precios reales del mercado"""
    
    print("=" * 70)
    print("PRUEBA DE ÓRDENES CON PRECIO REAL DEL MERCADO")
    print("=" * 70)
    
    try:
        # Inicializar el operador OIF
        oif_operator = NinjaOIFEnhanced()
        
        # Inicializar el lector de precios
        price_reader = MarketPriceReader()
        
        print(f"📁 Directorio de entrada: {oif_operator.incoming_path}")
        print(f"✅ NinjaTrader 8 está ejecutándose: {oif_operator._is_ninja_trader_running()}")
        
        # Verificar que el archivo de datos existe
        if not os.path.exists(price_reader.file_path):
            print(f"❌ ERROR: No se encuentra el archivo de datos: {price_reader.file_path}")
            print("   Asegúrate de que:")
            print("   1. El indicador de NT8 esté activo")
            print("   2. El archivo C:\\temp\\nt8_data.txt exista")
            print("   3. NinjaTrader 8 esté ejecutándose")
            return
        
        print(f"✅ Archivo de datos encontrado: {price_reader.file_path}")
        
        # Obtener precio actual del mercado
        print(f"\n📊 Obteniendo precio actual del mercado...")
        current_price = price_reader.get_latest_price("NAS100")  # Para MNQ SEP25
        
        if current_price is None:
            print("❌ No se pudo obtener precio actual")
            print("   Verifica que el indicador de NT8 esté enviando datos")
            return
        
        print(f"✅ Precio actual del mercado: {current_price}")
        
        # Configuración de la orden
        asset = "MNQ SEP25"
        direction = "SELL"  # Configurado para ventas
        stop_loss_points = 100   # 100 puntos por encima del precio actual
        take_profit_points = -100 # 100 puntos por debajo del precio actual
        
        order_id = f"TEST_PRECIO_REAL_{int(time.time())}"
        
        print(f"\n📋 Configuración de la orden:")
        print(f"   Asset: {asset}")
        print(f"   Dirección: {direction}")
        print(f"   Precio actual: {current_price}")
        print(f"   Stop Loss: {stop_loss_points} puntos por encima")
        print(f"   Take Profit: {take_profit_points} puntos por debajo")
        print(f"   Order ID: {order_id}")
        
        # Obtener información del instrumento
        instrument_info = oif_operator._get_instrument_info(asset)
        tick_size = instrument_info.get('tick_size', 0.25)
        
        # Calcular precios de SL y TP
        price_change_sl = abs(stop_loss_points) * tick_size
        price_change_tp = abs(take_profit_points) * tick_size
        
        # Para una posición SELL (venta en corto):
        # - Stop Loss: por encima del precio actual (para limitar pérdidas)
        # - Take Profit: por debajo del precio actual (para tomar ganancias)
        stop_loss_price = current_price + price_change_sl
        take_profit_price = current_price - price_change_tp
        
        print(f"\n💰 Cálculo de precios basado en precio real:")
        print(f"   Tick Size: {tick_size}")
        print(f"   Cambio de precio SL: {price_change_sl} ({abs(stop_loss_points)} puntos × {tick_size})")
        print(f"   Cambio de precio TP: {price_change_tp} ({abs(take_profit_points)} puntos × {tick_size})")
        print(f"   Stop Loss Price: {current_price} + {price_change_sl} = {stop_loss_price}")
        print(f"   Take Profit Price: {current_price} - {price_change_tp} = {take_profit_price}")
        
        # Verificar que los precios tienen sentido
        print(f"\n🔍 Análisis de precios:")
        print(f"   Precio actual: {current_price}")
        print(f"   Stop Loss: {stop_loss_price} (por encima del precio actual)")
        print(f"   Take Profit: {take_profit_price} (por debajo del precio actual)")
        print(f"   Diferencia SL: {stop_loss_price - current_price}")
        print(f"   Diferencia TP: {current_price - take_profit_price}")
        
        # Verificar que TP < Current < SL
        if take_profit_price < current_price < stop_loss_price:
            print(f"   ✅ Orden de precios correcta: TP < Current < SL")
        else:
            print(f"   ❌ ERROR: Orden de precios incorrecta")
            return
        
        # Crear órdenes manualmente con los precios correctos
        print(f"\n🔄 Creando órdenes con precio real del mercado...")
        
        # Orden de Stop Loss (SELL LIMIT por encima del precio actual)
        sl_order = {
            "action": "PLACE",
            "account": oif_operator.default_account,
            "asset": asset,
            "direction": "SELL",
            "qty": oif_operator.default_quantity,
            "order_type": "LIMIT",
            "limit_price": stop_loss_price,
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
            "limit_price": take_profit_price,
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
        
        print(f"✅ Órdenes enviadas exitosamente con precio real del mercado")
        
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
        print("ANÁLISIS FINAL - PRECIO REAL DEL MERCADO")
        print("=" * 70)
        print("✅ Ventajas del precio real:")
        print("   - Las órdenes se basan en el precio actual del mercado")
        print("   - No hay precios fijos que puedan estar desactualizados")
        print("   - El sistema es dinámico y se adapta al mercado")
        print()
        print("📊 Resultado:")
        print(f"   - Precio actual: {current_price}")
        print(f"   - Stop Loss: {stop_loss_price} (por encima del precio actual)")
        print(f"   - Take Profit: {take_profit_price} (por debajo del precio actual)")
        print("   - Ambas órdenes están en rango correcto")
        print("   - El sistema funciona correctamente con precios reales")
        
        print("\n" + "=" * 70)
        print("RECOMENDACIONES")
        print("=" * 70)
        print("1. ✅ Mantener el indicador de NT8 activo para obtener precios reales")
        print("2. ✅ Usar este sistema en lugar del precio fijo de 20000.0")
        print("3. ✅ El sistema ahora es dinámico y se adapta al mercado")
        print("4. 📊 Monitorear que las órdenes se ejecuten según el precio actual")
        print("5. 🔄 Si el precio cambia significativamente, recalcular SL/TP")
        
    except Exception as e:
        print(f"❌ Error durante la prueba: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ordenes_con_precio_real()
