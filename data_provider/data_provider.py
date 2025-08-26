import queue
import polars as pl


from data_provider.ports.data_provider_interface import IDataProvider
from data_provider.ports.data_provider_props import BaseDataProviderProps, MT5DataProviderProps, RabbitMQDataProviderProps, FileReaderDataProviderProps
from data_provider.providers.data_provider_mt5 import DataProviderMT5
from data_provider.providers.data_provider_rabbitmq import DataProviderRabbitMQ
from data_provider.providers.data_provider_file_reader import FileReaderDataProvider
from trading_platform.ports.trading_platform_interface import ITradingPlatform


class DataProvider(IDataProvider):
    def __init__(self,
                 props: BaseDataProviderProps,  
                 events_queue:queue.Queue):

        self.events_queue = events_queue
        self.symbols = props.symbols
        self.timeframes = props.timeframes
        self.props = props
        self.DATA_PROVIDER = self._get_data_provider()
        

    def _get_data_provider(self)->IDataProvider:
        if isinstance(self.props,MT5DataProviderProps):
            return DataProviderMT5(self.events_queue,self.props)
        elif isinstance(self.props,RabbitMQDataProviderProps):
            return DataProviderRabbitMQ(self.events_queue,self.props)
        elif isinstance(self.props,FileReaderDataProviderProps):
            return FileReaderDataProvider(self.props,self.events_queue)
        else : 
            raise Exception("ERROR :Data Provider, Data Provider unkown!!!!")
       
    
    def get_latest_closed_bar(self,symbol:str=None,timeframe:str=None)->pl.Series:
        return self.DATA_PROVIDER.get_latest_closed_bar(symbol,timeframe)


    def get_latest_closed_bars(self,symbol:str=None,num_bars:int=1,timeframe:str=None)->pl.DataFrame:
        return self.DATA_PROVIDER.get_latest_closed_bars(symbol,timeframe=timeframe,  num_bars=  num_bars)
    
    def get_latest_tick(self, symbol:str=None)->dict:
        return self.DATA_PROVIDER.get_latest_tick(symbol)

    def check_for_new_data(self)->None:
        return self.DATA_PROVIDER.check_for_new_data()
    
    def get_symbol_info(self, symbol:str)->dict:
        return self.DATA_PROVIDER.get_symbol_info(symbol)
    
    def get_symbol_index(self,symbol:str)->int:
        if symbol in self.symbols:
            return self.symbols.index(symbol)
        else:
            raise Exception(f"ERROR :Symbol {symbol} not found in the list of symbols")

