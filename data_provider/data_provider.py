# import MetaTrader5 as mt5
import pandas as pd
from  typing import Dict
from datetime import datetime
from events.events import DataEvent
from queue import Queue
from trading_platform.ports.trading_platform_constants import *
from trading_platform.trading_platform import TradingPlatform

class DataProvider():
    def __init__(self, events_queue:Queue, symbol_list:list, 
                 timeframe:str,
                 trading_platform:TradingPlatform) -> None:
        
        self.events_queue = events_queue
        self.symbols:list = symbol_list
        self.timeframe :str= timeframe
        self.TRADING_PLATFORM = trading_platform
        #dictionary to save the last datetime from the last candle for every symbol.
        self.last_bar_datetime : Dict [str,datetime] = {symbol:datetime.min for symbol in self.symbols}
        
            
    # def _map_timeframe(self,timeframe:str)->int:
    #     timeframe_mapping = {
    #         '1min': TIMEFRAME_M1,
    #         '2min': TIMEFRAME_M2,                        
    #         '3min': TIMEFRAME_M3,                        
    #         '4min': TIMEFRAME_M4,                        
    #         '5min': TIMEFRAME_M5,                        
    #         '6min': TIMEFRAME_M6,                        
    #         '10min': TIMEFRAME_M10,                       
    #         '12min': TIMEFRAME_M12,
    #         '15min': TIMEFRAME_M15,
    #         '20min': TIMEFRAME_M20,                       
    #         '30min': TIMEFRAME_M30,                       
    #         '1h': TIMEFRAME_H1,                          
    #         '2h': TIMEFRAME_H2,                          
    #         '3h': TIMEFRAME_H3,                          
    #         '4h': TIMEFRAME_H4,                          
    #         '6h': TIMEFRAME_H6,                          
    #         '8h': TIMEFRAME_H8,                          
    #         '12h': TIMEFRAME_H12,
    #         '1d': TIMEFRAME_D1,                       
    #         '1w': TIMEFRAME_W1,                       
    #         '1M': TIMEFRAME_MN1,                       
    #         }   
        
    #     if not (tf := timeframe_mapping.get(timeframe))==None:
    #         return tf 
    #     else:
    #         raise Exception("Timeframe not valid")
        
    def get_latest_closed_bar(self,symbol: str,timeframe : str)->pd.Series:
        """Return last candle data from trading platform.

        Args:
            symbol (str): symbol used in trading platform
            timeframe (str): time from dictionary
                                   
        Returns:
            _type_: DataFrame with the last candle closed 
        """
        
        return self.TRADING_PLATFORM.get_latest_closed_bar(symbol,timeframe)
    
    
    def get_lastest_close_bars(self,symbol:'str',timeframe:'str',num_bars:int=1)->pd.DataFrame:
        """Return last N candles data from mt5.

        Args:
            symbol (str): symbol used in mt5
            timeframe (str): time from dictionary
                    
        Returns:
            _type_: 
            DataFrame with the last candle closed  
        """
        
        return self.TRADING_PLATFORM.get_lastest_close_bars(symbol,timeframe,num_bars)
        
        
    def get_latest_tick(self, symbol:str)->dict:
       return self.TRADING_PLATFORM.get_latest_tick(symbol)
   
    def get_symbol_info(self, symbol:str)->dict:
        return self.TRADING_PLATFORM.get_symbol_info(symbol)
               
        
    def check_for_new_data(self)->None:
        self.TRADING_PLATFORM.check_for_new_data(self.timeframe)
        
                


            
            
            
            
    


