#!/usr/bin/env python3
"""
Ejemplo del flujo optimizado para órdenes con SL/TP
Versión mejorada con verificaciones opcionales y tiempos optimizados
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def ejemplo_flujo_optimizado():
    """
    Ejemplo del nuevo flujo optimizado
    """
    print("🚀 FLUJO OPTIMIZADO PARA ÓRDENES CON SL/TP")
    print("=" * 60)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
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
        
        # Ejemplo 1: Orden de compra con flujo optimizado
        print("\n3️⃣ Ejemplo 1: Orden de COMPRA con flujo optimizado")
        print("   Dirección: BUY")
        print("   SL: -100 puntos (por debajo)")
        print("   TP: +200 puntos (por encima)")
        print("   Tiempo de espera: 1.5 segundos")
        
        try:
            order_buy = oif_operator.place_market_order_then_sl_tp(
                asset="MNQ SEP25",
                direction="BUY",
                stop_loss_points=-100,
                take_profit_points=200,
                wait_seconds=1.5  # Tiempo optimizado más corto
            )
            
            print("\n✅ Resultado de orden de compra:")
            print(order_buy)
            
        except Exception as e:
            print(f"❌ Error en orden de compra: {e}")
        
        # Ejemplo 2: Orden de venta con flujo optimizado
        print("\n4️⃣ Ejemplo 2: Orden de VENTA con flujo optimizado")
        print("   Dirección: SELL")
        print("   SL: +100 puntos (por encima)")
        print("   TP: -200 puntos (por debajo)")
        print("   Tiempo de espera: 1.5 segundos")
        
        try:
            order_sell = oif_operator.place_market_order_then_sl_tp(
                asset="MNQ SEP25",
                direction="SELL",
                stop_loss_points=100,
                take_profit_points=-200,
                wait_seconds=1.5  # Tiempo optimizado más corto
            )
            
            print("\n✅ Resultado de orden de venta:")
            print(order_sell)
            
        except Exception as e:
            print(f"❌ Error en orden de venta: {e}")
        
        # Ejemplo 3: Orden con precios automáticos (si están disponibles)
        print("\n5️⃣ Ejemplo 3: Orden con precios automáticos del mercado")
        print("   Dirección: BUY")
        print("   SL: -50 puntos")
        print("   TP: +100 puntos")
        print("   Precio: Automático del mercado")
        
        try:
            # Verificar si hay precios disponibles antes de intentar
            if os.path.exists(oif_operator.price_reader.file_path):
                order_auto = oif_operator.place_market_order_with_auto_price(
                    asset="MNQ SEP25",
                    direction="BUY",
                    stop_loss_points=-50,
                    take_profit_points=100,
                    wait_for_price=False,  # No esperar precio, usar el disponible
                    price_timeout=5  # Timeout corto
                )
                
                print("\n✅ Resultado de orden con precio automático:")
                print(order_auto)
            else:
                print("⚠ No se puede usar precio automático - archivo de datos no encontrado")
                
        except Exception as e:
            print(f"❌ Error en orden con precio automático: {e}")
        
        print("\n" + "=" * 60)
        print("✅ FLUJO OPTIMIZADO COMPLETADO")
        print("   - Verificaciones más rápidas")
        print("   - Tiempos de espera optimizados")
        print("   - Manejo de errores mejorado")
        
    except Exception as e:
        print(f"\n❌ Error general en el flujo optimizado: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    ejemplo_flujo_optimizado()
