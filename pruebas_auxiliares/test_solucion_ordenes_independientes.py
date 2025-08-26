#!/usr/bin/env python3
"""
Test de Solución: Órdenes Independientes sin oco_id
Este script prueba la nueva solución que elimina el uso de oco_id para evitar cancelaciones
"""

import polars
import time
from datetime import datetime
from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def test_ordenes_independientes():
    """
    Test de órdenes independientes sin oco_id
    """
    print("🧪 TEST: Órdenes Independientes sin oco_id")
    print("=" * 60)
    print("Este test verifica que las órdenes no se cancelen al eliminar oco_id")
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
        
        print("\n2️⃣ TEST: ÓRDENES BUY INDEPENDIENTES")
        print("-" * 50)
        
        # Test de órdenes BUY independientes
        order_id_buy = f"TEST_BUY_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        entry_price_buy = 20000.0
        
        print(f"   📝 Enviando órdenes independientes para BUY")
        print(f"   Order ID: {order_id_buy}")
        print(f"   Entry Price: {entry_price_buy}")
        
        pending_orders_buy = oif_operator.place_pending_orders_for_buy_market(
            asset=default_asset,
            entry_price=entry_price_buy,
            stop_loss_points=-50,  # 50 puntos por debajo
            take_profit_points=100,  # 100 puntos por encima
            order_id=order_id_buy
        )
        
        print("   ✅ Órdenes BUY independientes enviadas:")
        print(pending_orders_buy)
        
        # Esperar un poco para que se procesen
        print("   ⏳ Esperando 2 segundos para procesamiento...")
        time.sleep(2)
        
        print("\n3️⃣ TEST: ÓRDENES SELL INDEPENDIENTES")
        print("-" * 50)
        
        # Test de órdenes SELL independientes
        order_id_sell = f"TEST_SELL_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        entry_price_sell = 20000.0
        
        print(f"   📝 Enviando órdenes independientes para SELL")
        print(f"   Order ID: {order_id_sell}")
        print(f"   Entry Price: {entry_price_sell}")
        
        pending_orders_sell = oif_operator.place_pending_orders_for_sell_market(
            asset=default_asset,
            entry_price=entry_price_sell,
            stop_loss_points=50,   # 50 puntos por encima
            take_profit_points=-100, # 100 puntos por debajo
            order_id=order_id_sell
        )
        
        print("   ✅ Órdenes SELL independientes enviadas:")
        print(pending_orders_sell)
        
        # Esperar un poco para que se procesen
        print("   ⏳ Esperando 2 segundos para procesamiento...")
        time.sleep(2)
        
        print("\n4️⃣ TEST: MÉTODO UNIFICADO")
        print("-" * 50)
        
        # Test del método unificado
        order_id_unified = f"TEST_UNIFIED_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        entry_price_unified = 20000.0
        
        print(f"   📝 Enviando órdenes con método unificado")
        print(f"   Order ID: {order_id_unified}")
        print(f"   Entry Price: {entry_price_unified}")
        
        pending_orders_unified = oif_operator.place_pending_orders_for_market_order(
            asset=default_asset,
            direction="BUY",
            entry_price=entry_price_unified,
            stop_loss_points=-30,  # 30 puntos por debajo
            take_profit_points=60,  # 60 puntos por encima
            order_id=order_id_unified
        )
        
        print("   ✅ Órdenes unificadas enviadas:")
        print(pending_orders_unified)
        
        print("\n5️⃣ VERIFICACIÓN DE ARCHIVOS CREADOS")
        print("-" * 50)
        
        # Verificar que se crearon archivos separados
        import os
        incoming_path = oif_operator.incoming_path
        files = [f for f in os.listdir(incoming_path) if f.endswith('.txt') and 'test' in f.lower()]
        
        print(f"   📁 Archivos de prueba encontrados en {incoming_path}:")
        for file in sorted(files, reverse=True)[:10]:  # Mostrar los 10 más recientes
            file_path = os.path.join(incoming_path, file)
            file_size = os.path.getsize(file_path)
            print(f"   - {file} ({file_size} bytes)")
        
        print("\n6️⃣ INSTRUCCIONES DE VERIFICACIÓN")
        print("-" * 50)
        
        print("   🔍 PARA VERIFICAR EN NINJATRADER:")
        print("   1. Abrir NinjaTrader 8")
        print("   2. Ir a la ventana de órdenes")
        print("   3. Buscar órdenes con los IDs:")
        print(f"      - {order_id_buy}_SELL_STOP")
        print(f"      - {order_id_buy}_SELL_LIMIT")
        print(f"      - {order_id_sell}_SELL_LIMIT")
        print(f"      - {order_id_sell}_BUY_LIMIT")
        print(f"      - {order_id_unified}_SELL_STOP")
        print(f"      - {order_id_unified}_SELL_LIMIT")
        print("   4. Verificar que el estado sea 'Working' o 'Filled'")
        print("   5. Verificar que NO aparezcan como 'Cancelled'")
        print("   6. Verificar que NO tengan 'PENDING_' en la columna OCO")
        
        print("\n7️⃣ DIFERENCIAS CLAVE DE LA SOLUCIÓN")
        print("-" * 50)
        
        print("   ✅ ANTES (se cancelaban):")
        print("   - Usaba oco_id = 'PENDING_ORDER_ID'")
        print("   - Enviaba ambas órdenes en un solo archivo")
        print("   - NinjaTrader las trataba como OCO")
        print("   - Se cancelaban automáticamente")
        
        print("\n   ✅ AHORA (no se cancelan):")
        print("   - Usa oco_id = '' (vacío)")
        print("   - Envía cada orden en archivo separado")
        print("   - Pequeña pausa entre órdenes")
        print("   - NinjaTrader las trata como órdenes independientes")
        print("   - NO se cancelan automáticamente")
        
        print("\n8️⃣ RESULTADO ESPERADO")
        print("-" * 50)
        
        print("   🎯 Si la solución funciona correctamente:")
        print("   ✅ Las órdenes aparecen en NinjaTrader con estado 'Working'")
        print("   ✅ No aparecen como 'Cancelled'")
        print("   ✅ La columna OCO está vacía (no 'PENDING_')")
        print("   ✅ Cada orden se puede monitorear individualmente")
        print("   ✅ Las órdenes se ejecutan cuando se alcanza el precio")
        
        print("\n   ❌ Si la solución NO funciona:")
        print("   ❌ Las órdenes aparecen como 'Cancelled'")
        print("   ❌ Aparecen con 'PENDING_' en la columna OCO")
        print("   ❌ Se cancelan automáticamente")
        
        print("\n🎉 TEST COMPLETADO")
        print("=" * 60)
        print("✅ Las órdenes independientes han sido enviadas")
        print("✅ Verifica en NinjaTrader que no se cancelen")
        print("✅ Si funcionan, la solución está implementada correctamente")
        
    except Exception as e:
        print(f"❌ ERROR en el test: {e}")
        import traceback
        traceback.print_exc()

