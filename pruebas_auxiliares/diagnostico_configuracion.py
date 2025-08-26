#!/usr/bin/env python3
"""
Script de diagnóstico para verificar la carga de configuración
"""

import yaml
import os
from NINJA_OIF_Enhanced import NinjaOIFEnhanced

def verificar_configuracion_directa():
    """Verifica la configuración cargando directamente el archivo YAML"""
    print("🔍 DIAGNÓSTICO DE CONFIGURACIÓN")
    print("=" * 60)
    
    # Verificar si el archivo existe
    config_file = "config_ninja.yaml"
    if not os.path.exists(config_file):
        print(f"❌ ERROR: El archivo {config_file} no existe")
        return
    
    print(f"✅ Archivo {config_file} encontrado")
    
    # Cargar configuración directamente
    try:
        with open(config_file, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        print("✅ Configuración YAML cargada correctamente")
    except Exception as e:
        print(f"❌ ERROR al cargar YAML: {e}")
        return
    
    # Verificar estructura de configuración
    print("\n📋 ESTRUCTURA DE CONFIGURACIÓN:")
    print(f"   - orders: {'✅' if 'orders' in config else '❌'}")
    print(f"   - trading_directions: {'✅' if 'orders' in config and 'trading_directions' in config['orders'] else '❌'}")
    print(f"   - buy_enabled: {'✅' if 'orders' in config and 'trading_directions' in config['orders'] and 'buy_enabled' in config['orders']['trading_directions'] else '❌'}")
    print(f"   - sell_enabled: {'✅' if 'orders' in config and 'trading_directions' in config['orders'] and 'sell_enabled' in config['orders']['trading_directions'] else '❌'}")
    
    # Mostrar valores específicos
    if 'orders' in config and 'trading_directions' in config['orders']:
        trading_dirs = config['orders']['trading_directions']
        print(f"\n📊 VALORES DE CONFIGURACIÓN:")
        print(f"   - buy_enabled: {trading_dirs.get('buy_enabled', 'NO ENCONTRADO')}")
        print(f"   - sell_enabled: {trading_dirs.get('sell_enabled', 'NO ENCONTRADO')}")
        
        # Verificar tipos de datos
        print(f"\n🔍 TIPOS DE DATOS:")
        print(f"   - buy_enabled tipo: {type(trading_dirs.get('buy_enabled'))}")
        print(f"   - sell_enabled tipo: {type(trading_dirs.get('sell_enabled'))}")
        
        # Verificar valores booleanos
        buy_enabled = trading_dirs.get('buy_enabled')
        sell_enabled = trading_dirs.get('sell_enabled')
        
        print(f"\n✅ VERIFICACIÓN BOOLEANA:")
        print(f"   - buy_enabled == False: {buy_enabled == False}")
        print(f"   - sell_enabled == True: {sell_enabled == True}")
        print(f"   - buy_enabled is False: {buy_enabled is False}")
        print(f"   - sell_enabled is True: {sell_enabled is True}")
        
    else:
        print("❌ ERROR: No se encontró la estructura de trading_directions")

def verificar_configuracion_clase():
    """Verifica la configuración a través de la clase NinjaOIFEnhanced"""
    print("\n" + "=" * 60)
    print("🔍 VERIFICACIÓN A TRAVÉS DE LA CLASE")
    print("=" * 60)
    
    try:
        # Crear instancia de la clase
        oif_operator = NinjaOIFEnhanced()
        print("✅ Instancia de NinjaOIFEnhanced creada correctamente")
        
        # Verificar valores de la instancia
        print(f"\n📊 VALORES DE LA INSTANCIA:")
        print(f"   - self.buy_enabled: {oif_operator.buy_enabled}")
        print(f"   - self.sell_enabled: {oif_operator.sell_enabled}")
        
        # Verificar tipos de datos
        print(f"\n🔍 TIPOS DE DATOS DE LA INSTANCIA:")
        print(f"   - self.buy_enabled tipo: {type(oif_operator.buy_enabled)}")
        print(f"   - self.sell_enabled tipo: {type(oif_operator.sell_enabled)}")
        
        # Verificar valores booleanos
        print(f"\n✅ VERIFICACIÓN BOOLEANA DE LA INSTANCIA:")
        print(f"   - self.buy_enabled == False: {oif_operator.buy_enabled == False}")
        print(f"   - self.sell_enabled == True: {oif_operator.sell_enabled == True}")
        print(f"   - self.buy_enabled is False: {oif_operator.buy_enabled is False}")
        print(f"   - self.sell_enabled is True: {oif_operator.sell_enabled is True}")
        
        # Probar verificación de direcciones
        print(f"\n🧪 PRUEBA DE VERIFICACIÓN DE DIRECCIONES:")
        
        # Probar compra (debería fallar)
        try:
            result = oif_operator.check_trading_direction("BUY")
            print(f"   - check_trading_direction('BUY'): {result}")
        except Exception as e:
            print(f"   - check_trading_direction('BUY'): ❌ {e}")
        
        # Probar venta (debería funcionar)
        try:
            result = oif_operator.check_trading_direction("SELL")
            print(f"   - check_trading_direction('SELL'): {result}")
        except Exception as e:
            print(f"   - check_trading_direction('SELL'): ❌ {e}")
        
    except Exception as e:
        print(f"❌ ERROR al crear instancia: {e}")
        import traceback
        traceback.print_exc()

def probar_ordenes():
    """Prueba el envío de órdenes para verificar el comportamiento"""
    print("\n" + "=" * 60)
    print("🧪 PRUEBA DE ÓRDENES")
    print("=" * 60)
    
    try:
        oif_operator = NinjaOIFEnhanced()
        
        # Probar orden de venta (debería funcionar)
        print("\n📝 Probando orden de venta...")
        try:
            order = oif_operator.place_market_order(
                direction="SELL",
                qty=1
            )
            print("✅ Orden de venta enviada correctamente")
            print(order)
        except Exception as e:
            print(f"❌ ERROR en orden de venta: {e}")
        
        # Probar orden de compra (debería fallar)
        print("\n📝 Probando orden de compra...")
        try:
            order = oif_operator.place_market_order(
                direction="BUY",
                qty=1
            )
            print("❌ ERROR: Se permitió enviar orden de compra")
            print(order)
        except Exception as e:
            print(f"✅ CORRECTO: Orden de compra rechazada: {e}")
        
    except Exception as e:
        print(f"❌ ERROR en prueba de órdenes: {e}")

if __name__ == '__main__':
    verificar_configuracion_directa()
    verificar_configuracion_clase()
    probar_ordenes()
    
    print("\n" + "=" * 60)
    print("🎉 DIAGNÓSTICO COMPLETADO")
    print("=" * 60)
