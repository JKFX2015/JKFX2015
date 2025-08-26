#!/usr/bin/env python3
"""
Ejemplo de orden de venta - Configuración sell_enabled: true
Este script demuestra cómo enviar órdenes de venta cuando están habilitadas
"""

import sys
import os

# Agregar el directorio actual al path para importar el módulo
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def ejemplo_orden_venta():
    """Ejemplo de cómo enviar órdenes de venta"""
    
    print("🚀 EJEMPLO DE ORDEN DE VENTA")
    print("=" * 50)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # Verificar configuración
        print(f"✅ Compras habilitadas: {oif_operator.buy_enabled}")
        print(f"✅ Ventas habilitadas: {oif_operator.sell_enabled}")
        print(f"✅ Instrumento por defecto: {oif_operator._get_default_asset()}")
        
        # Ejemplo 1: Orden de venta simple
        print("\n📝 Ejemplo 1: Orden de venta simple")
        order1 = oif_operator.place_market_order(
            direction="SELL",
            qty=1
        )
        print("✅ Orden enviada:")
        print(order1)
        
        # Ejemplo 2: Orden de venta con stop loss y take profit
        print("\n📝 Ejemplo 2: Orden de venta con SL/TP")
        order2 = oif_operator.place_market_order_with_sl_tp_points(
            direction="SELL",
            entry_price=20000.0,
            stop_loss_points=100,    # Para ventas: SL positivo (por encima)
            take_profit_points=-200  # Para ventas: TP negativo (por debajo)
        )
        print("✅ Orden enviada:")
        print(order2)
        
        # Ejemplo 3: Orden límite de venta
        print("\n📝 Ejemplo 3: Orden límite de venta")
        order3 = oif_operator.place_limit_order(
            direction="SELL",
            limit_price=20050.0,  # Precio más alto para vender
            qty=1
        )
        print("✅ Orden enviada:")
        print(order3)
        
        print("\n🎉 Ejemplos completados")
        print("   Las órdenes de venta funcionan correctamente")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == '__main__':
    ejemplo_orden_venta()
