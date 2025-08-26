#!/usr/bin/env python3
"""
Sistema de comunicación bidireccional entre NinjaTrader 8 y Python
- NT8 → Python: Datos de precios
- Python → NT8: Señales y órdenes
"""

import json
import time
import pika
import os
import threading
from datetime import datetime

class NT8PythonBridge:
    def __init__(self, rabbitmq_host='localhost', rabbitmq_port=5672):
        self.rabbitmq_host = rabbitmq_host
        self.rabbitmq_port = rabbitmq_port
        self.connection = None
        self.channel = None
        self.nt8_data_file = "C:\\temp\\nt8_data.txt"
        self.nt8_orders_file = "C:\\temp\\nt8_orders.txt"
        self.last_position = 0
        self.is_running = False
        
        # Conectar a RabbitMQ
        self.connect_to_rabbitmq()
        
    def connect_to_rabbitmq(self):
        """Conectar a RabbitMQ"""
        try:
            self.connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=self.rabbitmq_host, port=self.rabbitmq_port)
            )
            self.channel = self.connection.channel()
            
            # Exchange para datos de NT8
            self.channel.exchange_declare(exchange='nt8_prices', exchange_type='fanout')
            
            # Exchange para señales a NT8
            self.channel.exchange_declare(exchange='python_signals', exchange_type='fanout')
            
            # Cola para recibir señales
            result = self.channel.queue_declare(queue='', exclusive=True)
            queue_name = result.method.queue
            self.channel.queue_bind(exchange='python_signals', queue=queue_name)
            
            print(f"✅ Conectado a RabbitMQ en {self.rabbitmq_host}:{self.rabbitmq_port}")
            return True
        except Exception as e:
            print(f"❌ Error conectando a RabbitMQ: {e}")
            return False
            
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
                print(f"📊 Datos enviados: {data['Symbol']} - {data['Close']}")
            else:
                print("🔄 Reconectando a RabbitMQ...")
                self.connect_to_rabbitmq()
        except Exception as e:
            print(f"❌ Error enviando a RabbitMQ: {e}")
                
    def process_nt8_data(self):
        """Procesar nuevos datos de NT8"""
        try:
            if not os.path.exists(self.nt8_data_file):
                return
                
            with open(self.nt8_data_file, 'r') as f:
                f.seek(self.last_position)
                new_lines = f.readlines()
                self.last_position = f.tell()
                
            for line in new_lines:
                line = line.strip()
                if line:
                    try:
                        data = json.loads(line)
                        self.send_to_rabbitmq(data)
                        self.process_price_data(data)  # Procesar datos
                    except json.JSONDecodeError as e:
                        print(f"❌ Error parseando JSON: {e}")
                        
        except Exception as e:
            print(f"❌ Error procesando datos: {e}")
            
    def process_price_data(self, data):
        """Procesar datos de precios y generar señales"""
        try:
            symbol = data['Symbol']
            close_price = float(data['Close'])
            
            # Ejemplo: Estrategia simple
            # Si el precio sube más de 1%, enviar señal de compra
            # Si baja más de 1%, enviar señal de venta
            
            # Aquí puedes implementar tu lógica de trading
            signal = self.generate_signal(data)
            
            if signal:
                self.send_signal_to_nt8(signal)
                
        except Exception as e:
            print(f"❌ Error procesando precio: {e}")
            
    def generate_signal(self, data):
        """Generar señal basada en datos de precio"""
        try:
            symbol = data['Symbol']
            close_price = float(data['Close'])
            
            # Ejemplo de estrategia simple
            # En la práctica, aquí implementarías tu lógica de trading
            
            # Simular señal cada 10 barras
            if int(time.time()) % 10 == 0:
                return {
                    "type": "SIGNAL",
                    "symbol": symbol,
                    "action": "BUY",  # o "SELL"
                    "price": close_price,
                    "volume": 0.01,
                    "timestamp": datetime.now().isoformat(),
                    "reason": "Estrategia automática"
                }
            
            return None
            
        except Exception as e:
            print(f"❌ Error generando señal: {e}")
            return None
            
    def send_signal_to_nt8(self, signal):
        """Enviar señal a NT8"""
        try:
            # Escribir en archivo que NT8 puede leer
            signal_line = json.dumps(signal) + "\n"
            
            with open(self.nt8_orders_file, 'a') as f:
                f.write(signal_line)
                
            print(f"📈 Señal enviada a NT8: {signal['action']} {signal['symbol']}")
            
        except Exception as e:
            print(f"❌ Error enviando señal a NT8: {e}")
            
    def receive_signals(self, ch, method, properties, body):
        """Recibir señales de otros sistemas"""
        try:
            signal = json.loads(body.decode())
            print(f"📡 Señal recibida: {signal}")
            
            # Procesar señal
            self.process_external_signal(signal)
            
        except Exception as e:
            print(f"❌ Error procesando señal: {e}")
            
    def process_external_signal(self, signal):
        """Procesar señal externa"""
        try:
            # Aquí puedes implementar lógica para procesar señales externas
            print(f"🔄 Procesando señal externa: {signal}")
            
            # Enviar a NT8 si es necesario
            self.send_signal_to_nt8(signal)
            
        except Exception as e:
            print(f"❌ Error procesando señal externa: {e}")
            
    def start_monitoring(self):
        """Iniciar monitoreo"""
        print(f"📁 Monitoreando archivo: {self.nt8_data_file}")
        print(f"📁 Archivo de órdenes: {self.nt8_orders_file}")
        print("🔄 Presiona Ctrl+C para detener")
        
        self.is_running = True
        
        # Configurar consumidor de señales
        self.channel.basic_consume(
            queue='', 
            on_message_callback=self.receive_signals, 
            auto_ack=True
        )
        
        # Iniciar thread para consumir mensajes
        consumer_thread = threading.Thread(target=self.channel.start_consuming)
        consumer_thread.daemon = True
        consumer_thread.start()
        
        try:
            while self.is_running:
                self.process_nt8_data()
                time.sleep(0.1)  # Revisar cada 100ms
        except KeyboardInterrupt:
            print("\n🛑 Deteniendo monitoreo...")
        finally:
            self.is_running = False
            if self.connection:
                self.connection.close()

def main():
    print("=" * 50)
    print("    NT8 ↔ PYTHON BRIDGE")
    print("=" * 50)
    print()
    
    # Configuración
    rabbitmq_host = input("Host de RabbitMQ (default: localhost): ").strip() or "localhost"
    rabbitmq_port = input("Puerto de RabbitMQ (default: 5672): ").strip() or "5672"
    
    try:
        rabbitmq_port = int(rabbitmq_port)
    except ValueError:
        rabbitmq_port = 5672
    
    # Crear bridge
    bridge = NT8PythonBridge(rabbitmq_host, rabbitmq_port)
    
    # Crear carpeta temp si no existe
    if not os.path.exists("C:\\temp"):
        os.makedirs("C:\\temp")
    
    print()
    print("🚀 Iniciando bridge...")
    bridge.start_monitoring()

if __name__ == "__main__":
    main()
