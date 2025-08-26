#!/usr/bin/env python3
"""
Ejemplo de Uso de OCO Automático con Delay - NINJA_OIF_Enhanced
===============================================================

Este ejemplo demuestra cómo usar el nuevo sistema de órdenes OCO automáticas
con delay configurable para evitar la cancelación de órdenes stop y limit.

NUEVA FUNCIONALIDAD:
- Envío automático de órdenes OCO después de un delay configurable
- Delay por defecto: 2 milisegundos (configurable)
- No requiere verificación manual en NinjaTrader
- Proceso completamente automatizado
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import time

def main():
    # Configurar Polars para mejor visualización
    set_polars_config()
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    print("🚀 EJEMPLO DE USO DE OCO AUTOMÁTICO CON DELAY")
    print("=" * 60)
    
    # Verificar estado de NinjaTrader
    print("\n1️⃣ Verificando estado de NinjaTrader...")
    status = oif_operator.check_ninja_status()
    if not status['ninja_trader_running']:
        print("❌ NinjaTrader no está ejecutándose. Abortando...")
        return
    
    print("✅ NinjaTrader está ejecutándose correctamente")
    
    # Mostrar configuración de OCO automático
    print(f"\n2️⃣ Configuración de OCO automático:")
    print(f"   ✅ OCO automático habilitado: {oif_operator.auto_oco_enabled}")
    print(f"   ⏱️  Delay configurado: {oif_operator.auto_oco_delay_ms}ms")
    
    if not oif_operator.auto_oco_enabled:
        print("   ⚠ ADVERTENCIA: OCO automático está deshabilitado en la configuración")
        print("   Para habilitarlo, cambia 'auto_oco_enabled: false' a 'auto_oco_enabled: true' en config_ninja.yaml")
    
    # EJEMPLO 1: Orden de mercado con OCO automático (delay por defecto)
    print("\n" + "="*60)
    print("3️⃣ EJEMPLO 1: Orden de mercado con OCO automático (delay por defecto)")
    print("="*60)
    
    print("📝 Enviando orden de mercado con OCO automático...")
    
    order1 = oif_operator.place_market_order_with_auto_oco(
        asset="MNQ SEP25",
        direction="BUY",
        entry_price=20000.0,
        stop_loss_points=-100,  # 100 puntos por debajo
        take_profit_points=200,  # 200 puntos por encima
        oco_delay_ms=oif_operator.auto_oco_delay_ms  # Usar delay de configuración
    )
    
    print("✅ Orden completada automáticamente:")
    print(order1)
    
    # EJEMPLO 2: Orden de mercado con OCO automático (delay personalizado)
    print("\n" + "="*60)
    print("4️⃣ EJEMPLO 2: Orden de mercado con OCO automático (delay personalizado)")
    print("="*60)
    
    print("📝 Enviando orden con delay personalizado de 1 milisegundo...")
    
    order2 = oif_operator.place_market_order_with_auto_oco(
        asset="MNQ SEP25",
        direction="SELL",
        entry_price=20000.0,
        stop_loss_points=100,   # 100 puntos por encima (para venta)
        take_profit_points=-200, # 200 puntos por debajo (para venta)
        oco_delay_ms=1  # Delay personalizado de 1ms
    )
    
    print("✅ Orden completada automáticamente:")
    print(order2)
    
    # EJEMPLO 3: Orden límite con OCO automático
    print("\n" + "="*60)
    print("5️⃣ EJEMPLO 3: Orden límite con OCO automático")
    print("="*60)
    
    print("📝 Enviando orden límite con OCO automático...")
    
    order3 = oif_operator.place_limit_order_with_auto_oco(
        asset="ES SEP25",
        direction="BUY",
        limit_price=4500.0,
        stop_loss_points=-50,   # 50 puntos por debajo
        take_profit_points=100,  # 100 puntos por encima
        oco_delay_ms=2  # Delay de 2ms
    )
    
    print("✅ Orden límite completada automáticamente:")
    print(order3)
    
    # EJEMPLO 4: Usando el método original con delay automático
    print("\n" + "="*60)
    print("6️⃣ EJEMPLO 4: Método original con delay automático")
    print("="*60)
    
    print("📝 Usando place_market_order_with_sl_tp_points con auto_oco_delay...")
    
    order4 = oif_operator.place_market_order_with_sl_tp_points(
        asset="MNQ SEP25",
        direction="BUY",
        entry_price=20000.0,
        stop_loss_points=-100,
        take_profit_points=200,
        auto_oco_delay=0.002  # 2 milisegundos en segundos
    )
    
    print("✅ Orden completada automáticamente:")
    print(order4)
    
    # Verificación final
    print("\n" + "="*60)
    print("7️⃣ VERIFICACIÓN FINAL")
    print("="*60)
    
    print("✅ Todas las órdenes se enviaron automáticamente con OCO")
    print("\n📋 Resumen de órdenes enviadas:")
    print(f"   1. Orden de mercado (delay por defecto): {order1['order_id'][0]}")
    print(f"   2. Orden de mercado (delay 1ms): {order2['order_id'][0]}")
    print(f"   3. Orden límite (delay 2ms): {order3['order_id'][0]}")
    print(f"   4. Orden método original: {order4['order_id'][0]}")
    
    print("\n🎯 Ventajas del nuevo sistema automático:")
    print("   ✅ No requiere verificación manual en NinjaTrader")
    print("   ✅ Delay configurable (1-2ms recomendado)")
    print("   ✅ Proceso completamente automatizado")
    print("   ✅ Evita cancelaciones de órdenes OCO")
    print("   ✅ Compatible con órdenes de mercado y límite")
    
    print("\n🔧 Configuración en config_ninja.yaml:")
    print("   auto_oco_delay_ms: 2  # Delay en milisegundos")
    print("   auto_oco_enabled: true  # Habilitar OCO automático")

def ejemplo_configuracion_personalizada():
    """Ejemplo de configuración personalizada"""
    print("\n" + "="*60)
    print("📝 EJEMPLO DE CONFIGURACIÓN PERSONALIZADA")
    print("="*60)
    
    oif_operator = NinjaOIFEnhanced()
    
    # Mostrar configuración actual
    print(f"Configuración actual:")
    print(f"   - OCO automático: {oif_operator.auto_oco_enabled}")
    print(f"   - Delay por defecto: {oif_operator.auto_oco_delay_ms}ms")
    
    # Ejemplo con diferentes delays
    delays = [1, 2, 5, 10]  # milisegundos
    
    for delay_ms in delays:
        print(f"\n--- Probando delay de {delay_ms}ms ---")
        
        order = oif_operator.place_market_order_with_auto_oco(
            asset="MNQ SEP25",
            direction="BUY",
            entry_price=20000.0,
            stop_loss_points=-100,
            take_profit_points=200,
            oco_delay_ms=delay_ms
        )
        
        print(f"✅ Orden enviada con delay de {delay_ms}ms: {order['order_id'][0]}")
        
        # Pequeña pausa entre órdenes
        time.sleep(0.1)

if __name__ == "__main__":
    try:
        main()
        
        # Ejemplo adicional de configuración personalizada
        ejemplo_configuracion_personalizada()
        
    except Exception as e:
        print(f"❌ Error en la ejecución: {e}")
        print("   Verifica la configuración y los permisos")
    
    """
    DIFERENTES OPCIONES DE USO:
    
    1. OCO automático con delay por defecto:
       order = oif.place_market_order_with_auto_oco(
           asset="MNQ SEP25", direction="BUY",
           stop_loss_points=-100, take_profit_points=200
       )
    
    2. OCO automático con delay personalizado:
       order = oif.place_market_order_with_auto_oco(
           asset="MNQ SEP25", direction="BUY",
           stop_loss_points=-100, take_profit_points=200,
           oco_delay_ms=1  # 1 milisegundo
       )
    
    3. Orden límite con OCO automático:
       order = oif.place_limit_order_with_auto_oco(
           asset="ES SEP25", direction="BUY",
           limit_price=4500.0,
           stop_loss_points=-50, take_profit_points=100,
           oco_delay_ms=2
       )
    
    4. Método original con delay automático:
       order = oif.place_market_order_with_sl_tp_points(
           asset="MNQ SEP25", direction="BUY",
           stop_loss_points=-100, take_profit_points=200,
           auto_oco_delay=0.002  # 2 milisegundos en segundos
       )
    
    CONFIGURACIÓN EN config_ninja.yaml:
    orders:
      auto_oco_delay_ms: 2  # Delay en milisegundos
      auto_oco_enabled: true  # Habilitar OCO automático
    """
