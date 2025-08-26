#!/usr/bin/env python3
"""
Script de prueba para verificar la configuración de instrumentos con active/inactive
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== Prueba de Configuración de Instrumentos ===\n")
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # 1. Verificar estado de instrumentos
    print("1. Estado de Instrumentos:")
    instruments_status = oif_operator.check_instruments_status()
    print()
    
    # 2. Listar solo instrumentos activos
    print("2. Instrumentos Activos:")
    active_instruments = oif_operator.list_available_instruments(only_active=True)
    print(active_instruments)
    print()
    
    # 3. Listar todos los instrumentos (activos e inactivos)
    print("3. Todos los Instrumentos:")
    all_instruments = oif_operator.list_available_instruments(only_active=False)
    print(all_instruments)
    print()
    
    # 4. Probar orden con instrumento activo
    print("4. Probando orden con instrumento activo (MNQ):")
    try:
        order1 = oif_operator.place_market_order_with_sl_tp_points(
            asset="MNQ SEP25",
            direction="BUY",
            stop_loss_points=-50,
            take_profit_points=100
        )
        print("✅ Orden exitosa con MNQ")
    except Exception as e:
        print(f"❌ Error con MNQ: {e}")
    print()
    
    # 5. Probar orden con instrumento inactivo
    print("5. Probando orden con instrumento inactivo (YM):")
    try:
        order2 = oif_operator.place_market_order_with_sl_tp_points(
            asset="YM DEC25",
            direction="BUY",
            stop_loss_points=-50,
            take_profit_points=100
        )
        print("✅ Orden exitosa con YM (aunque está inactivo)")
    except Exception as e:
        print(f"❌ Error con YM: {e}")
    print()
    
    print("=== Fin de la prueba ===")
    print("\nNotas:")
    print("- Los instrumentos inactivos muestran advertencia pero permiten órdenes")
    print("- Para desactivar completamente, modifica la lógica en el código")
    print("- Configuración actual: MNQ=activo, ES=activo, YM=inactivo")

if __name__ == "__main__":
    main()
