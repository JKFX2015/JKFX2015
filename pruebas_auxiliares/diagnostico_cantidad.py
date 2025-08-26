#!/usr/bin/env python3
"""
Script de diagnóstico para verificar cantidades y detectar problemas
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced

def diagnostico_cantidad():
    """Diagnóstico completo de cantidades"""
    print("🔍 DIAGNÓSTICO DE CANTIDADES")
    print("=" * 60)
    
    try:
        # Inicializar el operador
        print("1️⃣ Inicializando operador...")
        oif_operator = NinjaOIFEnhanced()
        print("✅ Operador inicializado")
        
        # Verificar configuración
        print(f"\n2️⃣ CONFIGURACIÓN DEL OPERADOR:")
        print(f"   default_quantity: {oif_operator.default_quantity}")
        print(f"   default_account: {oif_operator.default_account}")
        print(f"   default_tif: {oif_operator.default_tif}")
        print(f"   default_sl_points: {oif_operator.default_sl_points}")
        print(f"   default_tp_points: {oif_operator.default_tp_points}")
        
        # Verificar archivo de configuración
        print(f"\n3️⃣ VERIFICANDO ARCHIVO DE CONFIGURACIÓN:")
        config_file = "config_ninja.yaml"
        if os.path.exists(config_file):
            print(f"   Archivo encontrado: {config_file}")
            
            import yaml
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
            
            orders_config = config.get('orders', {})
            print(f"   default_quantity en YAML: {orders_config.get('default_quantity', 'NO ENCONTRADO')}")
            print(f"   default_tif en YAML: {orders_config.get('default_tif', 'NO ENCONTRADO')}")
            print(f"   default_account en YAML: {config.get('account', {}).get('default', 'NO ENCONTRADO')}")
        else:
            print(f"   ❌ Archivo no encontrado: {config_file}")
        
        # Verificar métodos disponibles
        print(f"\n4️⃣ MÉTODOS DISPONIBLES:")
        methods = [
            'place_market_order_then_sl_tp_corrected',
            'place_market_order_with_auto_price',
            'place_stop_order',
            'place_limit_order',
            'place_oco_orders_corrected'
        ]
        
        for method in methods:
            if hasattr(oif_operator, method):
                print(f"   ✅ {method}")
            else:
                print(f"   ❌ {method}")
        
        # Probar obtención de precio
        print(f"\n5️⃣ PROBANDO OBTENCIÓN DE PRECIO:")
        symbol = "MNQ SEP25"
        
        try:
            price = oif_operator.get_current_market_price(
                asset=symbol,
                wait_for_price=False,
                timeout_seconds=5
            )
            
            if price:
                print(f"   ✅ Precio obtenido: {price}")
            else:
                print(f"   ❌ No se pudo obtener precio")
                
        except Exception as e:
            print(f"   ❌ Error obteniendo precio: {e}")
        
        # Verificar información del instrumento
        print(f"\n6️⃣ INFORMACIÓN DEL INSTRUMENTO:")
        try:
            instrument_info = oif_operator._get_instrument_info(symbol)
            print(f"   Tick size: {instrument_info.get('tick_size', 'NO ENCONTRADO')}")
            print(f"   Point value: {instrument_info.get('point_value', 'NO ENCONTRADO')}")
            print(f"   Margin requirement: {instrument_info.get('margin_requirement', 'NO ENCONTRADO')}")
        except Exception as e:
            print(f"   ❌ Error obteniendo información del instrumento: {e}")
        
        # Verificar archivos OIF
        print(f"\n7️⃣ VERIFICANDO ARCHIVOS OIF:")
        oif_path = oif_operator.oif_file_path
        if os.path.exists(oif_path):
            print(f"   ✅ Archivo OIF existe: {oif_path}")
            
            # Verificar contenido reciente
            try:
                with open(oif_path, 'r') as f:
                    lines = f.readlines()
                    if lines:
                        print(f"   Última línea: {lines[-1].strip()}")
                    else:
                        print(f"   Archivo vacío")
            except Exception as e:
                print(f"   ❌ Error leyendo archivo: {e}")
        else:
            print(f"   ❌ Archivo OIF no existe: {oif_path}")
        
        # Verificar archivo de datos NT8
        print(f"\n8️⃣ VERIFICANDO ARCHIVO DE DATOS NT8:")
        data_file = "C:\\temp\\nt8_data.txt"
        if os.path.exists(data_file):
            print(f"   ✅ Archivo de datos existe: {data_file}")
            
            # Verificar tamaño y contenido reciente
            file_size = os.path.getsize(data_file)
            print(f"   Tamaño del archivo: {file_size} bytes")
            
            try:
                with open(data_file, 'r') as f:
                    lines = f.readlines()
                    if lines:
                        print(f"   Líneas en archivo: {len(lines)}")
                        print(f"   Última línea: {lines[-1].strip()[:100]}...")
                    else:
                        print(f"   Archivo vacío")
            except Exception as e:
                print(f"   ❌ Error leyendo archivo: {e}")
        else:
            print(f"   ❌ Archivo de datos no existe: {data_file}")
        
        # Recomendaciones
        print(f"\n9️⃣ RECOMENDACIONES:")
        print(f"   ✅ Verifica que QUANTITY = 1 en el script")
        print(f"   ✅ Verifica que default_quantity = 1 en config_ninja.yaml")
        print(f"   ✅ Usa el script trading_ventas_simple_v2.py para método simplificado")
        print(f"   ✅ Cancela órdenes manualmente si se ejecutan múltiples")
        print(f"   ✅ Verifica que no haya múltiples instancias del script ejecutándose")
        
        print(f"\n" + "=" * 60)
        print(f"✅ DIAGNÓSTICO COMPLETADO")
        
    except Exception as e:
        print(f"\n❌ Error en diagnóstico: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    diagnostico_cantidad()
