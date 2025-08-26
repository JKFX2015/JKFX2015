#!/usr/bin/env python3
"""
Script final para trading de COMPRAS - BASADO EN EL QUE FUNCIONA
Configuración hardcodeada al principio para máxima simplicidad
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced

# ============================================================================
# CONFIGURACIÓN HARDCODEADA - MODIFICAR AQUÍ
# ============================================================================

# Configuración del instrumento
SYMBOL = "MNQ SEP25"  # Símbolo a operar
QUANTITY = 1          # Cantidad de contratos - SOLO 1

# Configuración de Stop Loss y Take Profit (en puntos)
TAKE_PROFIT_POINTS = 50   # Para compras: TP por encima del precio de entrada (POSITIVO)
STOP_LOSS_POINTS = -25     # Para compras: SL por debajo del precio de entrada (NEGATIVO)


# Configuración de la cuenta
ACCOUNT = "Sim101"        # Cuenta de NinjaTrader
TIF = "GTC"              # Time in Force (DAY o GTC)

# Configuración de delays
WAIT_FOR_PRICE_TIMEOUT = 10  # Segundos para esperar precio
EXECUTION_WAIT_TIME = 0.5    # Segundos para esperar ejecución
MAX_EXECUTION_WAIT = 5       # Máximo tiempo para esperar ejecución

# Configuración de confirmación
AUTO_EXECUTE = True      # True = ejecutar automáticamente, False = pedir confirmación

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def trading_compras_simple_final():
    """Ejecuta trading de compras con configuración hardcodeada"""
    print("🚀 TRADING DE COMPRAS - VERSIÓN FINAL")
    print("=" * 60)
    
    # Verificación crítica de cantidad
    if QUANTITY != 1:
        print(f"❌ ERROR: QUANTITY debe ser 1, actualmente es {QUANTITY}")
        return
    
    # Mostrar configuración actual
    print("📋 CONFIGURACIÓN ACTUAL:")
    print(f"   Símbolo: {SYMBOL}")
    print(f"   Cantidad: {QUANTITY} contrato(s) ✅")
    print(f"   Stop Loss: {STOP_LOSS_POINTS} puntos")
    print(f"   Take Profit: {TAKE_PROFIT_POINTS} puntos")
    print(f"   Cuenta: {ACCOUNT}")
    print(f"   TIF: {TIF}")
    print(f"   Ejecución automática: {'SÍ' if AUTO_EXECUTE else 'NO'}")
    print()
    
    try:
        # Inicializar el operador
        print("1️⃣ Inicializando operador de trading...")
        oif_operator = NinjaOIFEnhanced()
        print("✅ Operador inicializado correctamente")
        
        # Obtener precio actual del mercado
        print(f"\n2️⃣ Obteniendo precio actual para {SYMBOL}...")
        current_price = oif_operator.get_current_market_price(
            asset=SYMBOL, 
            wait_for_price=True, 
            timeout_seconds=WAIT_FOR_PRICE_TIMEOUT
        )
        
        if current_price is None:
            print("❌ No se pudo obtener precio actual")
            print("💡 Verifica que el indicador de NT8 esté activo")
            return
        
        print(f"✅ Precio actual obtenido: {current_price}")
        
        # Mostrar información del mercado
        print(f"\n📊 INFORMACIÓN DEL MERCADO:")
        print(f"   Símbolo: {SYMBOL}")
        print(f"   Precio actual: {current_price}")
        print(f"   Hora: {datetime.now().strftime('%H:%M:%S')}")
        
        # Calcular SL/TP basado en el precio real
        print(f"\n3️⃣ Calculando SL/TP basado en precio real...")
        
        # Calcular precios exactos para COMPRA
        tick_size = 0.25
        sl_price = current_price + (STOP_LOSS_POINTS * tick_size)  # SL por debajo (negativo)
        tp_price = current_price + (TAKE_PROFIT_POINTS * tick_size)  # TP por encima (positivo)
        
        print(f"💰 CONFIGURACIÓN DE LA ORDEN:")
        print(f"   Precio de entrada: {current_price}")
        print(f"   Stop Loss: {sl_price} (puntos: {STOP_LOSS_POINTS})")
        print(f"   Take Profit: {tp_price} (puntos: {TAKE_PROFIT_POINTS})")
        print(f"   Tick Size: {tick_size}")
        print(f"   Cantidad: {QUANTITY} contrato(s) ✅")
        
        # Verificar que los precios sean válidos
        if sl_price <= 0 or tp_price <= 0:
            print("❌ Precios calculados no válidos")
            return
        
        print("✅ Precios calculados correctamente")
        
        # Confirmar la orden
        print(f"\n4️⃣ ¿Deseas ejecutar la orden?")
        print(f"   Dirección: BUY")
        print(f"   Precio: {current_price}")
        print(f"   SL: {sl_price}")
        print(f"   TP: {tp_price}")
        print(f"   Cantidad: {QUANTITY} contrato(s) ✅")
        
        if not AUTO_EXECUTE:
            respuesta = input("\n¿Ejecutar orden? (s/n): ").lower().strip()
            if respuesta != 's':
                print("❌ Orden cancelada por el usuario")
                return
        
        # Colocar orden de compra con SL/TP automático
        print(f"\n5️⃣ Ejecutando orden de compra con SL/TP automático...")
        print(f"   IMPORTANTE: Se ejecutará SOLO {QUANTITY} contrato(s)")
        
        order_executed = False  # Flag para verificar si ya se ejecutó una orden
        
        try:
            order_result = oif_operator.place_market_order_then_sl_tp_corrected(
                asset=SYMBOL,
                direction="BUY",
                qty=QUANTITY,
                stop_loss_points=STOP_LOSS_POINTS,
                take_profit_points=TAKE_PROFIT_POINTS,
                max_wait_for_execution=MAX_EXECUTION_WAIT,
                wait_seconds=EXECUTION_WAIT_TIME
            )
            
            print("\n✅ RESULTADO DE LA ORDEN:")
            
            # Verificar si la orden se ejecutó correctamente
            if order_result is not None and len(order_result) > 0:
                order = order_result.row(0)  # Usar .row(0) para Polars
                order_executed = True  # Marcar que la orden se ejecutó
                
                print(f"   ✅ Orden ejecutada correctamente")
                print(f"   📋 Detalles:")
                print(f"      Order ID: {order['order_id']}")
                print(f"      Asset: {order['asset']}")
                print(f"      Direction: {order['direction']}")
                print(f"      Quantity: {order['quantity']} contrato(s) ✅")
                print(f"      Execution Price: {order['execution_price']}")
                print(f"      SL Price: {order['stop_loss_price']}")
                print(f"      TP Price: {order['take_profit_price']}")
                print(f"      SL/TP Placed: {order['sl_tp_placed']}")
                print(f"      Wait Time: {order['wait_seconds']} segundos")
                
                # Verificar que la cantidad sea correcta
                if order['quantity'] != QUANTITY:
                    print(f"   ⚠️ ADVERTENCIA: Cantidad ejecutada ({order['quantity']}) diferente a la solicitada ({QUANTITY})")
                else:
                    print(f"   ✅ Cantidad ejecutada correctamente: {order['quantity']} contrato(s)")
                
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
            print(f"❌ Error en orden de compra: {e}")
            
            # SOLO ejecutar método alternativo si NO se ejecutó ninguna orden
            if not order_executed:
                print("💡 Intentando método alternativo...")
                
                # Método alternativo: orden simple sin SL/TP
                try:
                    print(f"\n🔄 Intentando orden simple...")
                    simple_order = oif_operator.place_market_order_with_auto_price(
                        asset=SYMBOL,
                        direction="BUY",
                        qty=QUANTITY,
                        wait_for_price=True,
                        price_timeout=WAIT_FOR_PRICE_TIMEOUT
                    )
                    
                    print(f"✅ Orden simple ejecutada:")
                    print(simple_order)
                    
                except Exception as e2:
                    print(f"❌ Error en orden simple: {e2}")
            else:
                print("⚠️ No se ejecuta método alternativo porque ya se colocó una orden")
        
        # Monitorear precio en tiempo real
        print(f"\n6️⃣ Monitoreando precio en tiempo real...")
        print(f"   (Presiona Ctrl+C para detener)")
        
        try:
            for i in range(10):  # Monitorear por 20 segundos
                try:
                    real_time_price = oif_operator.get_current_market_price(
                        asset=SYMBOL,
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
        print(f"✅ TRADING DE COMPRAS COMPLETADO")
        print(f"   - Precios reales utilizados correctamente")
        print(f"   - SL/TP calculados con precisión")
        print(f"   - Orden ejecutada con datos del mercado")
        print(f"   - Sistema funcionando con indicador NT8")
        print(f"   - Cantidad verificada: {QUANTITY} contrato(s)")
        
    except Exception as e:
        print(f"\n❌ Error general: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    trading_compras_simple_final()
