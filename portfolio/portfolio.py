import MetaTrader5 as mt5

from portfolio.portfolios.portfolio_csv import PortfolioCSV
from portfolio.portfolios.portfolio_mt5 import PortfolioMT5
from trading_platform.ports.trading_platform_interface import ITradingPlatform

from .ports.portfolio_properties import BasePortfolioProps, CSVPortfolioProps, MT5PortfolioProps
from .ports.portfolio_interface import IPortfolio

class Portfolio(IPortfolio):
    def __init__(self,platform:ITradingPlatform,magic_number:int):

        self.platform:ITradingPlatform = platform
        self.magic:int = magic_number
    

    def get_open_positions(self)->tuple:
    
        return self.platform.get_open_positions()
    
    def get_strategy_open_positions(self )->tuple:
        
        return self.platform.get_strategy_open_positions(self.magic)
    
    def get_number_of_open_positions_by_symbol(self,symbol: str) -> dict[str,int]:
        
                
        return self.platform.get_number_of_open_positions_by_symbol(symbol)
        
    def get_number_of_strategy_open_positions_by_symbol(self,symbol: str)->dict[str,int]:
        
        return self.platform.get_number_of_strategy_open_positions_by_symbol(symbol,self.magic)
        
     
