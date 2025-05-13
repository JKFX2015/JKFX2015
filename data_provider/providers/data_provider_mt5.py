from datetime import datetime
from enum import Enum
import queue
from typing import Dict
import polars as pl
from data_provider.ports.data_provider_interface import IDataProvider
from data_provider.ports.data_provider_props import BaseDataProviderProps
from events.events import DataEvent
import MetaTrader5 as mt5
import pandas as pd

class DataProviderMT5(IDataProvider):
    def __init__(self,events_queue:queue.Queue,
                 props: BaseDataProviderProps):
        
        self.events_queue = events_queue
        self.symbols:list = props.symbol_list
        self.timeframe :str= props.timeframe
        self.PLATFOMR :  props.platform

        #dictionary to save the last datetime from the last candle for every symbol.
        self.last_bar_datetime : Dict [str,datetime] = {symbol:datetime.min for symbol in self.symbols}
    
    def _map_timeframe(self,timeframe:str)->int:
        timeframe_mapping = {
            '1min': mt5.TIMEFRAME_M1,
            '2min': mt5.TIMEFRAME_M2,                        
            '3min': mt5.TIMEFRAME_M3,                        
            '4min': mt5.TIMEFRAME_M4,                        
            '5min': mt5.TIMEFRAME_M5,                        
            '6min': mt5.TIMEFRAME_M6,                        
            '10min': mt5.TIMEFRAME_M10,                       
            '12min': mt5.TIMEFRAME_M12,
            '15min': mt5.TIMEFRAME_M15,
            '20min': mt5.TIMEFRAME_M20,                       
            '30min': mt5.TIMEFRAME_M30,                       
            '1h': mt5.TIMEFRAME_H1,                          
            '2h': mt5.TIMEFRAME_H2,                          
            '3h': mt5.TIMEFRAME_H3,                          
            '4h': mt5.TIMEFRAME_H4,                          
            '6h': mt5.TIMEFRAME_H6,                          
            '8h': mt5.TIMEFRAME_H8,                          
            '12h': mt5.TIMEFRAME_H12,
            '1d': mt5.TIMEFRAME_D1,                       
            '1w': mt5.TIMEFRAME_W1,                       
            '1M': mt5.TIMEFRAME_MN1,                       
            }   
        
        if (tf:=timeframe_mapping.get(timeframe))!=None:
            return tf 
        else:
            raise Exception("Timeframe not valid")
        
    def get_latest_closed_bar(self,symbol: str, timeframe : str='1d')->pd.Series:
        """Return last candle data from mt5.

        Args:
            symbol (str): symbol used in mt5
            timeframe (str): time from dictionary
                    '1min': mt5.TIMEFRAME_M1,
                    '2min': mt5.TIMEFRAME_M2,                        
                    '3min': mt5.TIMEFRAME_M3,                        
                    '4min': mt5.TIMEFRAME_M4,                        
                    '5min': mt5.TIMEFRAME_M5,                        
                    '6min': mt5.TIMEFRAME_M6,                        
                    '10min': mt5.TIMEFRAME_M10,                       
                    '12min': mt5.TIMEFRAME_M12,
                    '15min': mt5.TIMEFRAME_M15,
                    '20min': mt5.TIMEFRAME_M20,                       
                    '30min': mt5.TIMEFRAME_M30,                       
                    '1h': mt5.TIMEFRAME_H1,                          
                    '2h': mt5.TIMEFRAME_H2,                          
                    '3h': mt5.TIMEFRAME_H3,                          
                    '4h': mt5.TIMEFRAME_H4,                          
                    '6h': mt5.TIMEFRAME_H6,                          
                    '8h': mt5.TIMEFRAME_H8,                          
                    '12h': mt5.TIMEFRAME_H12,
                    '1d': mt5.TIMEFRAME_D1,                       
                    '1w': mt5.TIMEFRAME_W1,                       
                    '1M': mt5.TIMEFRAME_MN1,                       
        Returns:
            _type_: DataFrame with the last candle closed 
        """
        tf=self._map_timeframe(timeframe)
        from_pos = 1 #last candle closed ; 0 last candle in formation
        count = 1
        bars=mt5.copy_rates_from_pos(symbol,tf,from_pos,count)
        try : 
            if bars is None:
                print(f"The symbol {symbol} doesn't have data" )
                return pd.Series()
            bars = pd.DataFrame(bars)
            #Convert time column to datetime
            bars['time']=pd.to_datetime(bars['time'],unit='s')
            bars.set_index('time',inplace=True)
            bars.rename(columns={'tick_volume':'tickvol','real_volume':'vol'},inplace=True)
            bars = bars[['open','high','low','close','tickvol','vol','spread']]
        
        
        except Exception as e:
            print(f"It doesn't recovery the data from the last candle for {symbol} {timeframe}. MT5 Error {mt5.last_error()}, exception {e}")    
        else: 
            if bars.empty :
                #If dataframe is empty
                return pd.Series()
            else:
                return bars.iloc[-1]
    
    def get_latest_closed_bars(self,symbol:'str',timeframe:'str',num_bars:int=1)->pd.DataFrame:
        """Return last N candles data from mt5.

        Args:
            symbol (str): symbol used in mt5
            timeframe (str): time from dictionary
                    '1min': mt5.TIMEFRAME_M1,
                    '2min': mt5.TIMEFRAME_M2,                        
                    '3min': mt5.TIMEFRAME_M3,                        
                    '4min': mt5.TIMEFRAME_M4,                        
                    '5min': mt5.TIMEFRAME_M5,                        
                    '6min': mt5.TIMEFRAME_M6,                        
                    '10min': mt5.TIMEFRAME_M10,                       
                    '12min': mt5.TIMEFRAME_M12,
                    '15min': mt5.TIMEFRAME_M15,
                    '20min': mt5.TIMEFRAME_M20,                       
                    '30min': mt5.TIMEFRAME_M30,                       
                    '1h': mt5.TIMEFRAME_H1,                          
                    '2h': mt5.TIMEFRAME_H2,                          
                    '3h': mt5.TIMEFRAME_H3,                          
                    '4h': mt5.TIMEFRAME_H4,                          
                    '6h': mt5.TIMEFRAME_H6,                          
                    '8h': mt5.TIMEFRAME_H8,                          
                    '12h': mt5.TIMEFRAME_H12,
                    '1d': mt5.TIMEFRAME_D1,                       
                    '1w': mt5.TIMEFRAME_W1,                       
                    '1M': mt5.TIMEFRAME_MN1,                       
        Returns:
            _type_: DataFrame with the last candle closed  
        """
        tf=self._map_timeframe(timeframe)
        
        from_pos = 1 #last candle closed ; 0 last candle in formation
        count = num_bars if num_bars>0 else 1
        bars=mt5.copy_rates_from_pos(symbol,tf,from_pos,count)
        try : 
            if bars is None:
                "if doen't have data return a dataframe empty"
                print(f"The symbol {symbol} doesn't have data" )
                return pd.DataFrae()
            
            bars = pd.DataFrame(bars)
            #Convert time column to datetime
            bars['time']=pd.to_datetime(bars['time'],unit='s')
            bars.set_index('time',inplace=True)
            bars.rename(columns={'tick_volume':'tickvol','real_volume':'vol'},inplace=True)
            bars = bars[['open','high','low','close','tickvol','vol','spread']]

        
        except Exception as e:
            print(f"It doesn't recovery the data from the last candle for {symbol} {timeframe}. MT5 Error {mt5.last_error()}, exception {e}")    
        else: 
            if bars.empty :
                #If dataframe is empty
                return pd.DataFrame()
            else:
                return bars

    def get_latest_tick(self, symbol:str)->dict:
        try:
            
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol. MT5 Error {mt5.last_error()}") 
                return {}
            
        except Exception as exp:
            
            print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol . MT5 Error {mt5.last_error()}, exception {exp}")
        else:
            return tick._asdict()
        
    def get_symbol_info(self, symbol:str)->dict:
        
        try:
            info = mt5.symbol_info(symbol)
            if info is None:
                print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol. MT5 Error {mt5.last_error()}") 
                return {}
            
        except Exception as exp:
            
            print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol . MT5 Error {mt5.last_error()}, exception {exp}")
        else:
            return info._asdict()
        
    def check_for_new_data(self)->None:
        
        #Check if there is new data for each symbol
        #If there is new data, we create a data event and add it to the event stack.
        
        for symbol in self.symbols:
            #we'll access to the last data available
            latest_bar= self.get_latest_closed_bar(symbol,timeframe=self.timeframe)
            if latest_bar is None:
                continue
            if not latest_bar.empty and latest_bar.name>self.last_bar_datetime[symbol]:
                self.last_bar_datetime[symbol]=latest_bar.name
                data_event  = DataEvent(symbol=symbol, data=latest_bar)
                # we have to add the event to the event stack
                self.events_queue.put(data_event)