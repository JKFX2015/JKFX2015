#DataProviderInterface is a port that defines the contract for data providers.
#It is an output port for the data provider use case.

import polars as pl
from abc import ABC, abstractmethod


class IDataProvider(ABC):
    @abstractmethod
    def get_latest_closed_bar(self,symbol:str,timeframe : str="1min")->pl.Series:
        ...
    @abstractmethod
    def get_latest_closed_bars(self,symbol:str,timeframe : str="1min",num_bars:int=1)->pl.DataFrame:
        ...    
    @abstractmethod
    def get_latest_tick(self, symbol:str)->dict:
        ...
    @abstractmethod
    def check_for_new_data(self)->None:
        ...
        
    def get_symbol_info(self, symbol:str)->dict:      
        ...
    def get_symbol_index(self,symbol:str)->int:
        ...
     
     