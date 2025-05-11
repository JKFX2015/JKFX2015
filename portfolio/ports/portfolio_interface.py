
import polars as pl
from abc import ABC, abstractmethod


class IPortfolio(ABC):
    
    @abstractmethod
    def get_open_positions(self)->tuple:
        ...
    
    @abstractmethod
    def get_strategy_open_positions(self )->tuple:
        ...
    
    @abstractmethod
    def get_number_of_open_positions_by_symbol(self,symbol: str) -> dict[str,int]:
        ...
    
    @abstractmethod
    def get_number_of_strategy_open_positions_by_symbol(self,symbol: str)->dict[str,int]:
        ...
          

