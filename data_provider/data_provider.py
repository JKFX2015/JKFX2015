import queue
import polars as pl


from data_provider.ports.data_provider_interface import IDataProvider
from data_provider.ports.data_provider_props import BaseDataProviderProps, MT5DataProviderProps,MTCSVDataProviderProps   
from data_provider.providers.data_provider_mt_csv import DataProviderMTCSV
from data_provider.providers.data_provider_mt5 import DataProviderMT5


class DataProvider(IDataProvider):
    def __init__(self, events_queue:queue.Queue,props: BaseDataProviderProps):
        self.events_queue = events_queue
        self.props = props
        self.DATA_PROVIDER=self._get_data_provider_type(props)  
        
    def _get_data_provider_type(self,props:BaseDataProviderProps)->IDataProvider:
             
        #MetaTrader with version         
        if isinstance(props, MTCSVDataProviderProps):
            return DataProviderMTCSV(self.events_queue,props)
        
        #MetaTrader with version         
        elif isinstance(props,MT5DataProviderProps):
            return DataProviderMT5(self.events_queue,props)
        
        else:
            raise ValueError(f"Invalid data provider type: {type(props)}")
        
    def get_latest_closed_bar(self,symbol:str=None,timeframe : str="")->pl.Series:
        return self.DATA_PROVIDER.get_latest_closed_bar(symbol)


    def get_latest_closed_bars(self,symbol:str=None,timeframe : str="",num_bars:int=1)->pl.DataFrame:
        return self.DATA_PROVIDER.get_latest_closed_bars(symbol,timeframe=timeframe,num_bars=  num_bars)
    
    def get_latest_tick(self, symbol:str=None)->dict:
        return self.DATA_PROVIDER.get_latest_tick(symbol)

    def check_for_new_data(self)->None:
        return self.DATA_PROVIDER.check_for_new_data()
    
    def get_symbol_info(self, symbol:str)->dict:
        return self.DATA_PROVIDER.get_symbol_info(symbol)
    