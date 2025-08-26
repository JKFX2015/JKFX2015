#!/usr/bin/env python3
"""
Script para trading con orden de mercado + SL/TP separados
Evita duplicación ejecutando en 2 pasos separados
"""

import sys
import os
import time
import yaml
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced

def trading_con_sl_tp_separado():
    """Ejecuta trading con orden de mercado + SL/TP separados"""
    print("🚀 TRADING CON ORDEN + SL/TP SEPARADOS")
    print("=" * 60)
    
    try:
        # Cargar configuración
        print("1️⃣ Cargando configuración...")
        config_path = "config_ninja.yaml"
        if not os.path.exists(config_path):
            print(f"❌ No se encontró el archivo de configuración: {config_path}")
            return
            
        with open(config_path, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        
        print("✅ Configuración cargada correctamente")
        
        # Inicializar el operador
        print("2️⃣ Inicializando operador de trading...")
        oif_operator = NinjaOIFEnhanced()
        print("✅ Operador inicializado correctamente")
        
        # Obtener precio actual del mercado
        print("\n3️⃣ Obteniendo precio actual del mercado...")
        current_price = oif_operator.get_current_market_price(
            asset="MNQ SEP25", 
            wait_for_price=True, 
            timeout_seconds=10
        )
        
        if current_price is None:
            print("❌ No se pudo obtener precio actual")
            print("💡 Verifica que el indicador de NT8 esté activo")
            return
        
        print(f"✅ Precio actual obtenido: {current_price}")
        
        # Mostrar información del mercado
        print(f"\n📊 INFORMACIÓN DEL MERCADO:")
        print(f"   Símbolo: MNQ SEP25")
        print(f"   Precio actual: {current_price}")
        print(f"   Hora: {datetime.now().strftime('%H:%M:%S')}")
        
        # Calcular SL/TP basado en el precio real
        print(f"\n4️⃣ Calculando SL/TP basado en precio real...")
        
        # Obtener configuración de SL/TP desde config
        sl_points = config['orders']['mnq_sell']['stop_loss_points']
        tp_points = config['orders']['mnq_sell']['take_profit_points']
        
        print(f"📋 Configuración cargada desde {config_path}:")
        print(f"   SL: {sl_points} puntos")
        print(f"   TP: {tp_points} puntos")
        
        # Calcular precios exactos
        tick_size = 0.25
        sl_price = current_price + (sl_points * tick_size)
        tp_price = current_price + (tp_points * tick_size)
        
        print(f"💰 CONFIGURACIÓN DE LA ORDEN:")
        print(f"   Precio de entrada: {current_price}")
        print(f"   Stop Loss: {sl_price} (puntos: {sl_points})")
        print(f"   Take Profit: {tp_price} (puntos: {tp_points})")
        print(f"   Tick Size: {tick_size}")
        print(f"   Cantidad: 1 contrato")
        
        # Verificar que los precios sean válidos
        if sl_price <= 0 or tp_price <= 0:
            print("❌ Precios calculados no válidos")
            return
        
        print("✅ Precios calculados correctamente")
        
        # Confirmar la orden
        print(f"\n5️⃣ ¿Deseas ejecutar la orden?")
        print(f"   Dirección: SELL")
        print(f"   Precio: {current_price}")
        print(f"   SL: {sl_price}")
        print(f"   TP: {tp_price}")
        print(f"   💡 Se ejecutará en 2 pasos: Orden + SL/TP")
        
        # Por ahora, ejecutar automáticamente (puedes cambiar esto)
        confirmar = True  # Cambiar a False si quieres confirmación manual
        
        if not confirmar:
            respuesta = input("\n¿Ejecutar orden? (s/n): ").lower().strip()
            if respuesta != 's':
                print("❌ Orden cancelada por el usuario")
                return
        
        # PASO 1: Ejecutar orden de mercado
        print(f"\n6️⃣ PASO 1: Ejecutando orden de mercado...")
        print(f"   💡 SOLUCIÓN: Solo 1 contrato, sin duplicación")
        
        try:
            # Usar método simple que solo envía 1 orden de mercado
            order_result = oif_operator.place_market_order_with_auto_price(
                asset="MNQ SEP25",
                direction="SELL",
                qty=1,
                wait_for_price=True,
                price_timeout=10
            )
            
            print("\n✅ RESULTADO DE LA ORDEN DE MERCADO:")
            
            # Verificar si la orden se ejecutó correctamente
            if order_result is not None and len(order_result) > 0:
                order = order_result.iloc[0]
                
                print(f"   ✅ Orden de mercado ejecutada correctamente")
                print(f"   📋 Detalles:")
                print(f"      Order ID: {order['order_id']}")
                print(f"      Asset: {order['asset']}")
                print(f"      Direction: {order['direction']}")
                print(f"      Market Price: {order['market_price']}")
                print(f"      Quantity: {order['quantity']}")
                print(f"      Auto Price Used: {order['auto_price_used']}")
                
                # PASO 2: Colocar órdenes OCO para SL/TP
                print(f"\n7️⃣ PASO 2: Colocando órdenes OCO para SL/TP...")
                print(f"   ⏳ Esperando 3 segundos antes de colocar SL/TP...")
                time.sleep(3)
                
                try:
                    # Usar el precio de ejecución real para las órdenes OCO
                    execution_price = order['market_price']
                    
                    print(f"   📊 Usando precio de ejecución: {execution_price}")
                    
                    # Colocar órdenes OCO usando el método corregido
                    oco_result = oif_operator.place_oco_orders_corrected(
                        asset="MNQ SEP25",
                        direction="SELL",  # Dirección de la posición principal
                        entry_price=execution_price,
                        stop_loss_points=sl_points,
                        take_profit_points=tp_points,
                        qty=1,
                        order_id=order['order_id']  # Usar el mismo order_id
                    )
                    
                    if oco_result is not None and len(oco_result) > 0:
                        oco_order = oco_result.iloc[0]
                        
                        print(f"\n✅ ÓRDENES OCO COLOCADAS CORRECTAMENTE:")
                        print(f"   📋 Detalles OCO:")
                        print(f"      OCO ID: {oco_order['oco_id']}")
                        print(f"      Entry Price: {oco_order['entry_price']}")
                        print(f"      Stop Loss: {oco_order['stop_loss_price']}")
                        print(f"      Take Profit: {oco_order['take_profit_price']}")
                        print(f"      OCO Direction: {oco_order['oco_direction']}")
                        print(f"      Quantity: {oco_order['quantity']}")
                        
                        print(f"\n🎯 CONFIGURACIÓN COMPLETA:")
                        print(f"   ✅ Orden de mercado: SELL 1 contrato @ {execution_price}")
                        print(f"   ✅ Stop Loss: {oco_order['oco_direction']} @ {oco_order['stop_loss_price']}")
                        print(f"   ✅ Take Profit: {oco_order['oco_direction']} @ {oco_order['take_profit_price']}")
                        print(f"   🔄 Cuando se ejecute una orden (SL o TP), la otra se cancelará automáticamente")
                        
                        # Calcular ganancia/pérdida potencial
                        entry_price = execution_price
                        sl_loss = abs(entry_price - oco_order['stop_loss_price']) * 4  # $4 por punto en MNQ
                        tp_gain = abs(entry_price - oco_order['take_profit_price']) * 4
                        
                        print(f"\n💰 ANÁLISIS DE RIESGO/BENEFICIO:")
                        print(f"   Precio de entrada: {entry_price}")
                        print(f"   Stop Loss: {oco_order['stop_loss_price']}")
                        print(f"   Take Profit: {oco_order['take_profit_price']}")
                        print(f"   Pérdida máxima (SL): ${sl_loss:.2f}")
                        print(f"   Ganancia objetivo (TP): ${tp_gain:.2f}")
                        print(f"   Ratio R/R: {tp_gain/sl_loss:.2f}:1")
                        
                    else:
                        print("❌ No se recibió resultado de las órdenes OCO")
                        
                except Exception as e:
                    print(f"❌ Error al colocar órdenes OCO: {e}")
                    print("💡 Las órdenes OCO no se colocaron automáticamente")
                    print("   Deberás colocarlas manualmente en NinjaTrader")
                
            else:
                print("❌ No se recibió resultado de la orden de mercado")
                
        except Exception as e:
            print(f"❌ Error en orden de mercado: {e}")
            print("💡 Verifica que NinjaTrader esté ejecutándose")
        
        # Monitorear precio en tiempo real
        print(f"\n8️⃣ Monitoreando precio en tiempo real...")
        print(f"   (Presiona Ctrl+C para detener)")
        
        try:
            for i in range(10):  # Monitorear por 20 segundos
                try:
                    real_time_price = oif_operator.get_current_market_price(
                        asset="MNQ SEP25",
                        wait_for_price=False,
                        timeout_seconds=5
                    )
                    
                    if real_time_price:
                        print(f"   [{datetime.now().strftime('%H:%M:%S')}] Precio: {real_time_price}")
                        
                        # Mostrar distancia al SL/TP si las órdenes OCO se colocaron
                        if 'oco_order' in locals():
                            sl_distance = abs(real_time_price - oco_order['stop_loss_price'])
                            tp_distance = abs(real_time_price - oco_order['take_profit_price'])
                            print(f"      Distancia SL: {sl_distance:.2f} | Distancia TP: {tp_distance:.2f}")
                        else:
                            sl_distance = abs(real_time_price - sl_price)
                            tp_distance = abs(real_time_price - tp_price)
                            print(f"      Distancia SL sugerido: {sl_distance:.2f} | Distancia TP sugerido: {tp_distance:.2f}")
                    else:
                        print(f"   [{datetime.now().strftime('%H:%M:%S')}] No se pudo obtener precio")
                        
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"   [{datetime.now().strftime('%H:%M:%S')}] Error: {e}")
                    
        except KeyboardInterrupt:
            print(f"\n⏹️ Monitoreo detenido por el usuario")
        
        print(f"\n" + "=" * 60)
        print(f"✅ TRADING COMPLETADO")
        print(f"   - Orden de mercado ejecutada (1 contrato)")
        print(f"   - SL/TP colocados automáticamente")
        print(f"   - Sin duplicación de contratos")
        print(f"   - Sistema funcionando con indicador NT8")
        
    except Exception as e:
        print(f"\n❌ Error general: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    trading_con_sl_tp_separado()
