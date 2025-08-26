#!/usr/bin/env python3
"""
Script para leer datos de NinjaTrader 8 en tiempo real - VERSIÓN CONTINUA
Procesa y guarda los datos OHLCV (Open, High, Low, Close, Volume)
Versión optimizada para ejecución continua con rotación de archivos

IMPORTANTE: Este script lee datos al tick desde el archivo C:\temp\nt8_data.txt
y los agrega según la frecuencia seleccionada (15s, 30s, 1m).
El indicador de NT8 debe estar configurado para enviar datos al tick al archivo.
"""

import json
import time
import os
import csv
from datetime import datetime, timedelta
from queue import Queue
import sys
from enum import Enum
import glob

# Agregar el directorio actual al path para importar los módulos
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Comentar las importaciones que no se usan en este script
# from data_provider.ports.data_provider_props import FileReaderDataProviderProps
# from data_provider.providers.data_provider_file_reader import FileReaderDataProvider

class DataFrequency(Enum):
    """Frecuencias disponibles para la entrega de datos"""
    SECONDS_15 = "15s"
    SECONDS_30 = "30s"
    MINUTE_1 = "1m"

class NT8RealtimeReaderContinuous:
    def __init__(self, file_path="C:\\temp\\nt8_data.txt", output_dir="data_nt8", frequency=DataFrequency.SECONDS_15):
        self.file_path = file_path
        self.output_dir = output_dir
        self.frequency = frequency
        self.last_position = 0
        self.last_minute = None
        self.current_minute_data = {}
        self.processed_data = set()  # Para evitar duplicados
        self.data_window_minutes = 5  # Ventana de tiempo para mostrar datos
        
        # Variables para control de frecuencia
        self.last_delivery_time = None
        self.pending_data = {}  # Almacena datos pendientes por símbolo
        
        # Variables para gestión de archivos
        self.current_date = datetime.now().date()
        self.current_output_file = None
        self.max_processed_data_size = 10000  # Límite para limpiar memoria
        
        # Mapeo de símbolos NT8 a símbolos estándar
        self.symbol_mapping = {
            "MNQ SEP25": "NAS100",
            "ES SEP25": "SPX500", 
            "YM SEP25": "US30"
        }
        
        # Crear directorio de salida
        self.ensure_output_dir()
        
        # Inicializar archivo CSV
        self.init_csv_file()
        
    def ensure_output_dir(self):
        """Asegura que existe el directorio de salida"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            print(f"Directorio creado: {self.output_dir}")
    
    def get_current_output_file(self):
        """Obtiene el archivo de salida para la fecha actual"""
        current_date = datetime.now().date()
        
        # Si cambió la fecha, crear nuevo archivo
        if current_date != self.current_date:
            self.current_date = current_date
            self.processed_data.clear()  # Limpiar memoria al cambiar de día
            print(f"\n=== Nuevo día: {current_date} ===")
        
        filename = f"nt8_ohlcv_{current_date.strftime('%Y%m%d')}.csv"
        return os.path.join(self.output_dir, filename)
    
    def cleanup_old_files(self, days_to_keep=30):
        """Elimina archivos antiguos para ahorrar espacio"""
        try:
            cutoff_date = datetime.now().date() - timedelta(days=days_to_keep)
            pattern = os.path.join(self.output_dir, "nt8_ohlcv_*.csv")
            
            for file_path in glob.glob(pattern):
                try:
                    # Extraer fecha del nombre del archivo
                    filename = os.path.basename(file_path)
                    date_str = filename.replace("nt8_ohlcv_", "").replace(".csv", "")
                    file_date = datetime.strptime(date_str, "%Y%m%d").date()
                    
                    if file_date < cutoff_date:
                        os.remove(file_path)
                        print(f"Archivo eliminado: {filename}")
                except Exception as e:
                    print(f"Error procesando archivo {file_path}: {e}")
                    
        except Exception as e:
            print(f"Error en limpieza de archivos: {e}")
    
    def cleanup_memory(self):
        """Limpia la memoria si es necesario"""
        if len(self.processed_data) > self.max_processed_data_size:
            # Mantener solo los últimos 1000 registros
            processed_list = list(self.processed_data)
            self.processed_data = set(processed_list[-1000:])
            print(f"Memoria limpiada. Registros procesados: {len(self.processed_data)}")
        
    def get_frequency_seconds(self):
        """Obtiene el intervalo en segundos según la frecuencia seleccionada"""
        if self.frequency == DataFrequency.SECONDS_15:
            return 15
        elif self.frequency == DataFrequency.SECONDS_30:
            return 30
        elif self.frequency == DataFrequency.MINUTE_1:
            return 60
        else:
            return 15  # Default a 15 segundos
    
    def should_deliver_data(self):
        """Determina si es momento de entregar datos según la frecuencia"""
        now = datetime.now()
        if self.last_delivery_time is None:
            self.last_delivery_time = now
            return True
        
        interval_seconds = self.get_frequency_seconds()
        time_diff = (now - self.last_delivery_time).total_seconds()
        
        if time_diff >= interval_seconds:
            self.last_delivery_time = now
            return True
        
        return False
    
    def aggregate_data(self, new_data):
        """Agrega datos según la frecuencia seleccionada"""
        # Agregar datos pendientes
        for data in new_data:
            symbol = data['symbol']
            if symbol not in self.pending_data:
                self.pending_data[symbol] = []
            self.pending_data[symbol].append(data)
        
        # Si es momento de entregar, crear datos agregados
        if self.should_deliver_data() and self.pending_data:
            aggregated_data = []
            
            for symbol, data_list in self.pending_data.items():
                if data_list:
                    # Tomar el primer dato como base
                    base_data = data_list[0].copy()
                    
                    # Calcular OHLCV agregado
                    opens = [d['open'] for d in data_list]
                    highs = [d['high'] for d in data_list]
                    lows = [d['low'] for d in data_list]
                    closes = [d['close'] for d in data_list]
                    volumes = [d['volume'] for d in data_list]
                    
                    # Usar el último datetime
                    last_data = data_list[-1]
                    
                    aggregated_data.append({
                        'symbol': symbol,
                        'datetime': last_data['datetime'],
                        'open': opens[0],  # Primer open del período
                        'high': max(highs),
                        'low': min(lows),
                        'close': closes[-1],  # Último close del período
                        'volume': sum(volumes),
                        'timestamp': last_data['timestamp'],
                        'ticks_count': len(data_list)  # Número de ticks agregados
                    })
            
            # Limpiar datos pendientes
            self.pending_data = {}
            
            return aggregated_data
        
        return []  # No entregar datos aún
    
    def init_csv_file(self):
        """Inicializa el archivo CSV con los headers"""
        try:
            output_file = self.get_current_output_file()
            
            # Verificar si el archivo existe
            file_exists = os.path.exists(output_file)
            
            with open(output_file, 'a', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['timestamp', 'datetime', 'symbol', 'open', 'high', 'low', 'close', 'volume', 'frequency', 'ticks_count']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                # Escribir headers solo si el archivo no existe
                if not file_exists:
                    writer.writeheader()
                    print(f"Archivo CSV creado: {output_file}")
                else:
                    print(f"Archivo CSV existente: {output_file}")
                    
        except Exception as e:
            print(f"Error inicializando archivo CSV: {e}")
    
    def is_within_last_minutes(self, dt, minutes=5):
        """Verifica si la fecha está dentro de los últimos N minutos"""
        now = datetime.now()
        cutoff_time = now - timedelta(minutes=minutes)
        return dt >= cutoff_time
    
    def write_ohlcv_data(self, data):
        """Escribe los datos OHLCV al archivo CSV"""
        try:
            output_file = self.get_current_output_file()
            
            # Crear un identificador único para evitar duplicados
            ticks_info = f"_{data.get('ticks_count', 1)}ticks"
            data_id = f"{data['symbol']}_{data['datetime'].strftime('%Y%m%d_%H%M%S')}_{data['close']}{ticks_info}"
            
            if data_id in self.processed_data:
                return  # Ya procesado
            
            self.processed_data.add(data_id)
            
            with open(output_file, 'a', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['timestamp', 'datetime', 'symbol', 'open', 'high', 'low', 'close', 'volume', 'frequency', 'ticks_count']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writerow({
                    'timestamp': data['timestamp'],
                    'datetime': data['datetime'].strftime('%Y-%m-%d %H:%M:%S'),
                    'symbol': data['symbol'],
                    'open': data['open'],
                    'high': data['high'],
                    'low': data['low'],
                    'close': data['close'],
                    'volume': data['volume'],
                    'frequency': self.frequency.value,
                    'ticks_count': data.get('ticks_count', 1)
                })
                
        except Exception as e:
            print(f"Error escribiendo datos CSV: {e}")
        
    def fix_json_format(self, line):
        """Corrige el formato JSON de NT8 (cambia comas por puntos en decimales)"""
        try:
            # Reemplazar comas por puntos en números decimales
            # Buscar patrones como "open":23802,50 -> "open":23802.50
            import re
            
            # Patrón para encontrar números con comas decimales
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
            open_price = float(data.get('open', 0))
            high_price = float(data.get('high', 0))
            low_price = float(data.get('low', 0))
            close_price = float(data.get('close', 0))
            volume = int(data.get('volume', 0))
            
            # Convertir datetime string a objeto datetime
            dt = datetime.strptime(datetime_str, '%Y-%m-%d %H:%M:%S')
            
            # Mapear símbolo NT8 a símbolo estándar
            mapped_symbol = self.symbol_mapping.get(symbol, symbol)
            
            return {
                'symbol': mapped_symbol,
                'datetime': dt,
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': volume,
                'timestamp': dt.timestamp()
            }
            
        except json.JSONDecodeError as e:
            print(f"Error decodificando JSON: {e}")
            print(f"Línea problemática: {line}")
            return None
        except Exception as e:
            print(f"Error procesando línea: {e}")
            return None
    
    def is_current_minute(self, dt):
        """Verifica si la fecha pertenece al minuto actual"""
        now = datetime.now()
        return (dt.year == now.year and 
                dt.month == now.month and 
                dt.day == now.day and 
                dt.hour == now.hour and 
                dt.minute == now.minute)
    
    def read_new_data(self):
        """Lee nuevos datos del archivo"""
        try:
            if not os.path.exists(self.file_path):
                print(f"Archivo no encontrado: {self.file_path}")
                return []
            
            with open(self.file_path, 'r') as file:
                # Ir al final del archivo
                file.seek(0, 2)
                current_size = file.tell()
                
                # Si el archivo ha crecido, leer las nuevas líneas
                if current_size > self.last_position:
                    file.seek(self.last_position)
                    new_lines = file.readlines()
                    self.last_position = current_size
                    
                    new_data = []
                    for line in new_lines:
                        if line.strip():
                            parsed_data = self.parse_nt8_data(line.strip())
                            if parsed_data:
                                # Solo incluir datos de los últimos 5 minutos
                                if self.is_within_last_minutes(parsed_data['datetime'], self.data_window_minutes):
                                    new_data.append(parsed_data)
                    
                    return new_data
                else:
                    return []
                    
        except Exception as e:
            print(f"Error leyendo archivo: {e}")
            return []
    
    def process_data(self):
        """Procesa todos los datos nuevos y los guarda"""
        new_data = self.read_new_data()
        
        if not new_data:
            return
        
        # Agregar datos según la frecuencia seleccionada
        aggregated_data = self.aggregate_data(new_data)
        
        if not aggregated_data:
            return  # No es momento de entregar datos
        
        current_minute = datetime.now().minute
        
        # Si cambió el minuto, limpiar datos anteriores
        if self.last_minute != current_minute:
            self.current_minute_data = {}
            self.last_minute = current_minute
            print(f"\n=== Nuevo minuto: {datetime.now().strftime('%Y-%m-%d %H:%M')} ===")
        
        # Procesar todos los datos agregados
        for data in aggregated_data:
            symbol = data['symbol']
            
            # Escribir datos al CSV
            self.write_ohlcv_data(data)
            
            # Agrupar por símbolo para el minuto actual
            if self.is_current_minute(data['datetime']):
                if symbol not in self.current_minute_data:
                    self.current_minute_data[symbol] = []
                
                self.current_minute_data[symbol].append(data)
            
            # Mostrar información del tick/datos agregados
            ticks_count = data.get('ticks_count', 1)
            if ticks_count > 1:
                ticks_info = f" ({ticks_count} ticks agregados)"
            else:
                ticks_info = ""
            print(f"[{data['datetime'].strftime('%H:%M:%S')}] {symbol}: "
                  f"O:{data['open']:.2f} H:{data['high']:.2f} "
                  f"L:{data['low']:.2f} C:{data['close']:.2f} "
                  f"V:{data['volume']}{ticks_info} ✓")
        
        # Mostrar resumen del minuto actual
        if self.current_minute_data:
            print(f"\n--- Resumen del minuto actual ({datetime.now().strftime('%H:%M')}) ---")
            for symbol, ticks in self.current_minute_data.items():
                if ticks:
                    latest = ticks[-1]
                    ticks_count = latest.get('ticks_count', 1)
                    if ticks_count > 1:
                        ticks_info = f" ({ticks_count} ticks agregados)"
                    else:
                        ticks_info = ""
                    print(f"{symbol}: {len(ticks)} entregas, último precio: {latest['close']:.2f}{ticks_info}")
    
    def run_continuous(self):
        """Ejecuta el lector de forma continua"""
        frequency_desc = {
            DataFrequency.SECONDS_15: "cada 15 segundos",
            DataFrequency.SECONDS_30: "cada 30 segundos", 
            DataFrequency.MINUTE_1: "cada 1 minuto"
        }
        
        print(f"Iniciando NT8 Realtime Reader - MODO CONTINUO")
        print(f"Archivo de entrada: {self.file_path}")
        print(f"Directorio de salida: {self.output_dir}")
        print(f"Frecuencia de entrega: {frequency_desc[self.frequency]}")
        print(f"Mostrando solo los últimos {self.data_window_minutes} minutos de datos")
        print(f"Archivos se rotan diariamente")
        print(f"Archivos antiguos se eliminan después de 30 días")
        print(f"Presiona Ctrl+C para detener")
        print("=" * 60)
        
        start_time = datetime.now()
        last_cleanup = datetime.now()
        
        try:
            while True:
                self.process_data()
                
                # Limpiar memoria cada hora
                self.cleanup_memory()
                
                # Limpiar archivos antiguos una vez al día
                if (datetime.now() - last_cleanup).days >= 1:
                    self.cleanup_old_files()
                    last_cleanup = datetime.now()
                
                time.sleep(1)  # Esperar 1 segundo antes de la siguiente lectura
                
        except KeyboardInterrupt:
            print("\n\nDetenido por el usuario")
        
        print(f"\nSesión completada. Tiempo total: {datetime.now() - start_time}")
        print(f"Datos guardados en: {self.output_dir}")

def select_frequency():
    """Permite al usuario seleccionar la frecuencia de datos"""
    print("\n=== Selección de Frecuencia de Datos ===")
    print("1. Cada 15 segundos")
    print("2. Cada 30 segundos")
    print("3. Cada 1 minuto")
    
    while True:
        try:
            choice = input("\nSelecciona la frecuencia (1-3): ").strip()
            if choice == "1":
                return DataFrequency.SECONDS_15
            elif choice == "2":
                return DataFrequency.SECONDS_30
            elif choice == "3":
                return DataFrequency.MINUTE_1
            else:
                print("Opción inválida. Por favor selecciona 1, 2 o 3.")
        except KeyboardInterrupt:
            print("\n\nSaliendo...")
            sys.exit(0)

def main():
    """Función principal"""
    print("=== NT8 Realtime Reader - VERSIÓN CONTINUA ===")
    
    # Seleccionar frecuencia
    frequency = select_frequency()
    
    # Configurar el lector
    reader = NT8RealtimeReaderContinuous(frequency=frequency)
    
    # Ejecutar de forma continua
    reader.run_continuous()

if __name__ == "__main__":
    main()
