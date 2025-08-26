#!/usr/bin/env python3
"""
Ejemplo del flujo optimizado para órdenes con SL/TP
Versión mejorada con configuración desde archivo YAML
"""

import sys
import os
import time
import yaml
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def ejemplo_flujo_optimizado():
    """
    Ejemplo del nuevo flujo optimizado con configuración desde YAML
    """
    print("🚀 FLUJO OPTIMIZADO PARA ÓRDENES CON SL/TP")
    print("=" * 60)
    
    try:
        # Cargar configuración desde YAML
        config_file = "config_ninja.yaml"
        with open(config_file, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        print(f"✅ Configuración cargada desde {config_file}")
        
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced(config_file)
        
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
        
        # Obtener configuración de órdenes desde YAML
        orders_config = config.get('orders', {})
        default_sl = orders_config.get('default_stop_loss_points', 100)
        default_tp = orders_config.get('default_take_profit_points', 200)
        default_qty = orders_config.get('default_quantity', 1)
        
        # Obtener instrumentos activos
        instruments = config.get('instruments', {})
        active_instruments = []
        for symbol, instrument_config in instruments.items():
            if instrument_config.get('active', False):
                active_instruments.append(symbol)
        
        if not active_instruments:
            print("⚠ No hay instrumentos activos en la configuración")
            return
        
        # Ejemplo 1: Orden de compra con flujo optimizado
        print(f"\n3️⃣ Ejemplo 1: Orden de COMPRA con flujo optimizado")
        print(f"   Instrumento: {active_instruments[0]}")
        print(f"   Dirección: BUY")
        print(f"   SL: -{default_sl} puntos (por debajo)")
        print(f"   TP: +{default_tp} puntos (por encima)")
        print(f"   Tiempo de espera: 1.5 segundos")
        
        try:
            nt8_symbol = f"{active_instruments[0]} SEP25"
            order_buy = oif_operator.place_market_order_then_sl_tp(
                asset=nt8_symbol,
                direction="BUY",
                stop_loss_points=-default_sl,
                take_profit_points=default_tp,
                quantity=default_qty,
                wait_seconds=1.5  # Tiempo optimizado más corto
            )
            
            print("\n✅ Resultado de orden de compra:")
            print(order_buy)
            
        except Exception as e:
            print(f"❌ Error en orden de compra: {e}")
        
        # Ejemplo 2: Orden de venta con flujo optimizado
        print(f"\n4️⃣ Ejemplo 2: Orden de VENTA con flujo optimizado")
        print(f"   Instrumento: {active_instruments[0]}")
        print(f"   Dirección: SELL")
        print(f"   SL: +{default_sl} puntos (por encima)")
        print(f"   TP: -{default_tp} puntos (por debajo)")
        print(f"   Tiempo de espera: 1.5 segundos")
        
        try:
            order_sell = oif_operator.place_market_order_then_sl_tp(
                asset=nt8_symbol,
                direction="SELL",
                stop_loss_points=default_sl,
                take_profit_points=-default_tp,
                quantity=default_qty,
                wait_seconds=1.5  # Tiempo optimizado más corto
            )
            
            print("\n✅ Resultado de orden de venta:")
            print(order_sell)
            
        except Exception as e:
            print(f"❌ Error en orden de venta: {e}")
        
        # Ejemplo 3: Orden con precios automáticos (si están disponibles)
        print(f"\n5️⃣ Ejemplo 3: Orden con precios automáticos del mercado")
        print(f"   Instrumento: {active_instruments[0]}")
        print(f"   Dirección: BUY")
        print(f"   SL: -{default_sl//2} puntos")
        print(f"   TP: +{default_tp//2} puntos")
        print(f"   Precio: Automático del mercado")
        
        try:
            # Verificar si hay precios disponibles antes de intentar
            if os.path.exists(oif_operator.price_reader.file_path):
                order_auto = oif_operator.place_market_order_with_auto_price(
                    asset=nt8_symbol,
                    direction="BUY",
                    stop_loss_points=-default_sl//2,
                    take_profit_points=default_tp//2,
                    quantity=default_qty,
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
        print("   - Configuración desde archivo YAML")
        
    except FileNotFoundError:
        print(f"❌ Error: Archivo de configuración {config_file} no encontrado")
        print("   Asegúrate de que config_ninja.yaml esté en el directorio actual")
    except yaml.YAMLError as e:
        print(f"❌ Error al cargar configuración YAML: {e}")
    except Exception as e:
        print(f"\n❌ Error general en el flujo optimizado: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    ejemplo_flujo_optimizado()
