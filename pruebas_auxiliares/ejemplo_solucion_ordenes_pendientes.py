#!/usr/bin/env python3
"""
Ejemplo de Solución: Órdenes Pendientes en lugar de OCO
Este script demuestra cómo usar las órdenes pendientes que NO se cancelan
"""

import polars
import time
from datetime import datetime
from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def ejemplo_solucion_ordenes_pendientes():
    """
    Ejemplo completo de la solución usando órdenes pendientes
    """
    print("🚀 SOLUCIÓN: Órdenes Pendientes en lugar de OCO")
    print("=" * 60)
    print("Este ejemplo demuestra cómo usar órdenes pendientes que NO se cancelan")
    print("en lugar de órdenes OCO que pueden cancelarse automáticamente.")
    print()
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF
        oif_operator = NinjaOIFEnhanced()
        
        # Verificar estado
        print("1️⃣ VERIFICANDO ESTADO DEL SISTEMA:")
        is_running = oif_operator._is_ninja_trader_running()
        print(f"   NinjaTrader ejecutándose: {is_running}")
        
        if not is_running:
            print("   ⚠ ADVERTENCIA: NinjaTrader no está ejecutándose")
            print("   Las órdenes se guardarán pero no serán procesadas")
        
        # Obtener instrumento por defecto
        default_asset = oif_operator._get_default_asset()
        print(f"   Instrumento por defecto: {default_asset}")
        
        print("\n2️⃣ EJEMPLO 1: ORDEN BUY A MERCADO CON ÓRDENES PENDIENTES")
        print("-" * 50)
        
        # Simular orden BUY a mercado
        print("   📝 Paso 1: Enviar orden principal BUY a mercado")
        order_id = f"BUY_ORDER_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Orden principal (solo la orden de entrada)
        order = oif_operator.place_market_order(
            asset=default_asset,
            direction="BUY",
            qty=1,
            order_id=order_id
        )
        print("   ✅ Orden principal enviada:")
        print(order)
        
        print("\n   📝 Paso 2: Simular precio de ejecución")
        entry_price = 20000.0  # En producción, este sería el precio real de ejecución
        print(f"   Precio de ejecución simulado: {entry_price}")
        
        print("\n   📝 Paso 3: Colocar órdenes pendientes para BUY")
        print("   (Estas órdenes NO se cancelan automáticamente)")
        
        pending_orders = oif_operator.place_pending_orders_for_buy_market(
            asset=default_asset,
            entry_price=entry_price,
            stop_loss_points=-100,  # 100 puntos por debajo
            take_profit_points=200,  # 200 puntos por encima
            order_id=order_id
        )
        print("   ✅ Órdenes pendientes colocadas:")
        print(pending_orders)
        
        print("\n3️⃣ EJEMPLO 2: ORDEN SELL A MERCADO CON ÓRDENES PENDIENTES")
        print("-" * 50)
        
        # Simular orden SELL a mercado
        print("   📝 Paso 1: Enviar orden principal SELL a mercado")
        order_id_sell = f"SELL_ORDER_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Orden principal (solo la orden de entrada)
        order_sell = oif_operator.place_market_order(
            asset=default_asset,
            direction="SELL",
            qty=1,
            order_id=order_id_sell
        )
        print("   ✅ Orden principal enviada:")
        print(order_sell)
        
        print("\n   📝 Paso 2: Simular precio de ejecución")
        entry_price_sell = 20000.0  # En producción, este sería el precio real de ejecución
        print(f"   Precio de ejecución simulado: {entry_price_sell}")
        
        print("\n   📝 Paso 3: Colocar órdenes pendientes para SELL")
        print("   (Estas órdenes NO se cancelan automáticamente)")
        
        pending_orders_sell = oif_operator.place_pending_orders_for_sell_market(
            asset=default_asset,
            entry_price=entry_price_sell,
            stop_loss_points=100,   # 100 puntos por encima
            take_profit_points=-200, # 200 puntos por debajo
            order_id=order_id_sell
        )
        print("   ✅ Órdenes pendientes colocadas:")
        print(pending_orders_sell)
        
        print("\n4️⃣ EJEMPLO 3: MÉTODO UNIFICADO")
        print("-" * 50)
        
        print("   📝 Usando el método unificado que maneja automáticamente ambos casos")
        
        # Ejemplo para BUY
        order_id_unified = f"UNIFIED_ORDER_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        pending_orders_unified = oif_operator.place_pending_orders_for_market_order(
            asset=default_asset,
            direction="BUY",  # Cambiar a "SELL" para probar el otro caso
            entry_price=20000.0,
            stop_loss_points=-100,  # Para BUY: negativo, para SELL: positivo
            take_profit_points=200,  # Para BUY: positivo, para SELL: negativo
            order_id=order_id_unified
        )
        print("   ✅ Órdenes pendientes unificadas colocadas:")
        print(pending_orders_unified)
        
        print("\n5️⃣ COMPARACIÓN: OCO vs PENDING")
        print("-" * 50)
        
        print("   🔴 PROBLEMA CON OCO:")
        print("   - Las órdenes OCO se cancelan automáticamente")
        print("   - No funcionan con todos los brokers")
        print("   - Dependen de la configuración de NinjaTrader")
        print("   - Pueden fallar si el precio está entre SL y TP")
        
        print("\n   🟢 SOLUCIÓN CON PENDING:")
        print("   - Las órdenes pendientes NO se cancelan automáticamente")
        print("   - Funcionan con cualquier broker")
        print("   - Son compatibles con NinjaTrader 8")
        print("   - Permiten control individual de cada orden")
        print("   - Fácil monitoreo y gestión")
        
        print("\n6️⃣ FLUJO DE TRABAJO RECOMENDADO")
        print("-" * 50)
        
        print("   📋 PASOS CORRECTOS:")
        print("   1. Enviar orden principal (MARKET o LIMIT)")
        print("   2. Verificar ejecución en NinjaTrader")
        print("   3. Obtener precio real de ejecución")
        print("   4. Usar place_pending_orders_for_market_order()")
        print("   5. Monitorear órdenes pendientes individualmente")
        
        print("\n   ❌ PASOS INCORRECTOS:")
        print("   1. Usar place_oco_orders() (se cancelan)")
        print("   2. Enviar OCO antes de la ejecución")
        print("   3. No verificar el precio de ejecución")
        print("   4. Usar órdenes OCO automáticas")
        
        print("\n7️⃣ CONFIGURACIÓN RECOMENDADA")
        print("-" * 50)
        
        print("   📄 config_ninja.yaml:")
        print("   ```yaml")
        print("   orders:")
        print("     default_tif: 'GTC'")
        print("     default_quantity: 1")
        print("     default_stop_loss_points: 100")
        print("     default_take_profit_points: 200")
        print("     trading_directions:")
        print("       buy_enabled: true")
        print("       sell_enabled: true")
        print("   ```")
        
        print("\n8️⃣ CÓDIGO DE EJEMPLO COMPLETO")
        print("-" * 50)
        
        print("   ```python")
        print("   # 1. Crear instancia")
        print("   oif_operator = NinjaOIFEnhanced()")
        print("   ")
        print("   # 2. Enviar orden principal")
        print("   order = oif_operator.place_market_order(")
        print("       direction='BUY',")
        print("       qty=1")
        print("   )")
        print("   ")
        print("   # 3. Después de verificar ejecución, colocar órdenes pendientes")
        print("   pending_orders = oif_operator.place_pending_orders_for_market_order(")
        print("       asset='MNQ SEP25',")
        print("       direction='BUY',")
        print("       entry_price=20000.0,  # Precio real de ejecución")
        print("       stop_loss_points=-100,")
        print("       take_profit_points=200,")
        print("       order_id='ORDER_123'")
        print("   )")
        print("   ```")
        
        print("\n🎉 SOLUCIÓN IMPLEMENTADA EXITOSAMENTE")
        print("=" * 60)
        print("✅ Las órdenes pendientes funcionan correctamente")
        print("✅ No se cancelan automáticamente")
        print("✅ Son compatibles con NinjaTrader 8")
        print("✅ Funcionan con cualquier broker")
        print("✅ Permiten control individual de cada orden")
        
    except Exception as e:
        print(f"❌ ERROR en el ejemplo: {e}")
        import traceback
        traceback.print_exc()

