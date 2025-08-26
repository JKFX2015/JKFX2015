#!/usr/bin/env python3
"""
Script de prueba para verificar que el FileReaderDataProvider funciona correctamente
"""

import sys
import os
import time
from queue import Queue

# Agregar el directorio actual al path para importar los módulos
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_provider.ports.data_provider_props import FileReaderDataProviderProps
from data_provider.providers.data_provider_file_reader import FileReaderDataProvider

def test_file_reader():
    """Prueba el FileReaderDataProvider"""
    
    print("=== Prueba del FileReaderDataProvider ===")
    
    # Configurar el proveedor de datos
    props = FileReaderDataProviderProps(
        symbols=["MNQ SEP25"],
        timeframes=["1min"],
        file_path="C:\\temp\\nt8_data.txt"
    )
    
    # Crear cola de eventos
    event_queue = Queue()
    
    # Crear el proveedor de datos
    data_provider = FileReaderDataProvider(props, event_queue)
    
    print(f"Archivo de datos: {props.file_path}")
    print(f"Símbolos: {props.symbols}")
    print(f"Timeframes: {props.timeframes}")
    
    # Verificar que el archivo existe
    if not os.path.exists(props.file_path):
        print(f"ERROR: El archivo {props.file_path} no existe")
        return
    
    # Obtener información del archivo
    file_size = os.path.getsize(props.file_path)
    print(f"Tamaño del archivo: {file_size} bytes")
    
    # Probar lectura de datos históricos
    print("\n=== Probando lectura de datos históricos ===")
    historical_data = data_provider.get_historical_data("NAS100", "1min")
    print(f"Datos históricos encontrados: {len(historical_data)} registros")
    
    if historical_data:
        print("Últimos 3 registros:")
        for i, data in enumerate(historical_data[-3:]):
            print(f"  {i+1}. {data}")
    
    # Probar lectura de última barra
    print("\n=== Probando lectura de última barra ===")
    latest_bar = data_provider.get_latest_closed_bar("NAS100", "1min")
    if not latest_bar.is_empty():
        print(f"Última barra: {latest_bar}")
    else:
        print("No se encontraron barras")
    
    # Probar lectura de último tick
    print("\n=== Probando lectura de último tick ===")
    latest_tick = data_provider.get_latest_tick("NAS100")
    if latest_tick:
        print(f"Último tick: {latest_tick}")
    else:
        print("No se encontraron ticks")
    
    # Probar verificación de nuevos datos
    print("\n=== Probando verificación de nuevos datos ===")
    print("Verificando nuevos datos...")
    data_provider.check_for_new_data()
    
    # Verificar eventos en la cola
    events_in_queue = event_queue.qsize()
    print(f"Eventos en cola: {events_in_queue}")
    
    if events_in_queue > 0:
        print("Procesando eventos...")
        for i in range(min(events_in_queue, 3)):  # Solo mostrar los primeros 3
            event = event_queue.get()
            print(f"  Evento {i+1}: {event.event_type} - {event.symbol}")
    
    print("\n=== Prueba completada ===")

if __name__ == "__main__":
    test_file_reader()
