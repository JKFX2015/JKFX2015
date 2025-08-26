#!/usr/bin/env python3
"""
Script de prueba para verificar los cálculos de stop loss y take profit
Este script muestra cómo se calculan los precios de SL y TP para diferentes escenarios
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def test_sl_tp_calculations():
    """Prueba los cálculos de stop loss y take profit"""
    
    print("=== Prueba de Cálculos de Stop Loss y Take Profit ===\n")
    
    # Configurar Polars
    set_polars_config()
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # Configuración de prueba
    test_cases = [
        {
            "asset": "MNQ SEP25",
            "entry_price": 20000.0,
            "direction": "BUY",
            "stop_loss_points": -100,  # 100 puntos por debajo
            "take_profit_points": 200,  # 200 puntos por encima
            "description": "Compra MNQ - SL 100 puntos abajo, TP 200 puntos arriba"
        },
        {
            "asset": "MNQ SEP25",
            "entry_price": 20000.0,
            "direction": "SELL",
            "stop_loss_points": 100,   # 100 puntos por encima
            "take_profit_points": -200, # 200 puntos por debajo
            "description": "Venta MNQ - SL 100 puntos arriba, TP 200 puntos abajo"
        },
        {
            "asset": "ES SEP25",
            "entry_price": 4500.0,
            "direction": "BUY",
            "stop_loss_points": -50,   # 50 puntos por debajo
            "take_profit_points": 100,  # 100 puntos por encima
            "description": "Compra ES - SL 50 puntos abajo, TP 100 puntos arriba"
        },
        {
            "asset": "ES SEP25",
            "entry_price": 4500.0,
            "direction": "SELL",
            "stop_loss_points": 50,    # 50 puntos por encima
            "take_profit_points": -100, # 100 puntos por debajo
            "description": "Venta ES - SL 50 puntos arriba, TP 100 puntos abajo"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"Prueba {i}: {test_case['description']}")
        print(f"   Asset: {test_case['asset']}")
        print(f"   Dirección: {test_case['direction']}")
        print(f"   Precio de entrada: {test_case['entry_price']}")
        print(f"   Stop Loss puntos: {test_case['stop_loss_points']}")
        print(f"   Take Profit puntos: {test_case['take_profit_points']}")
        
        # Obtener información del instrumento
        instrument_info = oif_operator._get_instrument_info(test_case['asset'])
        print(f"   Tick size: {instrument_info['tick_size']}")
        
        # Calcular precios manualmente para verificar
        tick_size = instrument_info['tick_size']
        entry_price = test_case['entry_price']
        direction = test_case['direction']
        sl_points = test_case['stop_loss_points']
        tp_points = test_case['take_profit_points']
        
        # Cálculo manual
        if direction == "BUY":
            sl_price_manual = entry_price + (sl_points * tick_size)
            tp_price_manual = entry_price + (tp_points * tick_size)
        else:  # SELL
            sl_price_manual = entry_price + (sl_points * tick_size)
            tp_price_manual = entry_price + (tp_points * tick_size)
        
        # Cálculo usando la función del sistema
        sl_price_system = oif_operator._calculate_price_from_points(
            entry_price, sl_points, direction, instrument_info
        )
        tp_price_system = oif_operator._calculate_price_from_points(
            entry_price, tp_points, direction, instrument_info
        )
        
        print(f"   Cálculo manual:")
        print(f"     Stop Loss: {entry_price} + ({sl_points} × {tick_size}) = {sl_price_manual}")
        print(f"     Take Profit: {entry_price} + ({tp_points} × {tick_size}) = {tp_price_manual}")
        print(f"   Cálculo del sistema:")
        print(f"     Stop Loss: {sl_price_system}")
        print(f"     Take Profit: {tp_price_system}")
        
        # Verificar que los cálculos coincidan
        if abs(sl_price_manual - sl_price_system) < 0.001 and abs(tp_price_manual - tp_price_system) < 0.001:
            print(f"   ✅ Cálculos correctos")
        else:
            print(f"   ❌ Error en los cálculos")
            print(f"      SL manual: {sl_price_manual}, SL sistema: {sl_price_system}")
            print(f"      TP manual: {tp_price_manual}, TP sistema: {tp_price_system}")
        
        print()
    
    # Probar órdenes completas
    print("=== Prueba de Órdenes Completas ===")
    
    # Orden de compra
    print("\n1. Orden de compra con SL/TP:")
    order1 = oif_operator.place_market_order_with_sl_tp_points(
        asset="MNQ SEP25",
        direction="BUY",
        entry_price=20000.0,
        stop_loss_points=-100,
        take_profit_points=200
    )
    print(order1)
    
    # Orden de venta
    print("\n2. Orden de venta con SL/TP:")
    order2 = oif_operator.place_market_order_with_sl_tp_points(
        asset="ES SEP25",
        direction="SELL",
        entry_price=4500.0,
        stop_loss_points=50,
        take_profit_points=-100
    )
    print(order2)
    
    print("\n=== Fin de las pruebas ===")
    print("\nNotas importantes:")
    print("- Para órdenes BUY: SL por debajo (negativo), TP por encima (positivo)")
    print("- Para órdenes SELL: SL por encima (positivo), TP por debajo (negativo)")
    print("- Los precios se calculan usando: precio_entrada + (puntos × tick_size)")

if __name__ == "__main__":
    test_sl_tp_calculations()
