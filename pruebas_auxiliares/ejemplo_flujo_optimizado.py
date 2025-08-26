#!/usr/bin/env python3
"""
Ejemplo del flujo optimizado para órdenes con SL/TP
Versión mejorada con verificaciones opcionales y tiempos optimizados
CORREGIDO: Manejo de permisos y puntos más conservadores
ACTUALIZADO: Usa el método corregido que espera la ejecución real
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def verificar_permisos(oif_operator):
    """
    Verifica que tengamos permisos de escritura en la carpeta incoming
    """
    print("\n🔐 Verificando permisos de escritura...")
    
    try:
        # Intentar crear un archivo de prueba
        test_file = os.path.join(oif_operator.incoming_path, "test_permissions.txt")
        with open(test_file, 'w') as f:
            f.write("test")
        
        # Si llegamos aquí, tenemos permisos
        os.remove(test_file)  # Limpiar archivo de prueba
        print("✅ Permisos de escritura verificados correctamente")
        return True
        
    except PermissionError:
        print("❌ ERROR: No hay permisos de escritura en la carpeta incoming")
        print(f"   Ruta: {oif_operator.incoming_path}")
        print("\n🔧 SOLUCIONES:")
        print("   1. Ejecutar el programa como Administrador")
        print("   2. Verificar que la carpeta existe y es accesible")
        print("   3. Cerrar NinjaTrader 8 y volver a abrirlo")
        print("   4. Verificar permisos de la carpeta en Windows")
        return False
    except Exception as e:
        print(f"❌ Error verificando permisos: {e}")
        return False


def ejemplo_flujo_optimizado():
    """
    Ejemplo del nuevo flujo optimizado con método corregido
    """
    print("🚀 FLUJO OPTIMIZADO PARA ÓRDENES CON SL/TP - MÉTODO CORREGIDO")
    print("=" * 70)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # Verificar permisos ANTES de continuar
        if not verificar_permisos(oif_operator):
            print("\n❌ No se puede continuar sin permisos de escritura")
            return
        
        # Verificar estado de NinjaTrader
        print("\n1️⃣ Verificando estado de NinjaTrader...")
        if not oif_operator._is_ninja_trader_running():
            print("⚠ ADVERTENCIA: NinjaTrader 8 no está ejecutándose")
            print("   Las órdenes se guardarán pero no serán procesadas")
        else:
            print("✅ NinjaTrader 8 está ejecutándose")
        
        # Verificar estado de datos del mercado (OPCIONAL - más rápido)
        print("\n2️⃣ Verificando datos del mercado (opcional)...")
        try:
            # Verificación rápida: solo verificar si el archivo existe
            file_exists = os.path.exists(oif_operator.price_reader.file_path)
            if file_exists:
                print("✅ Archivo de datos del mercado encontrado")
                # Solo obtener precios si realmente los necesitamos
                print("   Los precios se obtendrán automáticamente cuando sea necesario")
            else:
                print("⚠ ADVERTENCIA: No se encontró archivo de datos del mercado")
                print("   El indicador de NT8 debe estar activo para obtener precios")
                print("   Las órdenes SL/TP se colocarán manualmente")
        except Exception as e:
            print(f"⚠ Error verificando datos del mercado: {e}")
            print("   Continuando sin verificación de precios...")
        
        # Ejemplo 1: Orden de compra con flujo corregido (PUNTOS MÁS CONSERVADORES)
        print("\n3️⃣ Ejemplo 1: Orden de COMPRA con flujo corregido")
        print("   Dirección: BUY")
        print("   SL: -50 puntos (por debajo) - MÁS CONSERVADOR")
        print("   TP: +100 puntos (por encima) - MÁS CONSERVADOR")
        print("   Método: place_market_order_then_sl_tp_corrected")
        print("   Flujo: Orden → Esperar ejecución → Obtener precio real → SL/TP")
        
        try:
            order_buy = oif_operator.place_market_order_then_sl_tp_corrected(
                asset="MNQ SEP25",
                direction="BUY",
                stop_loss_points=-50,  # Más conservador
                take_profit_points=100,  # Más conservador
                wait_seconds=3.0,  # Esperar 3 segundos inicialmente
                max_wait_for_execution=10.0  # Máximo 10 segundos para ejecución
            )
            
            print("\n✅ Resultado de orden de compra:")
            print(order_buy)
            
        except Exception as e:
            print(f"❌ Error en orden de compra: {e}")
            print("   💡 SOLUCIÓN: Para habilitar órdenes de compra, edita config_ninja.yaml")
            print("   Cambia 'buy_enabled: false' a 'buy_enabled: true' en la sección trading_directions")
        
        # Ejemplo 2: Orden de venta con flujo corregido (PUNTOS MÁS CONSERVADORES)
        print("\n4️⃣ Ejemplo 2: Orden de VENTA con flujo corregido")
        print("   Dirección: SELL")
        print("   SL: +50 puntos (por encima) - MÁS CONSERVADOR")
        print("   TP: -100 puntos (por debajo) - MÁS CONSERVADOR")
        print("   Método: place_market_order_then_sl_tp_corrected")
        print("   Flujo: Orden → Esperar ejecución → Obtener precio real → SL/TP")
        
        try:
            order_sell = oif_operator.place_market_order_then_sl_tp_corrected(
                asset="MNQ SEP25",
                direction="SELL",
                stop_loss_points=50,  # Más conservador
                take_profit_points=-100,  # Más conservador
                wait_seconds=3.0,  # Esperar 3 segundos inicialmente
                max_wait_for_execution=10.0  # Máximo 10 segundos para ejecución
            )
            
            print("\n✅ Resultado de orden de venta:")
            print(order_sell)
            
        except Exception as e:
            print(f"❌ Error en orden de venta: {e}")
            print("   💡 POSIBLE CAUSA: El precio actual del mercado puede estar muy cerca del SL/TP")
            print("   💡 SOLUCIÓN: Usar puntos más conservadores o esperar mejor momento")
        
        # Ejemplo 3: Orden con precios automáticos (CORREGIDO)
        print("\n5️⃣ Ejemplo 3: Orden con precios automáticos del mercado (CORREGIDO)")
        print("   Dirección: BUY")
        print("   Método: place_market_order_with_auto_price (sin SL/TP)")
        print("   Precio: Automático del mercado")
        
        try:
            # Verificar si hay precios disponibles antes de intentar
            if os.path.exists(oif_operator.price_reader.file_path):
                # Usar el método correcto que solo obtiene precio automático
                order_auto = oif_operator.place_market_order_with_auto_price(
                    asset="MNQ SEP25",
                    direction="BUY",
                    wait_for_price=False,  # No esperar precio, usar el disponible
                    price_timeout=5  # Timeout corto
                )
                
                print("\n✅ Resultado de orden con precio automático:")
                print(order_auto)
                
                # Si quieres agregar SL/TP después, puedes usar place_oco_orders
                print("\n💡 Para agregar SL/TP después, usa place_oco_orders()")
                
            else:
                print("⚠ No se puede usar precio automático - archivo de datos no encontrado")
                
        except Exception as e:
            print(f"❌ Error en orden con precio automático: {e}")
            print("   💡 NOTA: Este método solo obtiene precio automático, no incluye SL/TP")
            print("   Para SL/TP automático, usa place_market_order_then_sl_tp_corrected()")
        
        # Ejemplo 4: Orden OCO manual (NUEVO) - PUNTOS MÁS CONSERVADORES
        print("\n6️⃣ Ejemplo 4: Orden OCO manual con precio automático")
        print("   Dirección: BUY")
        print("   SL: -25 puntos - MUY CONSERVADOR")
        print("   TP: +50 puntos - MUY CONSERVADOR")
        print("   Método: Obtener precio + place_oco_orders")
        
        try:
            # Obtener precio actual
            current_price = oif_operator.get_current_market_price("MNQ SEP25", wait_for_price=False, timeout_seconds=5)
            
            if current_price is not None:
                print(f"✅ Precio obtenido: {current_price}")
                
                # Colocar órdenes OCO manualmente con puntos muy conservadores
                oco_orders = oif_operator.place_oco_orders(
                    asset="MNQ SEP25",
                    direction="BUY",
                    entry_price=current_price,
                    stop_loss_points=-25,  # Muy conservador
                    take_profit_points=50,  # Muy conservador
                    qty=1
                )
                
                print("\n✅ Resultado de órdenes OCO manuales:")
                print(oco_orders)
            else:
                print("⚠ No se pudo obtener precio para órdenes OCO manuales")
                print("   💡 SOLUCIÓN: Verificar que el indicador de NT8 esté activo")
                
        except Exception as e:
            print(f"❌ Error en órdenes OCO manuales: {e}")
            print("   💡 POSIBLE CAUSA: Precio muy cerca del SL/TP o datos desactualizados")
        
        print("\n" + "=" * 70)
        print("✅ FLUJO OPTIMIZADO COMPLETADO - MÉTODO CORREGIDO")
        print("   - Verificaciones más rápidas")
        print("   - Tiempos de espera optimizados")
        print("   - Manejo de errores mejorado")
        print("   - Métodos corregidos")
        print("   - Puntos SL/TP más conservadores")
        print("   - Espera de ejecución real antes de SL/TP")
        
        # Información adicional de solución de problemas
        print("\n🔧 SOLUCIÓN DE PROBLEMAS:")
        print("   1. Para habilitar órdenes de compra: edita config_ninja.yaml")
        print("      Cambia 'buy_enabled: false' a 'buy_enabled: true'")
        print("   2. Para problemas de datos JSON: verifica el indicador de NT8")
        print("   3. Para SL/TP automático: usa place_market_order_then_sl_tp_corrected()")
        print("   4. Para solo precio automático: usa place_market_order_with_auto_price()")
        print("   5. Para errores de SL/TP: usa puntos más conservadores")
        print("   6. Para permisos: ejecuta como Administrador")
        print("   7. Para ejecución lenta: aumenta max_wait_for_execution")
        
    except Exception as e:
        print(f"\n❌ Error general en el flujo optimizado: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    ejemplo_flujo_optimizado()
