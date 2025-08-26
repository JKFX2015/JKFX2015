import json
from datetime import datetime
from typing import Dict, List, Optional
import os
import polars as pl

from data_provider.ports.data_provider_interface import IDataProvider
from data_provider.ports.data_provider_props import FileReaderDataProviderProps
from events.events import DataEvent


class FileReaderDataProvider(IDataProvider):
    """
    Proveedor de datos que lee desde un archivo de texto generado por NinjaTrader 8
    """
    
    def __init__(self, props: FileReaderDataProviderProps, event_queue):
        self.props = props
        self.event_queue = event_queue
        self.last_position = 0
        self.symbols = props.symbols
        self.timeframes = props.timeframes
        self.file_path = props.file_path
        
        # Mapeo de símbolos NT8 a símbolos estándar
        self.symbol_mapping = {
            "MNQ SEP25": "NAS100",
            "ES SEP25": "SPX500",
            "YM SEP25": "US30"
        }
        
    def start(self):
        """Inicia la lectura del archivo"""
        print(f"FileReaderDataProvider iniciado - leyendo desde: {self.file_path}")
        
    def stop(self):
        """Detiene la lectura del archivo"""
        print("FileReaderDataProvider detenido")
                
    def _process_line(self, line: str):
        """Procesa una línea del archivo y genera eventos de tick"""
        try:
            data = json.loads(line)
            
            # Extraer información del JSON
            symbol = data.get('symbol', '')
            datetime_str = data.get('datetime', '')
            open_price = float(data.get('open', 0))
            high_price = float(data.get('high', 0))
            low_price = float(data.get('low', 0))
            close_price = float(data.get('close', 0))
            volume = int(data.get('volume', 0))
            
            # Convertir datetime string a timestamp
            dt = datetime.strptime(datetime_str, '%Y-%m-%d %H:%M:%S')
            timestamp = dt.timestamp()
            
            # Mapear símbolo NT8 a símbolo estándar
            mapped_symbol = self.symbol_mapping.get(symbol, symbol)
            
            # Crear serie de datos
            import pandas as pd
            data_series = pd.Series({
                'symbol': mapped_symbol,
                'timestamp': timestamp,
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': volume,
                'name': datetime_str
            })
            
            # Crear evento de datos
            data_event = DataEvent(
                symbol=mapped_symbol,
                data=data_series,
                timeframe="1min"
            )
            
            # Enviar evento a la cola
            self.event_queue.put(data_event)
            
        except json.JSONDecodeError as e:
            print(f"Error decodificando JSON: {e} - Línea: {line}")
        except Exception as e:
            print(f"Error procesando línea: {e} - Línea: {line}")
            
    def get_historical_data(self, symbol: str, timeframe: str, 
                          start_time: Optional[datetime] = None, 
                          end_time: Optional[datetime] = None) -> List[Dict]:
        """
        Obtiene datos históricos del archivo
        """
        historical_data = []
        
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r') as file:
                    for line in file:
                        if line.strip():
                            try:
                                data = json.loads(line.strip())
                                mapped_symbol = self.symbol_mapping.get(data.get('symbol', ''), data.get('symbol', ''))
                                
                                if mapped_symbol == symbol:
                                    dt = datetime.strptime(data.get('datetime', ''), '%Y-%m-%d %H:%M:%S')
                                    
                                    # Filtrar por fechas si se especifican
                                    if start_time and dt < start_time:
                                        continue
                                    if end_time and dt > end_time:
                                        continue
                                        
                                    historical_data.append({
                                        'symbol': mapped_symbol,
                                        'timestamp': dt.timestamp(),
                                        'open': float(data.get('open', 0)),
                                        'high': float(data.get('high', 0)),
                                        'low': float(data.get('low', 0)),
                                        'close': float(data.get('close', 0)),
                                        'volume': int(data.get('volume', 0)),
                                        'timeframe': timeframe
                                    })
                                    
                            except (json.JSONDecodeError, ValueError) as e:
                                continue
                                
        except Exception as e:
            print(f"Error obteniendo datos históricos: {e}")
            
        return historical_data
        
    def get_latest_closed_bar(self, symbol: str, timeframe: str = "1min") -> pl.Series:
        """Obtiene la última barra cerrada para un símbolo"""
        try:
            historical_data = self.get_historical_data(symbol, timeframe)
            if historical_data:
                latest_data = historical_data[-1]
                return pl.Series({
                    'symbol': latest_data['symbol'],
                    'timestamp': latest_data['timestamp'],
                    'open': latest_data['open'],
                    'high': latest_data['high'],
                    'low': latest_data['low'],
                    'close': latest_data['close'],
                    'volume': latest_data['volume'],
                    'timeframe': latest_data['timeframe']
                })
            else:
                return pl.Series()
        except Exception as e:
            print(f"Error obteniendo última barra cerrada: {e}")
            return pl.Series()
            
    def get_latest_closed_bars(self, symbol: str, timeframe: str = "1min", num_bars: int = 1) -> pl.DataFrame:
        """Obtiene las últimas barras cerradas para un símbolo"""
        try:
            historical_data = self.get_historical_data(symbol, timeframe)
            if historical_data:
                # Tomar las últimas num_bars barras
                latest_bars = historical_data[-num_bars:]
                return pl.DataFrame(latest_bars)
            else:
                return pl.DataFrame()
        except Exception as e:
            print(f"Error obteniendo últimas barras cerradas: {e}")
            return pl.DataFrame()
            
    def get_latest_tick(self, symbol: str) -> dict:
        """Obtiene el último tick para un símbolo"""
        try:
            bar = self.get_latest_closed_bar(symbol)
            if not bar.is_empty():
                return {
                    'symbol': bar['symbol'][0],
                    'timestamp': bar['timestamp'][0],
                    'open': bar['open'][0],
                    'high': bar['high'][0],
                    'low': bar['low'][0],
                    'close': bar['close'][0],
                    'volume': bar['volume'][0],
                    'timeframe': bar['timeframe'][0]
                }
            else:
                return {}
        except Exception as e:
            print(f"Error obteniendo último tick: {e}")
            return {}
            
    def check_for_new_data(self) -> None:
        """Verifica si hay nuevos datos disponibles"""
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r') as file:
                    # Ir al final del archivo
                    file.seek(0, 2)
                    current_size = file.tell()
                    
                    # Si el archivo ha crecido, leer las nuevas líneas
                    if current_size > self.last_position:
                        file.seek(self.last_position)
                        new_lines = file.readlines()
                        
                        for line in new_lines:
                            if line.strip():
                                self._process_line(line.strip())
                                
                        self.last_position = current_size
                        
        except Exception as e:
            print(f"Error en check_for_new_data: {e}")
        
    def get_symbol_info(self, symbol: str) -> dict:
        """Obtiene información del símbolo"""
        return {
            'symbol': symbol,
            'digits': 2,
            'point': 0.01,
            'trade_mode': 4,
            'start_time': 0,
            'expiration_time': 0,
            'trade_stops_level': 0,
            'trade_freeze_level': 0
        }
        
    def get_symbol_index(self, symbol: str) -> int:
        """Obtiene el índice del símbolo en la lista"""
        if symbol in self.symbols:
            return self.symbols.index(symbol)
        else:
            raise Exception(f"ERROR: Symbol {symbol} not found in the list of symbols")
