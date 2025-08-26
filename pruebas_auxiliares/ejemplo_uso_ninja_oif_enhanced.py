#!/usr/bin/env python3
"""
Ejemplo de uso del NINJA_OIF_Enhanced.py
Este archivo muestra cómo usar las nuevas funcionalidades para órdenes con stop loss y take profit
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config


def ejemplo_ordenes_basicas():
    """Ejemplos de órdenes básicas"""
    print("=== EJEMPLOS DE ÓRDENES BÁSICAS ===")
    
    oif = NinjaOIFEnhanced()
    
    # 1. Orden de mercado simple
    print("\n1. Orden de mercado simple:")
    order = oif.place_market_order(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=1
    )
    print(f"Orden creada: {order}")
    
    # 2. Orden límite
    print("\n2. Orden límite:")
    order = oif.place_limit_order(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=1,
        limit_price=20000.0
    )
    print(f"Orden creada: {order}")
    
    # 3. Orden stop
    print("\n3. Orden stop:")
    order = oif.place_stop_order(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=1,
        stop_price=19500.0
    )
    print(f"Orden creada: {order}")


def ejemplo_ordenes_con_sl_tp():
    """Ejemplos de órdenes con stop loss y take profit"""
    print("\n\n=== EJEMPLOS DE ÓRDENES CON STOP LOSS Y TAKE PROFIT ===")
    
    oif = NinjaOIFEnhanced()
    
    # 1. Orden de mercado con SL/TP
    print("\n1. Orden de mercado con Stop Loss y Take Profit:")
    order = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=1,
        stop_loss=19500.0,    # Stop Loss en 19500
        take_profit=20500.0   # Take Profit en 20500
    )
    print(f"Orden creada: {order}")
    
    # 2. Orden límite con SL/TP
    print("\n2. Orden límite con Stop Loss y Take Profit:")
    order = oif.place_limit_order_with_sl_tp(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=1,
        limit_price=20000.0,  # Precio de entrada
        stop_loss=19500.0,    # Stop Loss en 19500
        take_profit=20500.0   # Take Profit en 20500
    )
    print(f"Orden creada: {order}")
    
    # 3. Orden de venta con SL/TP
    print("\n3. Orden de venta con Stop Loss y Take Profit:")
    order = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="MNQ SEP25",
        direction="SELL",
        qty=1,
        stop_loss=20500.0,    # Stop Loss en 20500 (por encima del precio de venta)
        take_profit=19500.0   # Take Profit en 19500 (por debajo del precio de venta)
    )
    print(f"Orden creada: {order}")


def ejemplo_estrategias_avanzadas():
    """Ejemplos de estrategias más avanzadas"""
    print("\n\n=== EJEMPLOS DE ESTRATEGIAS AVANZADAS ===")
    
    oif = NinjaOIFEnhanced()
    
    # 1. Estrategia con múltiples contratos
    print("\n1. Estrategia con múltiples contratos:")
    order = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=5,  # 5 contratos
        stop_loss=19500.0,
        take_profit=20500.0,
        strategy="MULTI_CONTRACT_STRATEGY"
    )
    print(f"Orden creada: {order}")
    
    # 2. Estrategia con diferentes timeframes
    print("\n2. Estrategia con diferentes timeframes:")
    # Orden en MNQ (Nasdaq)
    order1 = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=2,
        stop_loss=19500.0,
        take_profit=20500.0,
        strategy="MULTI_ASSET_STRATEGY"
    )
    
    # Orden en ES (S&P 500)
    order2 = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="ES SEP25",
        direction="BUY",
        qty=1,
        stop_loss=4500.0,
        take_profit=4700.0,
        strategy="MULTI_ASSET_STRATEGY"
    )
    print(f"Órdenes creadas para estrategia multi-asset")


def ejemplo_gestion_riesgo():
    """Ejemplos de gestión de riesgo"""
    print("\n\n=== EJEMPLOS DE GESTIÓN DE RIESGO ===")
    
    oif = NinjaOIFEnhanced()
    
    # 1. Ratio riesgo/beneficio 1:2
    print("\n1. Ratio riesgo/beneficio 1:2:")
    precio_entrada = 20000.0
    stop_loss = 19800.0  # 200 puntos de riesgo
    take_profit = 20400.0  # 400 puntos de beneficio (1:2)
    
    order = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=1,
        stop_loss=stop_loss,
        take_profit=take_profit,
        strategy="RISK_REWARD_1_2"
    )
    print(f"Orden creada con ratio 1:2 - Entrada: {precio_entrada}, SL: {stop_loss}, TP: {take_profit}")
    
    # 2. Ratio riesgo/beneficio 1:3
    print("\n2. Ratio riesgo/beneficio 1:3:")
    precio_entrada = 20000.0
    stop_loss = 19800.0  # 200 puntos de riesgo
    take_profit = 20600.0  # 600 puntos de beneficio (1:3)
    
    order = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=1,
        stop_loss=stop_loss,
        take_profit=take_profit,
        strategy="RISK_REWARD_1_3"
    )
    print(f"Orden creada con ratio 1:3 - Entrada: {precio_entrada}, SL: {stop_loss}, TP: {take_profit}")


def ejemplo_operaciones_reales():
    """Ejemplos de operaciones reales con diferentes instrumentos"""
    print("\n\n=== EJEMPLOS DE OPERACIONES REALES ===")
    
    oif = NinjaOIFEnhanced()
    
    # 1. Operación en MNQ (Nasdaq)
    print("\n1. Operación en MNQ (Nasdaq):")
    order = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="MNQ SEP25",
        direction="BUY",
        qty=1,
        stop_loss=19500.0,
        take_profit=20500.0,
        strategy="NASDAQ_LONG"
    )
    
    # 2. Operación en ES (S&P 500)
    print("\n2. Operación en ES (S&P 500):")
    order = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="ES SEP25",
        direction="SELL",
        qty=1,
        stop_loss=4700.0,
        take_profit=4500.0,
        strategy="SP500_SHORT"
    )
    
    # 3. Operación en YM (Dow Jones)
    print("\n3. Operación en YM (Dow Jones):")
    order = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="YM SEP25",
        direction="BUY",
        qty=1,
        stop_loss=38000.0,
        take_profit=40000.0,
        strategy="DOW_LONG"
    )
    
    # 4. Operación en CL (Crude Oil)
    print("\n4. Operación en CL (Crude Oil):")
    order = oif.place_market_order_with_sl_tp(
        account="Sim101",
        asset="CL SEP25",
        direction="BUY",
        qty=1,
        stop_loss=75.0,
        take_profit=85.0,
        strategy="OIL_LONG"
    )


def ejemplo_cancelacion_y_cierre():
    """Ejemplos de cancelación y cierre de órdenes"""
    print("\n\n=== EJEMPLOS DE CANCELACIÓN Y CIERRE ===")
    
    oif = NinjaOIFEnhanced()
    
    # 1. Cancelar una orden específica
    print("\n1. Cancelar una orden específica:")
    order_id = "ORDER_1_20241201_143022"
    cancel_order = oif.cancel_order(order_id)
    print(f"Orden cancelada: {cancel_order}")
    
    # 2. Cerrar una posición específica
    print("\n2. Cerrar una posición específica:")
    close_order = oif.close_position(
        account="Sim101",
        asset="MNQ SEP25",
        direction="SELL",  # Dirección opuesta para cerrar posición larga
        qty=1
    )
    print(f"Posición cerrada: {close_order}")
    
    # 3. Cerrar todas las posiciones
    print("\n3. Cerrar todas las posiciones:")
    # Descomenta la siguiente línea para ejecutar
    # flatten_order = oif.flatten_everything()
    # print(f"Todas las posiciones cerradas: {flatten_order}")
    print("(Comentado para evitar cierre accidental)")


def main():
    """Función principal que ejecuta todos los ejemplos"""
    print("EJEMPLOS DE USO DE NINJA_OIF_ENHANCED")
    print("=" * 50)
    
    # Configurar Polars para mejor visualización
    set_polars_config()
    
    try:
        # Ejecutar todos los ejemplos
        ejemplo_ordenes_basicas()
        ejemplo_ordenes_con_sl_tp()
        ejemplo_estrategias_avanzadas()
        ejemplo_gestion_riesgo()
        ejemplo_operaciones_reales()
        ejemplo_cancelacion_y_cierre()
        
        print("\n\n" + "=" * 50)
        print("TODOS LOS EJEMPLOS COMPLETADOS EXITOSAMENTE")
        print("=" * 50)
        
    except Exception as e:
        print(f"\nError durante la ejecución: {e}")
        print("Verifica que NinjaTrader 8 esté configurado correctamente")


if __name__ == "__main__":
    main()
