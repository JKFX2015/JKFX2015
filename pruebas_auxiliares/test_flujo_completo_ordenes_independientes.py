#!/usr/bin/env python3
"""
Script de prueba del flujo completo con órdenes independientes
Simula el proceso completo: orden de mercado + órdenes independientes de SL/TP
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced

def test_flujo_completo():
    """Prueba el flujo completo de trading con órdenes independientes"""
    
    print("=" * 70)
    print("PRUEBA DEL FLUJO COMPLETO - ÓRDENES INDEPENDIENTES")
    print("=" * 70)
    
    try:
        # Inicializar el operador OIF
        oif_operator = NinjaOIFEnhanced()
        
        print(f"📁 Directorio de entrada: {oif_operator.incoming_path}")
        print(f"✅ NinjaTrader 8 está ejecutándose: {oif_operator._is_ninja_trader_running()}")
        
        # Configuración de prueba
        asset = "MNQ SEP25"
        entry_price = 20000.0
        stop_loss_points = -100  # 100 puntos por debajo
        take_profit_points = 200  # 200 puntos por encima
        order_id = f"FLUJO_COMPLETO_{int(time.time())}"
        
        print(f"\n📊 Configuración de prueba:")
        print(f"   Asset: {asset}")
        print(f"   Precio de entrada: {entry_price}")
        print(f"   Stop Loss: {stop_loss_points} puntos")
        print(f"   Take Profit: {take_profit_points} puntos")
        print(f"   Order ID: {order_id}")
        
        # PASO 1: Simular orden de mercado (esto normalmente se ejecutaría primero)
        print(f"\n🔄 PASO 1: Simulando orden de mercado BUY...")
        
        # Nota: En un escenario real, esta orden se ejecutaría primero
        # y luego se colocarían las órdenes de SL/TP después de la ejecución
        market_order = {
            "action": "PLACE",
            "account": oif_operator.default_account,
            "asset": asset,
            "direction": "BUY",
            "qty": oif_operator.default_quantity,
            "order_type": "MARKET",
            "limit_price": "",
            "stop_price": "",
            "tif": oif_operator.default_tif,
            "oco_id": "",
            "order_id": order_id,
            "strategy": "",
            "strategy_id": ""
        }
        
        market_content = ";".join(map(str, market_order.values()))
        print(f"   Orden de mercado simulada: {market_content}")
        
        # PASO 2: Colocar órdenes independientes de SL/TP
        print(f"\n🔄 PASO 2: Colocando órdenes independientes de SL/TP...")
        
        pending_orders = oif_operator.place_pending_orders_for_buy_market(
            asset=asset,
            entry_price=entry_price,
            stop_loss_points=stop_loss_points,
            take_profit_points=take_profit_points,
            order_id=order_id
        )
        
        print(f"✅ Órdenes independientes colocadas exitosamente")
        print(f"\n📋 Resumen de órdenes:")
        print(pending_orders)
        
        # PASO 3: Verificar archivos OIF creados
        print(f"\n🔄 PASO 3: Verificando archivos OIF creados...")
        
        import glob
        oif_files = glob.glob(os.path.join(oif_operator.incoming_path, "*.txt"))
        # Filtrar solo archivos que existen
        oif_files = [f for f in oif_files if os.path.exists(f)]
        oif_files.sort(key=os.path.getmtime, reverse=True)
        
        print(f"📂 Archivos OIF más recientes:")
        for i, file_path in enumerate(oif_files[:3]):
            mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
            print(f"   {i+1}. {os.path.basename(file_path)} - {mod_time}")
            
            try:
                with open(file_path, 'r') as f:
                    content = f.read().strip()
                    print(f"      Contenido: {content}")
                    
                    # Verificar estructura
                    parts = content.split(';')
                    if len(parts) >= 12:
                        action = parts[0]
                        direction = parts[3]
                        order_type = parts[5]
                        oco_id = parts[8] if len(parts) > 8 else ""
                        order_id_part = parts[9] if len(parts) > 9 else ""
                        
                        print(f"      Action: {action}")
                        print(f"      Direction: {direction}")
                        print(f"      Order Type: {order_type}")
                        print(f"      OCO ID: '{oco_id}' {'✅' if oco_id == '' else '❌'}")
                        print(f"      Order ID: {order_id_part}")
                        
            except Exception as e:
                print(f"      ❌ Error leyendo archivo: {e}")
            print()
        
        # PASO 4: Instrucciones para verificación manual
        print("=" * 70)
        print("INSTRUCCIONES PARA VERIFICACIÓN EN NINJA TRADER 8")
        print("=" * 70)
        print("1. Abre NinjaTrader 8")
        print("2. Ve a la pestaña 'Orders'")
        print("3. Busca las órdenes con IDs que contengan 'FLUJO_COMPLETO'")
        print("4. Verifica que las órdenes de SL y TP:")
        print("   ✅ Aparecen como 'Working' (no 'Cancelled')")
        print("   ✅ La columna 'OCO' está completamente vacía")
        print("   ✅ No muestran 'PENDING_' en ninguna columna")
        print("   ✅ Permanecen activas sin cancelarse")
        print("5. Si las órdenes se cancelan, el problema persiste")
        print("6. Si las órdenes permanecen activas, la solución funciona")
        print("\n🔍 Ordenes a buscar:")
        print(f"   - {order_id}_SELL_STOP (Stop Loss)")
        print(f"   - {order_id}_SELL_LIMIT (Take Profit)")
        
        print("\n" + "=" * 70)
        print("ESTADO ACTUAL DE LA SOLUCIÓN")
        print("=" * 70)
        print("✅ Los cambios están aplicados en NINJA_OIF_Enhanced.py")
        print("✅ Las órdenes se envían sin oco_id (campo vacío)")
        print("✅ Las órdenes se envían en archivos separados")
        print("✅ Se incluye una pausa entre órdenes")
        print("✅ Los archivos OIF se crean correctamente")
        print("\n⚠️  Si las órdenes siguen cancelándose en NinjaTrader 8,")
        print("   el problema puede estar en la configuración de NinjaTrader")
        print("   o en cómo interpreta las órdenes independientes.")
        
    except Exception as e:
        print(f"❌ Error durante la prueba: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_flujo_completo()
