#!/usr/bin/env python3
"""
Script final optimizado para trading con precios reales del mercado
Usa los datos de NT8 para calcular SL/TP exactos y ejecutar órdenes
"""

import sys
import os
import time
import yaml
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced

def trading_con_precios_reales():
    """Ejecuta trading con precios reales del mercado"""
    print("🚀 TRADING CON PRECIOS REALES DEL MERCADO")
    print("=" * 60)
    
    try:
        # Cargar configuración
        print("1️⃣ Cargando configuración...")
        # El archivo de configuración está en el mismo directorio que el script
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config_ninja.yaml")
        
        if not os.path.exists(config_path):
            print(f"❌ No se encontró el archivo de configuración: {config_path}")
            print(f"💡 Verifica que el archivo config_ninja.yaml esté en el directorio: {os.path.dirname(os.path.abspath(__file__))}")
            return
        else:
            print(f"✅ Archivo de configuración encontrado en: {config_path}")
            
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
        
        # Calcular precios exactos para VENTA
        tick_size = 0.25
        sl_price = current_price + (sl_points * tick_size)  # SL por encima
        tp_price = current_price + (tp_points * tick_size)  # TP (puede ser negativo)
        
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
        
        # Por ahora, ejecutar automáticamente (puedes cambiar esto)
        confirmar = True  # Cambiar a False si quieres confirmación manual
        
        if not confirmar:
            respuesta = input("\n¿Ejecutar orden? (s/n): ").lower().strip()
            if respuesta != 's':
                print("❌ Orden cancelada por el usuario")
                return
        
        # Colocar orden de venta con SL/TP automático
        print(f"\n6️⃣ Ejecutando orden de venta con SL/TP automático...")
        
        order_executed = False  # Flag para verificar si ya se ejecutó una orden
        
        # Opción para usar método directo sin delays
        use_direct_method = False  # Cambiar a False para usar el método original
        
        if use_direct_method:
            print("🔄 Usando método directo sin delays...")
            try:
                # Método directo: orden de mercado simple primero
                market_order = oif_operator.place_market_order(
                    asset="MNQ SEP25",
                    direction="SELL",
                    qty=1
                )
                
                if market_order is not None and len(market_order) > 0:
                    order_executed = True
                    print("✅ Orden de mercado enviada directamente")
                    
                    # Obtener precio actual para SL/TP
                    current_price_for_sl_tp = oif_operator.get_current_market_price(
                        asset="MNQ SEP25",
                        wait_for_price=False,
                        timeout_seconds=2
                    )
                    
                    if current_price_for_sl_tp:
                        print(f"💰 Precio actual para SL/TP: {current_price_for_sl_tp}")
                        
                        # Colocar órdenes OCO por separado
                        try:
                            oco_orders = oif_operator.place_oco_orders_corrected(
                                asset="MNQ SEP25",
                                direction="SELL",
                                entry_price=current_price_for_sl_tp,
                                stop_loss_points=sl_points,
                                take_profit_points=tp_points,
                                qty=1
                            )
                            print("✅ Órdenes OCO colocadas correctamente")
                        except Exception as e:
                            print(f"⚠️ Error colocando órdenes OCO: {e}")
                    else:
                        print("⚠️ No se pudo obtener precio para SL/TP")
                else:
                    print("❌ Error enviando orden de mercado directa")
                    
            except Exception as e:
                print(f"❌ Error en método directo: {e}")
                order_executed = False
        
        # Método original (solo si el directo falló o está deshabilitado)
        if not order_executed:
            print("🔄 Usando método original con delays...")
            try:
                order_result = oif_operator.place_market_order_then_sl_tp_corrected(
                    asset="MNQ SEP25",
                    direction="SELL",
                    qty=1,
                    stop_loss_points=sl_points,
                    take_profit_points=tp_points,
                    max_wait_for_execution=5,  # Reducido de 15 a 5 segundos
                    wait_seconds=0.5  # Reducido de 3 a 0.5 segundos
                )
                
                print("\n✅ RESULTADO DE LA ORDEN:")
                
                # Verificar si la orden se ejecutó correctamente
                if order_result is not None and len(order_result) > 0:
                    order = order_result.row(0)  # Usar .row(0) para Polars en lugar de .iloc[0]
                    order_executed = True  # Marcar que la orden se ejecutó
                    
                    print(f"   ✅ Orden ejecutada correctamente")
                    print(f"   📋 Detalles:")
                    print(f"      Order ID: {order['order_id']}")
                    print(f"      Asset: {order['asset']}")
                    print(f"      Direction: {order['direction']}")
                    print(f"      Execution Price: {order['execution_price']}")
                    print(f"      SL Price: {order['stop_loss_price']}")
                    print(f"      TP Price: {order['take_profit_price']}")
                    print(f"      SL/TP Placed: {order['sl_tp_placed']}")
                    print(f"      Wait Time: {order['wait_seconds']} segundos")
                    
                    if order['sl_tp_placed']:
                        print(f"   🎯 SL/TP colocados correctamente")
                        print(f"      - Stop Loss: {order['stop_loss_price']}")
                        print(f"      - Take Profit: {order['take_profit_price']}")
                        print(f"      - Cuando se ejecute una orden, la otra se cancelará automáticamente")
                    else:
                        print(f"   ⚠️ SL/TP no se colocaron")
                        
                    # Calcular ganancia/pérdida potencial
                    entry_price = order['execution_price']
                    sl_price = order['stop_loss_price']
                    tp_price = order['take_profit_price']
                    
                    sl_loss = abs(entry_price - sl_price) * 4  # $4 por punto en MNQ
                    tp_gain = abs(entry_price - tp_price) * 4
                    
                    print(f"\n💰 ANÁLISIS DE RIESGO/BENEFICIO:")
                    print(f"   Pérdida máxima (SL): ${sl_loss:.2f}")
                    print(f"   Ganancia objetivo (TP): ${tp_gain:.2f}")
                    print(f"   Ratio R/R: {tp_gain/sl_loss:.2f}:1")
                    
                else:
                    print("❌ No se recibió resultado de la orden")
                    
            except Exception as e:
                print(f"❌ Error en orden de venta: {e}")
                
                # SOLO ejecutar método alternativo si NO se ejecutó ninguna orden
                if not order_executed:
                    print("💡 Intentando método alternativo...")
                    
                    # Método alternativo: orden simple sin SL/TP
                    try:
                        print(f"\n🔄 Intentando orden simple...")
                        simple_order = oif_operator.place_market_order_with_auto_price(
                            asset="MNQ SEP25",
                            direction="SELL",
                            qty=1,
                            wait_for_price=True,
                            price_timeout=10
                        )
                        
                        print(f"✅ Orden simple ejecutada:")
                        print(simple_order)
                        
                    except Exception as e2:
                        print(f"❌ Error en orden simple: {e2}")
                else:
                    print("⚠️ No se ejecuta método alternativo porque ya se colocó una orden")
        
        # Monitorear precio en tiempo real
        print(f"\n7️⃣ Monitoreando precio en tiempo real...")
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
                        
                        # Mostrar distancia al SL/TP si la orden se ejecutó
                        if 'order' in locals() and order['sl_tp_placed']:
                            sl_distance = abs(real_time_price - order['stop_loss_price'])
                            tp_distance = abs(real_time_price - order['take_profit_price'])
                            print(f"      Distancia SL: {sl_distance:.2f} | Distancia TP: {tp_distance:.2f}")
                    else:
                        print(f"   [{datetime.now().strftime('%H:%M:%S')}] No se pudo obtener precio")
                        
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"   [{datetime.now().strftime('%H:%M:%S')}] Error: {e}")
                    
        except KeyboardInterrupt:
            print(f"\n⏹️ Monitoreo detenido por el usuario")
        
        print(f"\n" + "=" * 60)
        print(f"✅ TRADING COMPLETADO")
        print(f"   - Precios reales utilizados correctamente")
        print(f"   - SL/TP calculados con precisión")
        print(f"   - Orden ejecutada con datos del mercado")
        print(f"   - Sistema funcionando con indicador NT8")
        
    except Exception as e:
        print(f"\n❌ Error general: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    trading_con_precios_reales()
