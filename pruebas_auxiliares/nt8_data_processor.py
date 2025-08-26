#!/usr/bin/env python3
"""
Script para procesar datos de NinjaTrader 8 y enviarlos a RabbitMQ
Actúa como puente entre NT8 y RabbitMQ
"""

import json
import time
import pika
import os
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class NT8DataProcessor:
    def __init__(self, rabbitmq_host='localhost', rabbitmq_port=5672):
        self.rabbitmq_host = rabbitmq_host
        self.rabbitmq_port = rabbitmq_port
        self.connection = None
        self.channel = None
        self.data_file = "C:\\temp\\nt8_data.txt"
        self.last_position = 0
        
        # Conectar a RabbitMQ
        self.connect_to_rabbitmq()
        
    def connect_to_rabbitmq(self):
        """Conectar a RabbitMQ"""
        try:
            self.connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=self.rabbitmq_host, port=self.rabbitmq_port)
            )
            self.channel = self.connection.channel()
            self.channel.exchange_declare(exchange='nt8_prices', exchange_type='fanout')
            print(f"Conectado a RabbitMQ en {self.rabbitmq_host}:{self.rabbitmq_port}")
        except Exception as e:
            print(f"Error conectando a RabbitMQ: {e}")
            
    def send_to_rabbitmq(self, data):
        """Enviar datos a RabbitMQ"""
        try:
            if self.channel and self.channel.is_open:
                message = json.dumps(data, ensure_ascii=False)
                self.channel.basic_publish(
                    exchange='nt8_prices',
                    routing_key='',
                    body=message
                )
                print(f"Datos enviados a RabbitMQ: {data['Symbol']} - {data['Close']}")
            else:
                print("Reconectando a RabbitMQ...")
                self.connect_to_rabbitmq()
        except Exception as e:
            print(f"Error enviando a RabbitMQ: {e}")
            # Intentar reconectar
            try:
                self.connect_to_rabbitmq()
            except:
                pass
                
    def process_new_data(self):
        """Procesar nuevos datos del archivo"""
        try:
            if not os.path.exists(self.data_file):
                return
                
            with open(self.data_file, 'r') as f:
                f.seek(self.last_position)
                new_lines = f.readlines()
                self.last_position = f.tell()
                
            for line in new_lines:
                line = line.strip()
                if line:
                    try:
                        data = json.loads(line)
                        self.send_to_rabbitmq(data)
                    except json.JSONDecodeError as e:
                        print(f"Error parseando JSON: {e} - Linea: {line}")
                        
        except Exception as e:
            print(f"Error procesando datos: {e}")
            
    def start_monitoring(self):
        """Iniciar monitoreo del archivo"""
        print(f"Monitoreando archivo: {self.data_file}")
        print("Presiona Ctrl+C para detener")
        
        try:
            while True:
                self.process_new_data()
                time.sleep(0.1)  # Revisar cada 100ms
        except KeyboardInterrupt:
            print("\nDeteniendo monitoreo...")
        finally:
            if self.connection:
                self.connection.close()

class FileChangeHandler(FileSystemEventHandler):
    def __init__(self, processor):
        self.processor = processor
        
    def on_modified(self, event):
        if event.src_path == self.processor.data_file:
            self.processor.process_new_data()

def main():
    print("=== NT8 Data Processor ===")
    print("Procesador de datos de NinjaTrader 8 a RabbitMQ")
    print()
    
    # Configuración
    rabbitmq_host = input("Host de RabbitMQ (default: localhost): ").strip() or "localhost"
    rabbitmq_port = input("Puerto de RabbitMQ (default: 5672): ").strip() or "5672"
    
    try:
        rabbitmq_port = int(rabbitmq_port)
    except ValueError:
        rabbitmq_port = 5672
    
    # Crear procesador
    processor = NT8DataProcessor(rabbitmq_host, rabbitmq_port)
    
    # Opción 1: Monitoreo simple
    print("\nIniciando monitoreo simple...")
    processor.start_monitoring()
    
    # Opción 2: Monitoreo con watchdog (descomentar si quieres usar)
    # observer = Observer()
    # event_handler = FileChangeHandler(processor)
    # observer.schedule(event_handler, path=os.path.dirname(processor.data_file), recursive=False)
    # observer.start()
    # 
    # try:
    #     while True:
    #         time.sleep(1)
    # except KeyboardInterrupt:
    #     observer.stop()
    #     print("\nDeteniendo monitoreo...")
    # 
    # observer.join()

if __name__ == "__main__":
    main()
