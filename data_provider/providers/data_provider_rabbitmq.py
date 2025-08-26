import queue
import threading
import time
import json
from datetime import datetime
import polars as pl
from typing import Dict, Optional
import pika
from pika.exceptions import AMQPConnectionError

from data_provider.ports.data_provider_interface import IDataProvider
from data_provider.ports.data_provider_props import RabbitMQDataProviderProps
from events.events import DataEvent, EventType


class DataProviderRabbitMQ(IDataProvider):
    def __init__(self, events_queue: queue.Queue, props: RabbitMQDataProviderProps):
        self.events_queue = events_queue
        self.props = props
        self.symbols = props.symbols
        self.timeframes = props.timeframes
        
        # Store latest data for each symbol
        self.latest_data: Dict[str, Dict] = {}
        self.latest_ticks: Dict[str, Dict] = {}
        
        # RabbitMQ connection
        self.connection = None
        self.channel = None
        self.consumer_thread = None
        self.running = False
        
        # Initialize data storage
        for symbol in self.symbols:
            self.latest_data[symbol] = {
                'open': 0.0,
                'high': 0.0,
                'low': 0.0,
                'close': 0.0,
                'volume': 0.0,
                'datetime': datetime.now()
            }
            self.latest_ticks[symbol] = {
                'price': 0.0,
                'volume': 0.0,
                'datetime': datetime.now()
            }
        
        # Start RabbitMQ consumer
        self._start_rabbitmq_consumer()
    
    def _start_rabbitmq_consumer(self):
        """Start the RabbitMQ consumer in a separate thread"""
        self.consumer_thread = threading.Thread(target=self._rabbitmq_consumer, daemon=True)
        self.consumer_thread.start()
    
    def _rabbitmq_consumer(self):
        """RabbitMQ consumer that listens for price data from NT8"""
        while not self.running:
            try:
                # Create connection
                credentials = pika.PlainCredentials(self.props.username, self.props.password)
                parameters = pika.ConnectionParameters(
                    host=self.props.host,
                    port=self.props.port,
                    credentials=credentials
                )
                
                self.connection = pika.BlockingConnection(parameters)
                self.channel = self.connection.channel()
                
                # Declare exchange
                self.channel.exchange_declare(
                    exchange=self.props.exchange,
                    exchange_type='fanout',
                    durable=True
                )
                
                # Declare queue
                result = self.channel.queue_declare(
                    queue=self.props.queue_name,
                    durable=True
                )
                queue_name = result.method.queue
                
                # Bind queue to exchange
                self.channel.queue_bind(
                    exchange=self.props.exchange,
                    queue=queue_name
                )
                
                # Set up consumer
                self.channel.basic_consume(
                    queue=queue_name,
                    on_message_callback=self._process_message,
                    auto_ack=True
                )
                
                self.running = True
                print(f"RabbitMQ consumer started. Listening on exchange: {self.props.exchange}")
                
                # Start consuming
                self.channel.start_consuming()
                
            except AMQPConnectionError as e:
                print(f"RabbitMQ connection error: {e}")
                time.sleep(5)  # Wait before retrying
            except Exception as e:
                print(f"RabbitMQ consumer error: {e}")
                time.sleep(5)  # Wait before retrying
    
    def _process_message(self, ch, method, properties, body):
        """Process incoming RabbitMQ messages"""
        try:
            # Decode message
            message = body.decode('utf-8')
            
            try:
                # Try to parse as JSON first (structured data from NT8)
                data = json.loads(message)
                
                # Extract symbol from JSON data
                symbol = data.get('symbol', self.symbols[0] if self.symbols else "UNKNOWN")
                
                # Update latest tick data
                self.latest_ticks[symbol] = {
                    'price': data.get('close', data.get('price', 0.0)),
                    'volume': data.get('volume', 0.0),
                    'datetime': datetime.fromisoformat(data.get('datetime', datetime.now().isoformat()))
                }
                
                # Update latest bar data
                self.latest_data[symbol] = {
                    'open': data.get('open', 0.0),
                    'high': data.get('high', 0.0),
                    'low': data.get('low', 0.0),
                    'close': data.get('close', 0.0),
                    'volume': data.get('volume', 0.0),
                    'datetime': datetime.fromisoformat(data.get('datetime', datetime.now().isoformat()))
                }
                
                # Create and queue data event
                data_event = DataEvent(
                    event_type=EventType.DATA,
                    symbol=symbol,
                    price=data.get('close', data.get('price', 0.0)),
                    volume=data.get('volume', 0.0),
                    datetime=datetime.fromisoformat(data.get('datetime', datetime.now().isoformat()))
                )
                
                self.events_queue.put(data_event)
                
                print(f"Received JSON data for {symbol}: OHLC({data.get('open', 0.0):.2f}, {data.get('high', 0.0):.2f}, {data.get('low', 0.0):.2f}, {data.get('close', 0.0):.2f})")
                
            except json.JSONDecodeError:
                # Fallback to simple price format
                try:
                    price = float(message)
                    
                    # Use the first symbol as default
                    symbol = self.symbols[0] if self.symbols else "UNKNOWN"
                    
                    # Update latest tick data
                    self.latest_ticks[symbol] = {
                        'price': price,
                        'volume': 0.0,
                        'datetime': datetime.now()
                    }
                    
                    # Update latest bar data (assuming OHLC is the same for now)
                    self.latest_data[symbol] = {
                        'open': price,
                        'high': price,
                        'low': price,
                        'close': price,
                        'volume': 0.0,
                        'datetime': datetime.now()
                    }
                    
                    # Create and queue data event
                    data_event = DataEvent(
                        event_type=EventType.DATA,
                        symbol=symbol,
                        price=price,
                        volume=0.0,
                        datetime=datetime.now()
                    )
                    
                    self.events_queue.put(data_event)
                    
                    print(f"Received simple price data for {symbol}: {price}")
                    
                except ValueError:
                    print(f"Invalid price format: {message}")
                
        except Exception as e:
            print(f"Error processing RabbitMQ message: {e}")
    
    def get_latest_closed_bar(self, symbol: str = None, timeframe: str = "1min") -> pl.Series:
        """Get the latest closed bar for a symbol"""
        if symbol is None:
            symbol = self.symbols[0] if self.symbols else ""
        
        if symbol not in self.latest_data:
            raise Exception(f"Symbol {symbol} not found in data")
        
        data = self.latest_data[symbol]
        
        # Create Polars Series
        return pl.Series({
            'open': [data['open']],
            'high': [data['high']],
            'low': [data['low']],
            'close': [data['close']],
            'volume': [data['volume']],
            'datetime': [data['datetime']]
        })
    
    def get_latest_closed_bars(self, symbol: str = None, num_bars: int = 1, timeframe: str = "1min") -> pl.DataFrame:
        """Get the latest closed bars for a symbol"""
        if symbol is None:
            symbol = self.symbols[0] if self.symbols else ""
        
        if symbol not in self.latest_data:
            raise Exception(f"Symbol {symbol} not found in data")
        
        data = self.latest_data[symbol]
        
        # For now, return the same data repeated num_bars times
        # In a real implementation, you'd store historical data
        rows = []
        for i in range(num_bars):
            rows.append({
                'open': data['open'],
                'high': data['high'],
                'low': data['low'],
                'close': data['close'],
                'volume': data['volume'],
                'datetime': data['datetime']
            })
        
        return pl.DataFrame(rows)
    
    def get_latest_tick(self, symbol: str = None) -> dict:
        """Get the latest tick for a symbol"""
        if symbol is None:
            symbol = self.symbols[0] if self.symbols else ""
        
        if symbol not in self.latest_ticks:
            raise Exception(f"Symbol {symbol} not found in tick data")
        
        return self.latest_ticks[symbol]
    
    def check_for_new_data(self) -> None:
        """Check for new data (RabbitMQ handles this automatically)"""
        # RabbitMQ consumer runs in background, so this is a no-op
        pass
    
    def get_symbol_info(self, symbol: str) -> dict:
        """Get symbol information"""
        return {
            'symbol': symbol,
            'digits': 5,  # Default for forex
            'point': 0.00001,
            'trade_mode': 4,  # Default
            'start_time': 0,
            'expiration_time': 0,
            'trade_stops_level': 0,
            'trade_freeze_level': 0
        }
    
    def get_symbol_index(self, symbol: str) -> int:
        """Get symbol index in the symbols list"""
        if symbol in self.symbols:
            return self.symbols.index(symbol)
        else:
            raise Exception(f"Symbol {symbol} not found in the list of symbols")
    
    def __del__(self):
        """Cleanup RabbitMQ connection"""
        self.running = False
        if self.connection and not self.connection.is_closed:
            self.connection.close()
