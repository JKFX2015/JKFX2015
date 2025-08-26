#!/usr/bin/env python3
"""
Script para configurar fácilmente los parámetros de trading
"""

import yaml
import os

def configurar_trading():
    """Configura los parámetros de trading de forma interactiva"""
    print("🛠️ CONFIGURADOR DE TRADING")
    print("=" * 50)
    
    # Cargar configuración actual
    config_path = "config_ninja.yaml"
    
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
    else:
        print("❌ No se encontró config_ninja.yaml")
        return
    
    print("📊 CONFIGURACIÓN ACTUAL:")
    print(f"   Buy habilitado: {config['orders']['trading_directions']['buy_enabled']}")
    print(f"   Sell habilitado: {config['orders']['trading_directions']['sell_enabled']}")
    print(f"   Instrumento MNQ activo: {config['instruments']['MNQ']['active']}")
    print(f"   SL por defecto: {config['orders']['default_stop_loss_points']} puntos")
    print(f"   TP por defecto: {config['orders']['default_take_profit_points']} puntos")
    
    print("\n🎯 ¿QUÉ QUIERES CONFIGURAR?")
    print("1. Habilitar/deshabilitar órdenes de compra (BUY)")
    print("2. Habilitar/deshabilitar órdenes de venta (SELL)")
    print("3. Cambiar SL/TP por defecto")
    print("4. Activar/desactivar instrumentos")
    print("5. Ver configuración completa")
    print("6. Salir")
    
    while True:
        try:
            opcion = input("\nSelecciona una opción (1-6): ").strip()
            
            if opcion == "1":
                # Configurar BUY
                actual = config['orders']['trading_directions']['buy_enabled']
                print(f"Estado actual BUY: {actual}")
                nuevo = input("¿Habilitar órdenes de compra? (s/n): ").lower().strip() == 's'
                config['orders']['trading_directions']['buy_enabled'] = nuevo
                print(f"✅ BUY {'habilitado' if nuevo else 'deshabilitado'}")
                
            elif opcion == "2":
                # Configurar SELL
                actual = config['orders']['trading_directions']['sell_enabled']
                print(f"Estado actual SELL: {actual}")
                nuevo = input("¿Habilitar órdenes de venta? (s/n): ").lower().strip() == 's'
                config['orders']['trading_directions']['sell_enabled'] = nuevo
                print(f"✅ SELL {'habilitado' if nuevo else 'deshabilitado'}")
                
            elif opcion == "3":
                # Configurar SL/TP
                print(f"SL actual: {config['orders']['default_stop_loss_points']} puntos")
                print(f"TP actual: {config['orders']['default_take_profit_points']} puntos")
                
                try:
                    nuevo_sl = int(input("Nuevo SL en puntos (ej: 50): "))
                    nuevo_tp = int(input("Nuevo TP en puntos (ej: 100): "))
                    
                    config['orders']['default_stop_loss_points'] = nuevo_sl
                    config['orders']['default_take_profit_points'] = nuevo_tp
                    
                    print(f"✅ SL configurado a {nuevo_sl} puntos")
                    print(f"✅ TP configurado a {nuevo_tp} puntos")
                    
                except ValueError:
                    print("❌ Valores inválidos")
                    
            elif opcion == "4":
                # Configurar instrumentos
                print("📈 INSTRUMENTOS:")
                for symbol, info in config['instruments'].items():
                    estado = "ACTIVO" if info['active'] else "INACTIVO"
                    print(f"   {symbol}: {estado} - {info['name']}")
                
                symbol = input("\n¿Qué instrumento configurar? (MNQ/ES/YM): ").upper().strip()
                if symbol in config['instruments']:
                    actual = config['instruments'][symbol]['active']
                    nuevo = input(f"¿Activar {symbol}? (s/n): ").lower().strip() == 's'
                    config['instruments'][symbol]['active'] = nuevo
                    print(f"✅ {symbol} {'activado' if nuevo else 'desactivado'}")
                else:
                    print("❌ Instrumento no válido")
                    
            elif opcion == "5":
                # Ver configuración completa
                print("\n📋 CONFIGURACIÓN COMPLETA:")
                print("=" * 40)
                print("🎯 TRADING:")
                print(f"   BUY: {config['orders']['trading_directions']['buy_enabled']}")
                print(f"   SELL: {config['orders']['trading_directions']['sell_enabled']}")
                print(f"   SL: {config['orders']['default_stop_loss_points']} puntos")
                print(f"   TP: {config['orders']['default_take_profit_points']} puntos")
                print(f"   Cantidad: {config['orders']['default_quantity']}")
                print(f"   TIF: {config['orders']['default_tif']}")
                
                print("\n📈 INSTRUMENTOS:")
                for symbol, info in config['instruments'].items():
                    estado = "✅" if info['active'] else "❌"
                    print(f"   {estado} {symbol}: {info['name']}")
                
            elif opcion == "6":
                break
                
            else:
                print("❌ Opción inválida")
                continue
            
            # Guardar configuración
            try:
                with open(config_path, 'w', encoding='utf-8') as file:
                    yaml.dump(config, file, default_flow_style=False, allow_unicode=True)
                print("💾 Configuración guardada")
            except Exception as e:
                print(f"❌ Error guardando configuración: {e}")
                
        except KeyboardInterrupt:
            print("\n👋 Saliendo...")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    configurar_trading()