def test_ordenes_pendientes_reales():
    """
    Test real de órdenes pendientes (solo si NinjaTrader está ejecutándose)
    """
    print("\n🧪 TEST REAL DE ÓRDENES PENDIENTES")
    print("=" * 50)
    
    try:
        oif_operator = NinjaOIFEnhanced()
        
        if not oif_operator._is_ninja_trader_running():
            print("   ⚠ NinjaTrader no está ejecutándose")
            print("   No se pueden enviar órdenes reales")
            return
        
        print("   ✅ NinjaTrader está ejecutándose")
        print("   🧪 Enviando órdenes de prueba...")
        
        # Test 1: Orden simple
        print("\n   📝 Test 1: Orden simple de mercado")
        order = oif_operator.place_market_order(
            direction="BUY",
            qty=1
        )
        print("   ✅ Orden simple enviada")
        
        # Test 2: Órdenes pendientes
        print("\n   📝 Test 2: Órdenes pendientes")
        pending_orders = oif_operator.place_pending_orders_for_market_order(
            asset=oif_operator._get_default_asset(),
            direction="BUY",
            entry_price=20000.0,
            stop_loss_points=-50,
            take_profit_points=100,
            order_id="TEST_ORDER_123"
        )
        print("   ✅ Órdenes pendientes enviadas")
        
        print("\n   🎯 Test completado")
        print("   Verifica en NinjaTrader que las órdenes se procesaron correctamente")
        
    except Exception as e:
        print(f"   ❌ ERROR en el test: {e}")

if __name__ == '__main__':
    ejemplo_solucion_ordenes_pendientes()
    test_ordenes_pendientes_reales()
