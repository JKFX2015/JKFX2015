#!/usr/bin/env python3
"""
Disparador automático de órdenes para NinjaTrader 8
Lee la configuración desde config_ninja.yaml y ejecuta órdenes automáticamente
Versión optimizada - ejecuta órdenes inmediatamente al correr el script
"""

import sys
import os
import time
import yaml
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def disparador_ninja_optimizado():
    """
    Disparador optimizado que ejecuta órdenes inmediatamente
    basándose en la configuración del archivo YAML
    """
    print("🚀 DISPARADOR NINJA OPTIMIZADO")
    print("=" * 60)
    
    try:
        # Cargar configuración
        config_file = "config_ninja.yaml"
        with open(config_file, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        print(f"✅ Configuración cargada desde {config_file}")
        
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF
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
            file_exists = os.path.exists(oif_operator.price_reader.file_path)
            if file_exists:
                print("✅ Archivo de datos del mercado encontrado")
                print("   Los precios se obtendrán automáticamente cuando sea necesario")
            else:
                print("⚠ ADVERTENCIA: No se encontró archivo de datos del mercado")
                print("   El indicador de NT8 debe estar activo para obtener precios")
                print("   Las órdenes SL/TP se colocarán manualmente")
        except Exception as e:
            print(f"⚠ Error verificando datos del mercado: {e}")
            print("   Continuando sin verificación de precios...")
        
        # Obtener configuración de órdenes
        orders_config = config.get('orders', {})
        default_sl = orders_config.get('default_stop_loss_points', 100)
        default_tp = orders_config.get('default_take_profit_points', 200)
        default_qty = orders_config.get('default_quantity', 1)
        
        # Obtener direcciones de trading
        trading_directions = orders_config.get('trading_directions', {})
        buy_enabled = trading_directions.get('buy_enabled', True)
        sell_enabled = trading_directions.get('sell_enabled', True)
        
        # Obtener instrumentos activos
        instruments = config.get('instruments', {})
        active_instruments = []
        for symbol, instrument_config in instruments.items():
            if instrument_config.get('active', False):
                active_instruments.append(symbol)
        
        print(f"\n3️⃣ Configuración de órdenes:")
        print(f"   SL por defecto: {default_sl} puntos")
        print(f"   TP por defecto: {default_tp} puntos")
        print(f"   Cantidad por defecto: {default_qty}")
        print(f"   Compra habilitada: {'✅' if buy_enabled else '❌'}")
        print(f"   Venta habilitada: {'✅' if sell_enabled else '❌'}")
        print(f"   Instrumentos activos: {', '.join(active_instruments) if active_instruments else 'Ninguno'}")
        
        if not active_instruments:
            print("⚠ No hay instrumentos activos en la configuración")
            return
        
        # Ejecutar órdenes para cada instrumento activo
        print(f"\n4️⃣ Ejecutando órdenes para instrumentos activos...")
        
        for symbol in active_instruments:
            print(f"\n📈 Procesando instrumento: {symbol}")
            nt8_symbol = f"{symbol} SEP25"
            
            # Orden de compra
            if buy_enabled:
                print(f"  → Ejecutando orden de COMPRA para {nt8_symbol}")
                print(f"     SL: -{default_sl} puntos, TP: +{default_tp} puntos, Cantidad: {default_qty}")
                
                try:
                    result_buy = oif_operator.place_market_order_then_sl_tp(
                        asset=nt8_symbol,
                        direction="BUY",
                        stop_loss_points=-default_sl,
                        take_profit_points=default_tp,
                        quantity=default_qty,
                        wait_seconds=1.5
                    )
                    print("✅ Orden de compra ejecutada correctamente")
                except Exception as e:
                    print(f"❌ Error en orden de compra: {e}")
                
                time.sleep(2)  # Pausa entre órdenes
            
            # Orden de venta
            if sell_enabled:
                print(f"  → Ejecutando orden de VENTA para {nt8_symbol}")
                print(f"     SL: +{default_sl} puntos, TP: -{default_tp} puntos, Cantidad: {default_qty}")
                
                try:
                    result_sell = oif_operator.place_market_order_then_sl_tp(
                        asset=nt8_symbol,
                        direction="SELL",
                        stop_loss_points=default_sl,
                        take_profit_points=-default_tp,
                        quantity=default_qty,
                        wait_seconds=1.5
                    )
                    print("✅ Orden de venta ejecutada correctamente")
                except Exception as e:
                    print(f"❌ Error en orden de venta: {e}")
                
                time.sleep(2)  # Pausa entre órdenes
        
        print("\n" + "=" * 60)
        print("✅ DISPARADOR NINJA OPTIMIZADO COMPLETADO")
        print("   - Órdenes ejecutadas automáticamente")
        print("   - Configuración leída desde archivo YAML")
        print("   - Flujo optimizado sin interrupciones")
        
    except FileNotFoundError:
        print(f"❌ Error: Archivo de configuración {config_file} no encontrado")
        print("   Asegúrate de que config_ninja.yaml esté en el directorio actual")
    except yaml.YAMLError as e:
        print(f"❌ Error al cargar configuración YAML: {e}")
    except Exception as e:
        print(f"\n❌ Error general en el disparador optimizado: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    disparador_ninja_optimizado()
