#!/usr/bin/env python3
"""
Test OCO Simple - Verificación de órdenes OCO
=============================================

Script simple para probar que las órdenes OCO se envían correctamente.
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import time

def main():
    # Configurar Polars
    set_polars_config()
    
    # Crear instancia
    oif = NinjaOIFEnhanced()
    
    print("🚀 TEST OCO SIMPLE")
    print("=" * 40)
    
    # Verificar configuración
    print(f"OCO automático: {oif.auto_oco_enabled}")
    print(f"Delay: {oif.auto_oco_delay_ms}ms")
    print(f"ES activo: {oif.get_instrument_info('ES').get('active', False)}")
    
    # Probar orden con OCO automático
    print("\n📝 Enviando orden ES SEP25 con OCO automático...")
    
    try:
        order = oif.place_market_order_with_auto_oco(
            asset="ES SEP25",
            direction="BUY",
            entry_price=4500.0,
            stop_loss_points=-50,
            take_profit_points=100,
            oco_delay_ms=2
        )
        
        print("✅ Orden enviada:")
        print(order)
        
        # Verificar si se enviaron las órdenes OCO
        if "auto_oco_sent" in order.columns:
            auto_oco_sent = order["auto_oco_sent"][0]
            print(f"OCO automático enviado: {auto_oco_sent}")
            
            if auto_oco_sent:
                print("✅ ÉXITO: Las órdenes OCO se enviaron automáticamente")
            else:
                print("❌ PROBLEMA: Las órdenes OCO NO se enviaron automáticamente")
        else:
            print("❌ PROBLEMA: No se encontró la columna 'auto_oco_sent'")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Probar método manual para comparar
    print("\n📝 Probando método manual...")
    
    try:
        order_manual = oif.place_market_order_with_sl_tp_points(
            asset="ES SEP25",
            direction="BUY",
            entry_price=4500.0,
            stop_loss_points=-50,
            take_profit_points=100
        )
        
        print("✅ Orden manual enviada:")
        print(order_manual)
        
        # Enviar OCO manualmente
        order_id = order_manual["order_id"][0]
        print(f"Enviando OCO manual para orden: {order_id}")
        
        oco_manual = oif.place_oco_orders(
            asset="ES SEP25",
            direction="BUY",
            entry_price=4500.0,
            stop_loss_points=-50,
            take_profit_points=100,
            order_id=order_id
        )
        
        print("✅ OCO manual enviado:")
        print(oco_manual)
        
    except Exception as e:
        print(f"❌ Error en método manual: {e}")
    
    print("\n✅ Test completado")

if __name__ == "__main__":
    main()
