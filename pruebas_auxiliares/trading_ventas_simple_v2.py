#!/usr/bin/env python3
"""
Script simple para trading de VENTAS - VERSIÓN 2
Método simplificado para evitar ejecuciones múltiples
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
STOP_LOSS_POINTS = 100    # Para ventas: SL por encima del precio de entrada
TAKE_PROFIT_POINTS = 200  # Para ventas: TP por debajo del precio de entrada

# Configuración de la cuenta
ACCOUNT = "Sim101"        # Cuenta de NinjaTrader
TIF = "GTC"              # Time in Force (DAY o GTC)

# Configuración de delays
WAIT_FOR_PRICE_TIMEOUT = 10  # Segundos para esperar precio
EXECUTION_WAIT_TIME = 3      # Segundos para esperar ejecución

# Configuración de confirmación
AUTO_EXECUTE = True      # True = ejecutar automáticamente, False = pedir confirmación

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def trading_ventas_simple_v2():
    """Ejecuta trading de ventas con método simplificado"""
    print("🚀 TRADING DE VENTAS - VERSIÓN 2 (SIMPLIFICADA)")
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
        
        # Verificar configuración del operador
        print(f"\n🔍 VERIFICANDO CONFIGURACIÓN:")
        print(f"   Cantidad por defecto del operador: {oif_operator.default_quantity}")
        print(f"   Cuenta por defecto: {oif_operator.default_account}")
        
        # Obtener precio actual del mercado
        print(f"\n2️⃣ Obteniendo precio actual para {SYMBOL}...")
        current_price = oif_operator.get_current_market_price(
            asset=SYMBOL, 
            wait_for_price=True, 
            timeout_seconds=WAIT_FOR_PRICE_TIMEOUT
        )
        
        if current_price is None:
            print("❌ No se pudo obtener precio actual")
            return
        
        print(f"✅ Precio actual obtenido: {current_price}")
        
        # Calcular SL/TP basado en el precio real
        print(f"\n3️⃣ Calculando SL/TP basado en precio real...")
        
        # Para ventas: SL por encima, TP por debajo
        tick_size = 0.25  # Tick size para MNQ
        sl_price = current_price + (STOP_LOSS_POINTS * tick_size)  # SL por encima
        tp_price = current_price - (TAKE_PROFIT_POINTS * tick_size)  # TP por debajo
        
        print(f"💰 CONFIGURACIÓN DE LA ORDEN:")
        print(f"   Precio de entrada: {current_price}")
        print(f"   Stop Loss: {sl_price} (puntos: {STOP_LOSS_POINTS})")
        print(f"   Take Profit: {tp_price} (puntos: {TAKE_PROFIT_POINTS})")
        print(f"   Cantidad: {QUANTITY} contrato(s) ✅")
        
        # Confirmar la orden
        print(f"\n4️⃣ ¿Deseas ejecutar la orden?")
        print(f"   Dirección: SELL")
        print(f"   Precio: {current_price}")
        print(f"   SL: {sl_price}")
        print(f"   TP: {tp_price}")
        print(f"   Cantidad: {QUANTITY} contrato(s) ✅")
        
        if not AUTO_EXECUTE:
            respuesta = input("\n¿Ejecutar orden? (s/n): ").lower().strip()
            if respuesta != 's':
                print("❌ Orden cancelada por el usuario")
                return
        
        # MÉTODO SIMPLIFICADO: Orden de mercado simple
        print(f"\n5️⃣ Ejecutando orden de mercado simple...")
        print(f"   IMPORTANTE: Se ejecutará SOLO {QUANTITY} contrato(s)")
        
        try:
            # Usar método simple sin SL/TP automático
            simple_order = oif_operator.place_market_order_with_auto_price(
                asset=SYMBOL,
                direction="SELL",
                qty=QUANTITY,  # Cantidad explícita
                wait_for_price=True,
                price_timeout=WAIT_FOR_PRICE_TIMEOUT
            )
            
            print("\n✅ RESULTADO DE LA ORDEN SIMPLE:")
            print(f"   Orden ejecutada: {simple_order}")
            
            # Esperar un momento para que se procese
            print(f"\n⏳ Esperando {EXECUTION_WAIT_TIME} segundos para procesamiento...")
            time.sleep(EXECUTION_WAIT_TIME)
            
            # Ahora colocar SL/TP manualmente
            print(f"\n6️⃣ Colocando SL/TP manualmente...")
            
            # Colocar Stop Loss
            print(f"   Colocando Stop Loss en {sl_price}...")
            sl_order = oif_operator.place_stop_order(
                asset=SYMBOL,
                direction="BUY",  # Para cerrar posición SELL
                qty=QUANTITY,
                stop_price=sl_price,
                account=ACCOUNT,
                tif=TIF
            )
            print(f"   Stop Loss colocado: {sl_order}")
            
            # Colocar Take Profit
            print(f"   Colocando Take Profit en {tp_price}...")
            tp_order = oif_operator.place_limit_order(
                asset=SYMBOL,
                direction="BUY",  # Para cerrar posición SELL
                qty=QUANTITY,
                limit_price=tp_price,
                account=ACCOUNT,
                tif=TIF
            )
            print(f"   Take Profit colocado: {tp_order}")
            
            print(f"\n✅ ÓRDENES COLOCADAS MANUALMENTE:")
            print(f"   - Orden de mercado: SELL {QUANTITY} contrato(s) a mercado")
            print(f"   - Stop Loss: BUY {QUANTITY} contrato(s) en {sl_price}")
            print(f"   - Take Profit: BUY {QUANTITY} contrato(s) en {tp_price}")
            print(f"   - IMPORTANTE: Cancela manualmente una de las órdenes cuando se ejecute la otra")
            
            # Calcular ganancia/pérdida potencial
            sl_loss = abs(current_price - sl_price) * 4  # $4 por punto en MNQ
            tp_gain = abs(current_price - tp_price) * 4
            
            print(f"\n💰 ANÁLISIS DE RIESGO/BENEFICIO:")
            print(f"   Pérdida máxima (SL): ${sl_loss:.2f}")
            print(f"   Ganancia objetivo (TP): ${tp_gain:.2f}")
            print(f"   Ratio R/R: {tp_gain/sl_loss:.2f}:1")
            
        except Exception as e:
            print(f"❌ Error en orden: {e}")
            import traceback
            traceback.print_exc()
        
        # Monitorear precio en tiempo real
        print(f"\n7️⃣ Monitoreando precio en tiempo real...")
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
                        
                        # Mostrar distancia al SL/TP
                        sl_distance = abs(real_time_price - sl_price)
                        tp_distance = abs(real_time_price - tp_price)
                        print(f"      Distancia SL: {sl_distance:.2f} | Distancia TP: {tp_distance:.2f}")
                    else:
                        print(f"   [{datetime.now().strftime('%H:%M:%S')}] No se pudo obtener precio")
                        
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"   [{datetime.now().strftime('%H:%M:%S')}] Error: {e}")
                    
        except KeyboardInterrupt:
            print(f"\n⏹️ Monitoreo detenido por el usuario")
        
        print(f"\n" + "=" * 60)
        print(f"✅ TRADING DE VENTAS V2 COMPLETADO")
        print(f"   - Método simplificado utilizado")
        print(f"   - Orden de mercado ejecutada")
        print(f"   - SL/TP colocados manualmente")
        print(f"   - Cantidad verificada: {QUANTITY} contrato(s)")
        print(f"   - IMPORTANTE: Cancela manualmente una orden cuando se ejecute la otra")
        
    except Exception as e:
        print(f"\n❌ Error general: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    trading_ventas_simple_v2()
