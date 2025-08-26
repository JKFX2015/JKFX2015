#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de diagnóstico para órdenes pendientes
Identifica por qué las órdenes pendientes no se ejecutan como stop loss y take profit

Autor: Sistema de Trading
Fecha: 2024
"""

import time
import os
from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def verificar_ninja_trader():
    """Verifica si NinjaTrader está ejecutándose"""
    print("🔍 Verificando estado de NinjaTrader 8...")
    
    oif_operator = NinjaOIFEnhanced()
    is_running = oif_operator._is_ninja_trader_running()
    
    if is_running:
        print("✅ NinjaTrader 8 está ejecutándose")
    else:
        print("❌ NinjaTrader 8 NO está ejecutándose")
        print("   Las órdenes se escribirán en archivos pero no se procesarán")
    
    return is_running


def verificar_configuracion():
    """Verifica la configuración actual"""
    print("\n📋 Verificando configuración actual...")
    
    oif_operator = NinjaOIFEnhanced()
    
    print(f"   - Cuenta por defecto: {oif_operator.default_account}")
    print(f"   - Cantidad por defecto: {oif_operator.default_quantity}")
    print(f"   - TIF por defecto: {oif_operator.default_tif}")
    print(f"   - SL puntos por defecto: {oif_operator.default_sl_points}")
    print(f"   - TP puntos por defecto: {oif_operator.default_tp_points}")
    print(f"   - Asset por defecto: {oif_operator._get_default_asset()}")
    print(f"   - BUY habilitado: {oif_operator.check_trading_direction('BUY')}")
    print(f"   - SELL habilitado: {oif_operator.check_trading_direction('SELL')}")


def verificar_archivos_oif():
    """Verifica los archivos OIF de NinjaTrader"""
    print("\n📁 Verificando archivos OIF...")
    
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar carpeta incoming
    incoming_path = oif_operator.incoming_path
    if os.path.exists(incoming_path):
        print(f"✅ Carpeta incoming existe: {incoming_path}")
        
        # Listar archivos en incoming
        try:
            files = os.listdir(incoming_path)
            print(f"   - Archivos en incoming: {len(files)}")
            for file in files[:5]:  # Mostrar solo los primeros 5
                print(f"     * {file}")
            if len(files) > 5:
                print(f"     ... y {len(files) - 5} más")
        except Exception as e:
            print(f"   ❌ Error al listar archivos: {e}")
    else:
        print(f"❌ Carpeta incoming NO existe: {incoming_path}")
    
    # Verificar carpeta outgoing
    outgoing_path = oif_operator.outgoing_path
    if os.path.exists(outgoing_path):
        print(f"✅ Carpeta outgoing existe: {outgoing_path}")
    else:
        print(f"❌ Carpeta outgoing NO existe: {outgoing_path}")


def probar_orden_simple():
    """Prueba una orden simple para verificar que el sistema funciona"""
    print("\n🧪 Probando orden simple...")
    
    oif_operator = NinjaOIFEnhanced()
    
    try:
        # Orden simple de mercado
        order_result = oif_operator.place_market_order(
            asset="MNQ SEP25",
            direction="BUY",
            qty=1,
            order_id="TEST_SIMPLE_001"
        )
        
        print("✅ Orden simple enviada exitosamente:")
        print(order_result)
        
        return True
        
    except Exception as e:
        print(f"❌ Error al enviar orden simple: {e}")
        return False


def probar_ordenes_pendientes_buy():
    """Prueba específicamente las órdenes pendientes para BUY"""
    print("\n🧪 Probando órdenes pendientes para BUY...")
    
    oif_operator = NinjaOIFEnhanced()
    
    try:
        # Simular que se ejecutó una orden BUY a mercado
        entry_price = 20000.0
        
        print(f"📝 Simulando orden BUY ejecutada a {entry_price}")
        
        # Colocar órdenes pendientes
        pending_orders = oif_operator.place_pending_orders_for_buy_market(
            asset="MNQ SEP25",
            entry_price=entry_price,
            stop_loss_points=-100,  # 100 puntos por debajo
            take_profit_points=200,  # 200 puntos por encima
            order_id="TEST_BUY_PENDING_001"
        )
        
        print("✅ Órdenes pendientes para BUY enviadas:")
        print(pending_orders)
        
        # Mostrar detalles de las órdenes
        print("\n📋 Detalles de las órdenes pendientes:")
        for row in pending_orders.iter_rows(named=True):
            print(f"   - Pending ID: {row['pending_id']}")
            print(f"   - Entry Price: {row['entry_price']}")
            print(f"   - Stop Loss: {row['stop_loss_price']} ({row['stop_loss_points']} puntos)")
            print(f"   - Take Profit: {row['take_profit_price']} ({row['take_profit_points']} puntos)")
            print(f"   - SELL STOP Order ID: {row['sell_stop_order_id']}")
            print(f"   - SELL LIMIT Order ID: {row['sell_limit_order_id']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error al enviar órdenes pendientes para BUY: {e}")
        return False


def probar_ordenes_pendientes_sell():
    """Prueba específicamente las órdenes pendientes para SELL"""
    print("\n🧪 Probando órdenes pendientes para SELL...")
    
    oif_operator = NinjaOIFEnhanced()
    
    try:
        # Simular que se ejecutó una orden SELL a mercado
        entry_price = 20000.0
        
        print(f"📝 Simulando orden SELL ejecutada a {entry_price}")
        
        # Colocar órdenes pendientes
        pending_orders = oif_operator.place_pending_orders_for_sell_market(
            asset="MNQ SEP25",
            entry_price=entry_price,
            stop_loss_points=100,   # 100 puntos por encima
            take_profit_points=-200, # 200 puntos por debajo
            order_id="TEST_SELL_PENDING_001"
        )
        
        print("✅ Órdenes pendientes para SELL enviadas:")
        print(pending_orders)
        
        # Mostrar detalles de las órdenes
        print("\n📋 Detalles de las órdenes pendientes:")
        for row in pending_orders.iter_rows(named=True):
            print(f"   - Pending ID: {row['pending_id']}")
            print(f"   - Entry Price: {row['entry_price']}")
            print(f"   - Stop Loss: {row['stop_loss_price']} ({row['stop_loss_points']} puntos)")
            print(f"   - Take Profit: {row['take_profit_price']} ({row['take_profit_points']} puntos)")
            print(f"   - SELL LIMIT Order ID: {row['sell_limit_order_id']}")
            print(f"   - BUY LIMIT Order ID: {row['buy_limit_order_id']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error al enviar órdenes pendientes para SELL: {e}")
        return False


def verificar_contenido_archivo_oif():
    """Verifica el contenido del último archivo OIF generado"""
    print("\n📄 Verificando contenido del archivo OIF...")
    
    oif_operator = NinjaOIFEnhanced()
    
    try:
        # Leer el archivo OIF más reciente
        incoming_path = oif_operator.incoming_path
        if os.path.exists(incoming_path):
            files = [f for f in os.listdir(incoming_path) if f.endswith('.txt')]
            if files:
                # Ordenar por fecha de modificación
                files.sort(key=lambda x: os.path.getmtime(os.path.join(incoming_path, x)), reverse=True)
                latest_file = files[0]
                latest_file_path = os.path.join(incoming_path, latest_file)
                
                print(f"📁 Archivo más reciente: {latest_file}")
                print(f"📅 Última modificación: {time.ctime(os.path.getmtime(latest_file_path))}")
                
                # Leer contenido
                with open(latest_file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                print("📄 Contenido del archivo:")
                print("-" * 50)
                print(content)
                print("-" * 50)
                
                # Analizar líneas
                lines = content.strip().split('\n')
                print(f"\n📊 Análisis:")
                print(f"   - Total de líneas: {len(lines)}")
                
                for i, line in enumerate(lines, 1):
                    if line.strip():
                        parts = line.split(';')
                        print(f"   - Línea {i}: {len(parts)} campos")
                        if len(parts) >= 6:
                            action = parts[0]
                            asset = parts[2]
                            direction = parts[3]
                            order_type = parts[5]
                            print(f"     * Action: {action}, Asset: {asset}, Direction: {direction}, Type: {order_type}")
                
            else:
                print("❌ No se encontraron archivos .txt en la carpeta incoming")
        else:
            print("❌ Carpeta incoming no existe")
            
    except Exception as e:
        print(f"❌ Error al verificar archivo OIF: {e}")


def explicar_problema_potencial():
    """Explica posibles problemas con las órdenes pendientes"""
    print("\n" + "="*80)
    print("🔍 DIAGNÓSTICO DE PROBLEMAS CON ÓRDENES PENDIENTES")
    print("="*80)
    
    print("\n🎯 PROBLEMA REPORTADO:")
    print("   'No veo las órdenes pendientes, aparentemente no se ejecutaron como stop y take profit'")
    
    print("\n🔍 POSIBLES CAUSAS:")
    print("   1. NinjaTrader 8 no está ejecutándose")
    print("   2. Las carpetas OIF no existen o no son accesibles")
    print("   3. Los valores de puntos son muy grandes (configuración actual)")
    print("   4. Las órdenes se envían pero NinjaTrader las rechaza")
    print("   5. Problema con el formato de las órdenes OIF")
    print("   6. Las órdenes se colocan pero no se ven en la interfaz")
    
    print("\n📊 CONFIGURACIÓN ACTUAL PROBLEMÁTICA:")
    print("   - default_stop_loss_points: 100000 (muy grande)")
    print("   - default_take_profit_points: 200000 (muy grande)")
    print("   - Estos valores pueden causar precios fuera de rango")
    
    print("\n💡 SOLUCIONES SUGERIDAS:")
    print("   1. Verificar que NinjaTrader esté ejecutándose")
    print("   2. Reducir los valores de puntos por defecto")
    print("   3. Usar valores específicos en lugar de los por defecto")
    print("   4. Verificar el formato de las órdenes en NinjaTrader")
    print("   5. Revisar los logs de NinjaTrader para errores")


def main():
    """Función principal de diagnóstico"""
    print("🚀 DIAGNÓSTICO DE ÓRDENES PENDIENTES")
    print("="*60)
    
    # Configurar Polars
    set_polars_config()
    
    # Ejecutar diagnósticos
    ninja_running = verificar_ninja_trader()
    verificar_configuracion()
    verificar_archivos_oif()
    
    if ninja_running:
        probar_orden_simple()
        probar_ordenes_pendientes_buy()
        probar_ordenes_pendientes_sell()
        verificar_contenido_archivo_oif()
    else:
        print("\n⚠️ NinjaTrader no está ejecutándose. Las órdenes se escribirán en archivos pero no se procesarán.")
    
    explicar_problema_potencial()
    
    print("\n" + "="*60)
    print("✅ DIAGNÓSTICO COMPLETADO")
    print("="*60)
    print("\n📝 PRÓXIMOS PASOS:")
    print("   1. Revisar los resultados del diagnóstico")
    print("   2. Corregir la configuración si es necesario")
    print("   3. Ejecutar NinjaTrader si no está ejecutándose")
    print("   4. Probar con valores de puntos más pequeños")
    print("   5. Verificar las órdenes en la interfaz de NinjaTrader")


if __name__ == "__main__":
    main()
