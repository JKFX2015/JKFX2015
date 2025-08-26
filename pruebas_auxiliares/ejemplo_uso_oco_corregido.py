#!/usr/bin/env python3
"""
Ejemplo de Uso Correcto de Órdenes OCO - NINJA_OIF_Enhanced
============================================================

Este ejemplo demuestra cómo usar correctamente el sistema de órdenes OCO
para evitar la cancelación de órdenes stop y limit.

PROBLEMA ORIGINAL:
- Las órdenes OCO se enviaban ANTES de que la posición principal se ejecutara
- Esto causaba que las órdenes stop y limit se cancelaran mutuamente

SOLUCIÓN:
- Enviar primero la orden principal
- Verificar que se ejecutó
- Enviar las órdenes OCO DESPUÉS de la ejecución
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import time

def main():
    # Configurar Polars para mejor visualización
    set_polars_config()
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    print("🚀 EJEMPLO DE USO CORRECTO DE ÓRDENES OCO")
    print("=" * 50)
    
    # Verificar estado de NinjaTrader
    print("\n1️⃣ Verificando estado de NinjaTrader...")
    status = oif_operator.check_ninja_status()
    if not status['ninja_trader_running']:
        print("❌ NinjaTrader no está ejecutándose. Abortando...")
        return
    
    print("✅ NinjaTrader está ejecutándose correctamente")
    
    # Mostrar información sobre el problema y solución
    print("\n2️⃣ Información sobre el problema de cancelación:")
    order_status = oif_operator.get_order_status_info()
    print(f"🔍 Problema: {order_status['oco_orders_explanation']['problem']}")
    print(f"✅ Solución: {order_status['oco_orders_explanation']['solution']}")
    
    print("\n📋 Flujo correcto:")
    for i, step in enumerate(order_status['oco_orders_explanation']['correct_workflow'], 1):
        print(f"   {i}. {step}")
    
    # PASO 1: Enviar orden principal
    print("\n" + "="*50)
    print("3️⃣ PASO 1: Enviar orden principal (sin OCO)")
    print("="*50)
    
    order = oif_operator.place_market_order_with_sl_tp_points(
        asset="MNQ SEP25",
        direction="BUY",
        entry_price=20000.0,
        stop_loss_points=-100,  # 100 puntos por debajo
        take_profit_points=200  # 200 puntos por encima
    )
    
    print("✅ Orden principal enviada:")
    print(order)
    
    order_id = order["order_id"][0]
    print(f"📝 ID de la orden: {order_id}")
    
    # PASO 2: Simular verificación de ejecución
    print("\n" + "="*50)
    print("4️⃣ PASO 2: Verificar ejecución en NinjaTrader")
    print("="*50)
    
    print("⚠ IMPORTANTE: Ahora debes verificar manualmente en NinjaTrader:")
    print("   1. Abrir NinjaTrader 8")
    print("   2. Ir a la pestaña 'Orders'")
    print("   3. Verificar que la orden se ejecutó")
    print("   4. Anotar el precio real de ejecución")
    print("   5. Confirmar que la posición está abierta")
    
    # Simular espera para verificación manual
    print("\n⏳ Simulando espera para verificación manual...")
    print("   (En un caso real, aquí esperarías a verificar en NinjaTrader)")
    time.sleep(2)
    
    # PASO 3: Enviar órdenes OCO después de la ejecución
    print("\n" + "="*50)
    print("5️⃣ PASO 3: Enviar órdenes OCO (después de la ejecución)")
    print("="*50)
    
    print("📝 Enviando órdenes OCO para Stop Loss y Take Profit...")
    
    # Nota: En un caso real, usarías el precio real de ejecución
    # Por ahora usamos el precio estimado
    real_execution_price = 20000.0  # Este debería ser el precio real de ejecución
    
    oco_orders = oif_operator.place_oco_orders(
        asset="MNQ SEP25",
        direction="BUY",
        entry_price=real_execution_price,  # Precio real de ejecución
        stop_loss_points=-100,
        take_profit_points=200,
        order_id=order_id  # ID de la orden principal
    )
    
    print("✅ Órdenes OCO enviadas:")
    print(oco_orders)
    
    # Verificar que las órdenes OCO se crearon correctamente
    oco_id = oco_orders["oco_id"][0]
    print(f"📝 ID del grupo OCO: {oco_id}")
    
    # Mostrar información de las órdenes OCO
    print(f"📊 Stop Loss calculado: {oco_orders['stop_loss_price'][0]}")
    print(f"📊 Take Profit calculado: {oco_orders['take_profit_price'][0]}")
    
    # PASO 4: Verificación final
    print("\n" + "="*50)
    print("6️⃣ PASO 4: Verificación final")
    print("="*50)
    
    print("✅ Proceso completado correctamente!")
    print("\n📋 Resumen de lo que se envió:")
    print(f"   1. Orden principal: {order_id}")
    print(f"   2. Órdenes OCO: {oco_id}")
    print(f"   3. Stop Loss: {oco_orders['stop_loss_price'][0]}")
    print(f"   4. Take Profit: {oco_orders['take_profit_price'][0]}")
    
    print("\n🔍 Ahora verifica en NinjaTrader:")
    print("   1. La orden principal debería estar ejecutada")
    print("   2. Las órdenes OCO deberían estar activas (no canceladas)")
    print("   3. El Stop Loss y Take Profit deberían estar pendientes")
    
    print("\n🎯 Ventajas del nuevo método:")
    print("   ✅ Las órdenes OCO no se cancelan mutuamente")
    print("   ✅ El timing es correcto")
    print("   ✅ Los precios son precisos")
    print("   ✅ El flujo es más controlado")

def ejemplo_orden_limite():
    """Ejemplo adicional con orden límite"""
    print("\n" + "="*50)
    print("📝 EJEMPLO ADICIONAL: Orden Límite")
    print("="*50)
    
    oif_operator = NinjaOIFEnhanced()
    
    # Enviar orden límite
    order = oif_operator.place_limit_order_with_sl_tp_points(
        asset="ES SEP25",
        direction="BUY",
        limit_price=4500.0,
        stop_loss_points=-50,   # 50 puntos por debajo
        take_profit_points=100  # 100 puntos por encima
    )
    
    print("✅ Orden límite enviada:")
    print(order)
    
    print("\n⚠ Para completar el proceso:")
    print("   1. Esperar a que la orden límite se ejecute")
    print("   2. Usar place_oco_orders() con el ID de esta orden")

if __name__ == "__main__":
    try:
        main()
        
        # Ejemplo adicional
        ejemplo_orden_limite()
        
    except Exception as e:
        print(f"❌ Error en la ejecución: {e}")
        print("   Verifica la configuración y los permisos")
