#!/usr/bin/env python3
"""
Test simple de permisos y método corregido
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def test_permisos_simple():
    """
    Test simple de permisos y método corregido
    """
    print("🧪 TEST SIMPLE DE PERMISOS Y MÉTODO CORREGIDO")
    print("=" * 50)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        print(f"📁 Ruta incoming configurada: {oif_operator.incoming_path}")
        print(f"📁 Ruta existe: {os.path.exists(oif_operator.incoming_path)}")
        
        # Test 1: Verificar permisos
        print("\n1️⃣ Test de permisos...")
        try:
            test_file = os.path.join(oif_operator.incoming_path, "test_permisos.txt")
            with open(test_file, 'w') as f:
                f.write("test")
            
            if os.path.exists(test_file):
                os.remove(test_file)
                print("✅ Permisos OK - Se puede escribir en la carpeta")
            else:
                print("❌ No se pudo crear el archivo")
                
        except Exception as e:
            print(f"❌ Error de permisos: {e}")
            return
        
        # Test 2: Verificar método corregido (solo verificar que existe)
        print("\n2️⃣ Verificando método corregido...")
        if hasattr(oif_operator, 'place_market_order_then_sl_tp_corrected'):
            print("✅ Método corregido existe")
        else:
            print("❌ Método corregido no existe")
            return
        
        # Test 3: Verificar configuración
        print("\n3️⃣ Verificando configuración...")
        print(f"   Compras habilitadas: {oif_operator.buy_enabled}")
        print(f"   Ventas habilitadas: {oif_operator.sell_enabled}")
        print(f"   NinjaTrader ejecutándose: {oif_operator._is_ninja_trader_running()}")
        
        # Test 4: Probar orden de venta (que está habilitada)
        print("\n4️⃣ Probando orden de venta con método corregido...")
        
        if oif_operator.sell_enabled:
            try:
                order = oif_operator.place_market_order_then_sl_tp_corrected(
                    asset="MNQ SEP25",
                    direction="SELL",
                    stop_loss_points=25,  # Muy conservador
                    take_profit_points=-50,  # Muy conservador
                    wait_seconds=2.0,
                    max_wait_for_execution=5.0
                )
                
                print("✅ Orden de venta exitosa:")
                print(order)
                
            except Exception as e:
                print(f"❌ Error en orden de venta: {e}")
        else:
            print("⚠ Ventas no están habilitadas en la configuración")
        
        print("\n" + "=" * 50)
        print("✅ TEST COMPLETADO")
        
    except Exception as e:
        print(f"\n❌ Error en test: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_permisos_simple()
