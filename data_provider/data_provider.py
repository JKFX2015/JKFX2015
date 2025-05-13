import queue
import polars as pl


from data_provider.ports.data_provider_interface import IDataProvider
from data_provider.ports.data_provider_props import BaseDataProviderProps
from trading_platform.ports.trading_platform_interface import ITradingPlatform


class DataProvider(IDataProvider):
    def __init__(self,
                 
                 events_queue:queue.Queue,
                 platform:ITradingPlatform):

        self.events_queue = events_queue
        self.PLATFORM = platform
        self.symbols = self.PLATFORM.platform_props.symbols
        self.timeframes = self.PLATFORM.platform_props.timeframes

        
    def get_latest_closed_bar(self,symbol:str=None,timeframe:str=None)->pl.Series:
        return self.PLATFORM .get_latest_closed_bar(symbol,timeframe)


    def get_latest_closed_bars(self,symbol:str=None,num_bars:int=1,timeframe:str=None)->pl.DataFrame:
        return self.PLATFORM .get_latest_closed_bars(symbol,timeframe=timeframe,  num_bars=  num_bars)
    
    def get_latest_tick(self, symbol:str=None)->dict:
        return self.PLATFORM .get_latest_tick(symbol)

    def check_for_new_data(self)->None:
        return self.PLATFORM .check_for_new_data()
    
    def get_symbol_info(self, symbol:str)->dict:
        return self.PLATFORM .get_symbol_info(symbol)
    