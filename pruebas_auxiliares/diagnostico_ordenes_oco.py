#!/usr/bin/env python3
"""
Diagnóstico de órdenes OCO - Identificar problemas con SL/TP
"""

import sys
import os
import time
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def diagnostico_ordenes_oco():
    """
    Diagnóstico específico para órdenes OCO
    """
    print("🔍 DIAGNÓSTICO DE ÓRDENES OCO")
    print("=" * 60)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # Obtener información del instrumento
        asset = "MNQ SEP25"
        instrument_info = oif_operator._get_instrument_info(asset)
        print(f"\n📊 Información del instrumento {asset}:")
        print(f"   Tick size: {instrument_info.get('tick_size', 0.25)}")
        print(f"   Point value: {instrument_info.get('point_value', 5.0)}")
        
        # Simular precio de entrada
        entry_price = 20000.0
        print(f"\n💰 Precio de entrada simulado: {entry_price}")
        
        # Test 1: Orden de VENTA con SL/TP
        print(f"\n🧪 TEST 1: Orden de VENTA (SELL) con SL/TP")
        print(f"   Dirección: SELL")
        print(f"   SL: +100 puntos (por encima)")
        print(f"   TP: -200 puntos (por debajo)")
        
        # Calcular precios manualmente
        sl_points = 100
        tp_points = -200
        direction = "SELL"
        
        sl_price = oif_operator._calculate_price_from_points(
            entry_price, sl_points, direction, instrument_info
        )
        tp_price = oif_operator._calculate_price_from_points(
            entry_price, tp_points, direction, instrument_info
        )
        
        print(f"\n📈 Cálculos manuales:")
        print(f"   SL price: {entry_price} + ({sl_points} * {instrument_info.get('tick_size', 0.25)}) = {sl_price}")
        print(f"   TP price: {entry_price} + ({tp_points} * {instrument_info.get('tick_size', 0.25)}) = {tp_price}")
        
        # Verificar lógica de órdenes OCO
        print(f"\n🔄 Lógica de órdenes OCO para VENTA:")
        print(f"   Posición principal: SELL (vendemos a {entry_price})")
        print(f"   Para cerrar posición SELL necesitamos: BUY")
        print(f"   SL OCO: BUY STOPMARKET @ {sl_price} (por encima para cerrar venta)")
        print(f"   TP OCO: BUY LIMIT @ {tp_price} (por debajo para cerrar venta)")
        
        # Verificar si los precios son válidos
        print(f"\n✅ Validación de precios:")
        if sl_price > entry_price:
            print(f"   ✅ SL válido: {sl_price} > {entry_price}")
        else:
            print(f"   ❌ SL inválido: {sl_price} <= {entry_price}")
            
        if tp_price < entry_price:
            print(f"   ✅ TP válido: {tp_price} < {entry_price}")
        else:
            print(f"   ❌ TP inválido: {tp_price} >= {entry_price}")
        
        # Test 2: Orden de COMPRA con SL/TP
        print(f"\n🧪 TEST 2: Orden de COMPRA (BUY) con SL/TP")
        print(f"   Dirección: BUY")
        print(f"   SL: -100 puntos (por debajo)")
        print(f"   TP: +200 puntos (por encima)")
        
        # Calcular precios manualmente
        sl_points = -100
        tp_points = 200
        direction = "BUY"
        
        sl_price_buy = oif_operator._calculate_price_from_points(
            entry_price, sl_points, direction, instrument_info
        )
        tp_price_buy = oif_operator._calculate_price_from_points(
            entry_price, tp_points, direction, instrument_info
        )
        
        print(f"\n📈 Cálculos manuales:")
        print(f"   SL price: {entry_price} + ({sl_points} * {instrument_info.get('tick_size', 0.25)}) = {sl_price_buy}")
        print(f"   TP price: {entry_price} + ({tp_points} * {instrument_info.get('tick_size', 0.25)}) = {tp_price_buy}")
        
        # Verificar lógica de órdenes OCO
        print(f"\n🔄 Lógica de órdenes OCO para COMPRA:")
        print(f"   Posición principal: BUY (compramos a {entry_price})")
        print(f"   Para cerrar posición BUY necesitamos: SELL")
        print(f"   SL OCO: SELL STOPMARKET @ {sl_price_buy} (por debajo para cerrar compra)")
        print(f"   TP OCO: SELL LIMIT @ {tp_price_buy} (por encima para cerrar compra)")
        
        # Verificar si los precios son válidos
        print(f"\n✅ Validación de precios:")
        if sl_price_buy < entry_price:
            print(f"   ✅ SL válido: {sl_price_buy} < {entry_price}")
        else:
            print(f"   ❌ SL inválido: {sl_price_buy} >= {entry_price}")
            
        if tp_price_buy > entry_price:
            print(f"   ✅ TP válido: {tp_price_buy} > {entry_price}")
        else:
            print(f"   ❌ TP inválido: {tp_price_buy} <= {entry_price}")
        
        # Test 3: Simular el error específico
        print(f"\n🧪 TEST 3: Simular el error específico")
        print(f"   Error reportado: 'Buy stop or buy stop limit orders can't be placed below the market'")
        print(f"   Orden afectada: 'Buy 1 StopMarket @ 20025'")
        
        print(f"\n🔍 Análisis del error:")
        print(f"   - Se está intentando colocar una orden BUY STOPMARKET @ 20025")
        print(f"   - Para una orden de venta (SELL), las órdenes OCO deben ser BUY")
        print(f"   - El precio 20025 está por encima del precio de entrada 20000")
        print(f"   - Esto debería ser válido para cerrar una posición de venta")
        
        print(f"\n💡 Posibles causas del error:")
        print(f"   1. El precio de mercado actual es menor a 20025")
        print(f"   2. NinjaTrader interpreta incorrectamente la dirección")
        print(f"   3. Hay un problema en el formato del archivo OIF")
        print(f"   4. La lógica de cálculo de precios es incorrecta")
        
        # Obtener precio actual del mercado si está disponible
        print(f"\n📊 Verificando precio actual del mercado...")
        try:
            current_market_price = oif_operator.get_current_market_price(asset, wait_for_price=False, timeout_seconds=5)
            if current_market_price is not None:
                print(f"   Precio actual del mercado: {current_market_price}")
                if current_market_price < 20025:
                    print(f"   ❌ PROBLEMA IDENTIFICADO: El precio actual ({current_market_price}) es menor al SL ({20025})")
                    print(f"   💡 SOLUCIÓN: Ajustar los puntos de SL/TP o esperar a que el precio suba")
                else:
                    print(f"   ✅ El precio actual es válido para el SL")
            else:
                print(f"   ⚠ No se pudo obtener precio actual del mercado")
        except Exception as e:
            print(f"   ❌ Error obteniendo precio actual: {e}")
        
        print(f"\n" + "=" * 60)
        print(f"✅ DIAGNÓSTICO COMPLETADO")
        print(f"   Revisa los resultados arriba para identificar el problema específico")
        
    except Exception as e:
        print(f"\n❌ Error en el diagnóstico: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    diagnostico_ordenes_oco()
