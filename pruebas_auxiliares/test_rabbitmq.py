#!/usr/bin/env python3
"""
Test script for RabbitMQ integration with NT8
This script tests the RabbitMQ connection and data reception
"""

import pika
import json
import time
from datetime import datetime

def test_rabbitmq_connection():
    """Test basic RabbitMQ connection"""
    try:
        # Create connection
        credentials = pika.PlainCredentials('guest', 'guest')
        parameters = pika.ConnectionParameters(
            host='localhost',
            port=5672,
            credentials=credentials
        )
        
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        
        # Declare exchange
        channel.exchange_declare(
            exchange='nt8_prices',
            exchange_type='fanout',
            durable=True
        )
        
        # Declare queue
        result = channel.queue_declare(
            queue='test_queue',
            durable=True
        )
        queue_name = result.method.queue
        
        # Bind queue to exchange
        channel.queue_bind(
            exchange='nt8_prices',
            queue=queue_name
        )
        
        print("✅ RabbitMQ connection successful!")
        print(f"Exchange: nt8_prices")
        print(f"Queue: {queue_name}")
        
        # Test message processing
        def callback(ch, method, properties, body):
            try:
                message = body.decode('utf-8')
                print(f"📨 Received message: {message}")
                
                # Try to parse as JSON
                try:
                    data = json.loads(message)
                    print(f"📊 Parsed JSON data: {json.dumps(data, indent=2)}")
                except json.JSONDecodeError:
                    print(f"📈 Simple price data: {message}")
                    
            except Exception as e:
                print(f"❌ Error processing message: {e}")
        
        # Set up consumer
        channel.basic_consume(
            queue=queue_name,
            on_message_callback=callback,
            auto_ack=True
        )
        
        print("🎧 Listening for messages from NT8...")
        print("Press Ctrl+C to stop")
        
        # Start consuming
        channel.start_consuming()
        
    except pika.exceptions.AMQPConnectionError as e:
        print(f"❌ RabbitMQ connection failed: {e}")
        print("Make sure RabbitMQ server is running on localhost:5672")
    except Exception as e:
        print(f"❌ Error: {e}")

def send_test_message():
    """Send a test message to RabbitMQ"""
    try:
        # Create connection
        credentials = pika.PlainCredentials('guest', 'guest')
        parameters = pika.ConnectionParameters(
            host='localhost',
            port=5672,
            credentials=credentials
        )
        
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        
        # Declare exchange
        channel.exchange_declare(
            exchange='nt8_prices',
            exchange_type='fanout',
            durable=True
        )
        
        # Create test message
        test_data = {
            'symbol': 'ETHUSD',
            'timeframe': '1min',
            'datetime': datetime.now().isoformat(),
            'open': 4500.0,
            'high': 4510.0,
            'low': 4490.0,
            'close': 4505.0,
            'volume': 100.0,
            'price': 4505.0
        }
        
        message = json.dumps(test_data)
        body = message.encode('utf-8')
        
        # Publish message
        channel.basic_publish(
            exchange='nt8_prices',
            routing_key='',
            body=body
        )
        
        print(f"📤 Sent test message: {message}")
        connection.close()
        
    except Exception as e:
        print(f"❌ Error sending test message: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "send":
        send_test_message()
    else:
        test_rabbitmq_connection()
