#!/usr/bin/env python3
"""
Script para obtener el precio actual del mercado desde NinjaTrader 8
Usa el sistema de datos en tiempo real para obtener precios actuales
"""

import json
import time
import os
from datetime import datetime, timedelta
import sys

class MarketPriceReader:
    def __init__(self, file_path="C:\\temp\\nt8_data.txt"):
        self.file_path = file_path
        self.last_position = 0
        
        # Mapeo de símbolos NT8 a símbolos estándar
        self.symbol_mapping = {
            "MNQ SEP25": "NAS100",
            "ES SEP25": "SPX500", 
            "YM SEP25": "US30"
        }
        
    def fix_json_format(self, line):
        """Corrige el formato JSON de NT8 (cambia comas por puntos en decimales)"""
        try:
            import re
            pattern = r'(\d+),(\d+)'
            
            def replace_decimal(match):
                return f"{match.group(1)}.{match.group(2)}"
            
            fixed_line = re.sub(pattern, replace_decimal, line)
            return fixed_line
        except Exception as e:
            print(f"Error corrigiendo formato JSON: {e}")
            return line
    
    def parse_nt8_data(self, line):
        """Parsea una línea de datos de NT8"""
        try:
            # Corregir formato JSON
            fixed_line = self.fix_json_format(line)
            
            # Parsear JSON
            data = json.loads(fixed_line)
            
            # Extraer información
            symbol = data.get('symbol', '')
            datetime_str = data.get('datetime', '')
            close_price = float(data.get('close', 0))
            
            # Convertir datetime string a objeto datetime
            dt = datetime.strptime(datetime_str, '%Y-%m-%d %H:%M:%S')
            
            # Mapear símbolo NT8 a símbolo estándar
            mapped_symbol = self.symbol_mapping.get(symbol, symbol)
            
            return {
                'symbol': mapped_symbol,
                'datetime': dt,
                'close': close_price,
                'timestamp': dt.timestamp()
            }
            
        except json.JSONDecodeError as e:
            print(f"Error decodificando JSON: {e}")
            return None
        except Exception as e:
            print(f"Error procesando línea: {e}")
            return None
    
    def get_latest_price(self, symbol, max_age_seconds=30):
        """Obtiene el precio más reciente para un símbolo específico"""
        try:
            if not os.path.exists(self.file_path):
                print(f"Archivo no encontrado: {self.file_path}")
                return None
            
            with open(self.file_path, 'r') as file:
                # Leer todas las líneas
                lines = file.readlines()
                
                if not lines:
                    return None
                
                # Buscar la línea más reciente para el símbolo
                latest_data = None
                latest_time = None
                
                for line in lines:
                    if line.strip():
                        parsed_data = self.parse_nt8_data(line.strip())
                        if parsed_data and parsed_data['symbol'] == symbol:
                            if latest_time is None or parsed_data['timestamp'] > latest_time:
                                latest_data = parsed_data
                                latest_time = parsed_data['timestamp']
                
                if latest_data is None:
                    return None
                
                # Verificar que el dato no sea muy antiguo
                current_time = time.time()
                if current_time - latest_time > max_age_seconds:
                    print(f"⚠ ADVERTENCIA: El precio más reciente para {symbol} es de hace {current_time - latest_time:.1f} segundos")
                    return None
                
                return latest_data['close']
                
        except Exception as e:
            print(f"Error obteniendo precio: {e}")
            return None
    
    def get_all_current_prices(self, max_age_seconds=30):
        """Obtiene los precios actuales de todos los símbolos disponibles"""
        try:
            if not os.path.exists(self.file_path):
                print(f"Archivo no encontrado: {self.file_path}")
                return {}
            
            with open(self.file_path, 'r') as file:
                lines = file.readlines()
                
                if not lines:
                    return {}
                
                # Agrupar por símbolo y encontrar el más reciente
                symbol_data = {}
                
                for line in lines:
                    if line.strip():
                        parsed_data = self.parse_nt8_data(line.strip())
                        if parsed_data:
                            symbol = parsed_data['symbol']
                            if symbol not in symbol_data or parsed_data['timestamp'] > symbol_data[symbol]['timestamp']:
                                symbol_data[symbol] = parsed_data
                
                # Filtrar por edad y retornar precios
                current_time = time.time()
                current_prices = {}
                
                for symbol, data in symbol_data.items():
                    if current_time - data['timestamp'] <= max_age_seconds:
                        current_prices[symbol] = data['close']
                    else:
                        print(f"⚠ ADVERTENCIA: Precio para {symbol} es de hace {current_time - data['timestamp']:.1f} segundos")
                
                return current_prices
                
        except Exception as e:
            print(f"Error obteniendo precios: {e}")
            return {}
    
    def wait_for_price(self, symbol, timeout_seconds=60, check_interval=1):
        """Espera hasta que haya un precio disponible para el símbolo"""
        print(f"Esperando precio para {symbol}...")
        start_time = time.time()
        
        while time.time() - start_time < timeout_seconds:
            price = self.get_latest_price(symbol, max_age_seconds=10)
            if price is not None:
                print(f"✅ Precio obtenido para {symbol}: {price}")
                return price
            
            print(f"⏳ Esperando... ({time.time() - start_time:.1f}s)")
            time.sleep(check_interval)
        
        print(f"❌ Timeout: No se pudo obtener precio para {symbol} en {timeout_seconds} segundos")
        return None

def main():
    """Función principal para probar el lector de precios"""
    print("=== Lector de Precios de Mercado ===")
    
    reader = MarketPriceReader()
    
    # Verificar que el archivo existe
    if not os.path.exists(reader.file_path):
        print(f"❌ ERROR: No se encuentra el archivo de datos: {reader.file_path}")
        print("   Asegúrate de que:")
        print("   1. El indicador de NT8 esté activo")
        print("   2. El archivo C:\\temp\\nt8_data.txt exista")
        print("   3. NinjaTrader 8 esté ejecutándose")
        return
    
    print(f"✅ Archivo de datos encontrado: {reader.file_path}")
    
    # Obtener todos los precios actuales
    print("\n📊 Obteniendo precios actuales...")
    current_prices = reader.get_all_current_prices()
    
    if current_prices:
        print("\n💰 Precios actuales del mercado:")
        for symbol, price in current_prices.items():
            print(f"   {symbol}: {price}")
    else:
        print("❌ No se encontraron precios recientes")
        print("   Verifica que el indicador de NT8 esté enviando datos")
    
    # Probar obtener precio específico
    print("\n🔍 Probando obtención de precio específico...")
    test_symbol = "NAS100"  # MNQ SEP25
    price = reader.get_latest_price(test_symbol)
    
    if price is not None:
        print(f"✅ Precio para {test_symbol}: {price}")
    else:
        print(f"❌ No se pudo obtener precio para {test_symbol}")
    
    # Mostrar cómo usar en el sistema de órdenes
    print("\n📝 Ejemplo de uso en el sistema de órdenes:")
    print("""
# En tu script de órdenes:
from get_current_price import MarketPriceReader

# Crear lector de precios
price_reader = MarketPriceReader()

# Obtener precio actual
current_price = price_reader.get_latest_price("NAS100")  # Para MNQ SEP25

if current_price is not None:
    # Usar el precio real en lugar del fijo
    order = oif_operator.place_market_order_with_sl_tp_points(
        asset="MNQ SEP25",
        direction="SELL",
        entry_price=current_price,  # ✅ Precio real del mercado
        stop_loss_points=100,
        take_profit_points=-200
    )
else:
    print("❌ No se pudo obtener precio actual")
    """)

if __name__ == "__main__":
    main()
