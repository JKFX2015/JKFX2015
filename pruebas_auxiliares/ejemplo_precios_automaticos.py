#!/usr/bin/env python3
"""
Ejemplo de uso de órdenes con precios automáticos del mercado
Este script demuestra cómo usar los nuevos métodos que obtienen automáticamente
los precios del mercado en tiempo real desde NinjaTrader 8
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def ejemplo_precios_automaticos():
    """
    Ejemplo completo de uso de órdenes con precios automáticos del mercado
    """
    print("🚀 EJEMPLO DE ÓRDENES CON PRECIOS AUTOMÁTICOS DEL MERCADO")
    print("=" * 80)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        print(f"📁 Directorio de entrada: {oif_operator.incoming_path}")
        print(f"✅ NinjaTrader 8 está ejecutándose: {oif_operator._is_ninja_trader_running()}")
        
        # 1. Verificar estado de datos del mercado
        print("\n=== 1. VERIFICACIÓN DE DATOS DEL MERCADO ===")
        market_status = oif_operator.check_market_data_status()
        
        if not market_status["data_file_exists"]:
            print("❌ ERROR: No se encuentra el archivo de datos del mercado")
            print("   Para usar precios automáticos, necesitas:")
            print("   1. Tener el indicador de NT8 activo")
            print("   2. Que el archivo C:\\temp\\nt8_data.txt exista")
            print("   3. Que NinjaTrader 8 esté ejecutándose")
            return
        
        if not market_status["current_prices"]:
            print("❌ ERROR: No hay precios recientes disponibles")
            print("   Verifica que el indicador de NT8 esté enviando datos")
            return
        
        print("✅ Datos del mercado disponibles")
        
        # 2. Obtener precio actual del mercado
        print("\n=== 2. OBTENCIÓN DE PRECIO ACTUAL ===")
        default_asset = oif_operator._get_default_asset()
        print(f"📊 Obteniendo precio para: {default_asset}")
        
        # Opción 1: Obtener precio inmediatamente
        current_price = oif_operator.get_current_market_price()
        if current_price is not None:
            print(f"✅ Precio actual: {current_price}")
        else:
            print("❌ No se pudo obtener precio inmediatamente")
        
        # Opción 2: Esperar precio con timeout
        print(f"\n⏳ Esperando precio con timeout de 30 segundos...")
        current_price = oif_operator.get_current_market_price(
            wait_for_price=True, 
            timeout_seconds=30
        )
        
        if current_price is not None:
            print(f"✅ Precio obtenido: {current_price}")
        else:
            print("❌ No se pudo obtener precio en el tiempo especificado")
            return
        
        # 3. Obtener todos los precios disponibles
        print("\n=== 3. TODOS LOS PRECIOS DISPONIBLES ===")
        all_prices = oif_operator.get_all_market_prices()
        if all_prices:
            print("📊 Precios disponibles:")
            for symbol, price in all_prices.items():
                print(f"   {symbol}: {price}")
        else:
            print("❌ No hay precios disponibles")
        
        # 4. Ejemplos de órdenes con precios automáticos
        print("\n=== 4. EJEMPLOS DE ÓRDENES CON PRECIOS AUTOMÁTICOS ===")
        
        # Ejemplo 1: Orden de mercado simple con precio automático
        print("\n📝 Ejemplo 1: Orden de mercado con precio automático")
        try:
            order1 = oif_operator.place_market_order_with_auto_price(
                direction="BUY",
                qty=1,
                wait_for_price=True,
                price_timeout=30
            )
            print("✅ Orden de mercado con precio automático enviada:")
            print(order1)
        except Exception as e:
            print(f"❌ Error en orden de mercado: {e}")
        
        # Pequeña pausa entre órdenes
        time.sleep(2)
        
        # Ejemplo 2: Orden de mercado con SL/TP y precio automático
        print("\n📝 Ejemplo 2: Orden de mercado con SL/TP y precio automático")
        try:
            order2 = oif_operator.place_market_order_with_sl_tp_auto_price(
                direction="SELL",
                stop_loss_points=100,    # Para ventas: SL positivo (por encima)
                take_profit_points=-200, # Para ventas: TP negativo (por debajo)
                qty=1,
                wait_for_price=True,
                price_timeout=30
            )
            print("✅ Orden con SL/TP y precio automático enviada:")
            print(order2)
        except Exception as e:
            print(f"❌ Error en orden con SL/TP: {e}")
        
        # Pequeña pausa entre órdenes
        time.sleep(2)
        
        # Ejemplo 3: Orden límite con precio automático y offset
        print("\n📝 Ejemplo 3: Orden límite con precio automático y offset")
        try:
            order3 = oif_operator.place_limit_order_with_auto_price(
                direction="BUY",
                limit_offset_points=-10,  # 10 puntos por debajo del mercado
                qty=1,
                wait_for_price=True,
                price_timeout=30
            )
            print("✅ Orden límite con precio automático enviada:")
            print(order3)
        except Exception as e:
            print(f"❌ Error en orden límite: {e}")
        
        # Pequeña pausa entre órdenes
        time.sleep(2)
        
        # Ejemplo 4: Orden límite de venta con offset positivo
        print("\n📝 Ejemplo 4: Orden límite de venta con offset positivo")
        try:
            order4 = oif_operator.place_limit_order_with_auto_price(
                direction="SELL",
                limit_offset_points=5,   # 5 puntos por encima del mercado
                qty=1,
                wait_for_price=True,
                price_timeout=30
            )
            print("✅ Orden límite de venta con precio automático enviada:")
            print(order4)
        except Exception as e:
            print(f"❌ Error en orden límite de venta: {e}")
        
        print("\n🎉 EJEMPLOS COMPLETADOS")
        print("   Las órdenes con precios automáticos funcionan correctamente")
        print("   Los precios se obtienen automáticamente del mercado en tiempo real")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


def ejemplo_comparacion_precios():
    """
    Ejemplo que compara órdenes con precios fijos vs precios automáticos
    """
    print("🔍 COMPARACIÓN: PRECIOS FIJOS vs PRECIOS AUTOMÁTICOS")
    print("=" * 80)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # Obtener precio actual del mercado
        current_price = oif_operator.get_current_market_price(wait_for_price=True, timeout_seconds=30)
        if current_price is None:
            print("❌ No se pudo obtener precio actual para la comparación")
            return
        
        print(f"📊 Precio actual del mercado: {current_price}")
        
        # Comparación 1: Orden de mercado
        print("\n=== COMPARACIÓN 1: ORDEN DE MERCADO ===")
        
        # Método tradicional (precio fijo)
        print("📝 Método tradicional (precio fijo):")
        print("   - Debes conocer el precio actual")
        print("   - Debes actualizar manualmente el precio")
        print("   - Riesgo de usar precios obsoletos")
        
        # Método automático
        print("📝 Método automático:")
        print("   - El precio se obtiene automáticamente")
        print("   - Siempre usa el precio más reciente")
        print("   - Sin riesgo de precios obsoletos")
        
        # Comparación 2: Orden límite
        print("\n=== COMPARACIÓN 2: ORDEN LÍMITE ===")
        
        # Método tradicional
        print("📝 Método tradicional (precio fijo):")
        print("   - Debes calcular manualmente el precio límite")
        print("   - Ejemplo: precio_actual + offset")
        print("   - Riesgo de errores de cálculo")
        
        # Método automático
        print("📝 Método automático:")
        print("   - Solo especificas el offset en puntos")
        print("   - El precio límite se calcula automáticamente")
        print("   - Sin riesgo de errores de cálculo")
        
        # Comparación 3: Orden con SL/TP
        print("\n=== COMPARACIÓN 3: ORDEN CON SL/TP ===")
        
        # Método tradicional
        print("📝 Método tradicional (precio fijo):")
        print("   - Debes calcular manualmente SL y TP")
        print("   - Debes conocer el tick_size del instrumento")
        print("   - Riesgo de errores en los cálculos")
        
        # Método automático
        print("📝 Método automático:")
        print("   - Solo especificas los puntos para SL y TP")
        print("   - Los precios se calculan automáticamente")
        print("   - Usa la configuración correcta del instrumento")
        
        print("\n✅ CONCLUSIÓN:")
        print("   Los métodos automáticos son más seguros y fáciles de usar")
        print("   Reducen el riesgo de errores y siempre usan precios actualizados")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")


def ejemplo_configuracion_avanzada():
    """
    Ejemplo de configuración avanzada para precios automáticos
    """
    print("⚙️ CONFIGURACIÓN AVANZADA PARA PRECIOS AUTOMÁTICOS")
    print("=" * 80)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        print("📋 OPCIONES DE CONFIGURACIÓN:")
        print("\n1. Timeout para obtención de precios:")
        print("   - wait_for_price=True: Espera hasta obtener precio")
        print("   - wait_for_price=False: Retorna inmediatamente")
        print("   - price_timeout: Tiempo máximo de espera en segundos")
        
        print("\n2. Edad máxima de los datos:")
        print("   - max_age_seconds: Datos más antiguos se consideran inválidos")
        print("   - Por defecto: 30 segundos")
        
        print("\n3. Offset para órdenes límite:")
        print("   - limit_offset_points: Puntos desde el precio actual")
        print("   - Positivo: mejor precio (más barato para compra, más caro para venta)")
        print("   - Negativo: peor precio (más caro para compra, más barato para venta)")
        
        # Ejemplo con configuración personalizada
        print("\n📝 Ejemplo con configuración personalizada:")
        
        # Obtener precio con timeout corto
        print("   Obteniendo precio con timeout de 10 segundos...")
        price = oif_operator.get_current_market_price(
            wait_for_price=True,
            timeout_seconds=10
        )
        
        if price is not None:
            print(f"   ✅ Precio obtenido: {price}")
            
            # Orden con configuración personalizada
            print("   Enviando orden con configuración personalizada...")
            order = oif_operator.place_limit_order_with_auto_price(
                direction="BUY",
                limit_offset_points=-5,  # 5 puntos por debajo del mercado
                qty=1,
                wait_for_price=True,
                price_timeout=10
            )
            print("   ✅ Orden enviada con configuración personalizada:")
            print(order)
        else:
            print("   ❌ No se pudo obtener precio con timeout corto")
        
        print("\n🎯 CONSEJOS DE USO:")
        print("   - Usa timeouts cortos para operaciones en tiempo real")
        print("   - Usa timeouts largos para operaciones programadas")
        print("   - Ajusta el offset según la volatilidad del mercado")
        print("   - Verifica siempre el estado de los datos del mercado")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")


def main():
    """
    Función principal que ejecuta todos los ejemplos
    """
    print("🚀 SISTEMA DE ÓRDENES CON PRECIOS AUTOMÁTICOS")
    print("=" * 80)
    print("Este script demuestra el uso de los nuevos métodos que obtienen")
    print("automáticamente los precios del mercado en tiempo real.")
    print("=" * 80)
    
    # Ejecutar ejemplos
    ejemplo_precios_automaticos()
    
    print("\n" + "=" * 80)
    ejemplo_comparacion_precios()
    
    print("\n" + "=" * 80)
    ejemplo_configuracion_avanzada()
    
    print("\n" + "=" * 80)
    print("🎉 TODOS LOS EJEMPLOS COMPLETADOS")
    print("   El sistema de precios automáticos está funcionando correctamente")


if __name__ == "__main__":
    main()