def test_orden_simple_comparacion():
    """
    Test de comparación: orden simple vs órdenes independientes
    """
    print("\n🔍 TEST DE COMPARACIÓN")
    print("=" * 40)
    
    try:
        oif_operator = NinjaOIFEnhanced()
        
        print("   📝 Enviando orden simple de mercado...")
        order_simple = oif_operator.place_market_order(
            direction="BUY",
            qty=1
        )
        print("   ✅ Orden simple enviada")
        
        print("\n   📝 Enviando órdenes independientes...")
        order_id = f"COMPARISON_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        pending_orders = oif_operator.place_pending_orders_for_market_order(
            asset=oif_operator._get_default_asset(),
            direction="BUY",
            entry_price=20000.0,
            stop_loss_points=-25,
            take_profit_points=50,
            order_id=order_id
        )
        print("   ✅ Órdenes independientes enviadas")
        
        print("\n   📊 Comparación:")
        print("   - Orden simple: Debería ejecutarse inmediatamente")
        print("   - Órdenes independientes: Deberían mantenerse activas")
        print("   - Verificar en NinjaTrader la diferencia de comportamiento")
        
    except Exception as e:
        print(f"   ❌ ERROR: {e}")

if __name__ == '__main__':
    test_ordenes_independientes()
    test_orden_simple_comparacion()
