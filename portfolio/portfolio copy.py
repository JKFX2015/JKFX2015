import MetaTrader5 as mt5

from portfolio.portfolios.portfolio_csv import PortfolioCSV
from portfolio.portfolios.portfolio_mt5 import PortfolioMT5

from .ports.portfolio_properties import BasePortfolioProps, CSVPortfolioProps, MT5PortfolioProps
from .ports.portfolio_interface import IPortfolio

class Portfolio(IPortfolio):
    def __init__(self,props: BasePortfolioProps):

        self.props:BasePortfolioProps = props
        self.PORTFOLIO = self._get_portfolio_type(props)
        self.magic:int = props.magic_number
    
    def _get_portfolio_type(self,props:BasePortfolioProps)->IPortfolio:
        if isinstance(props,CSVPortfolioProps):
            return PortfolioCSV(props)
        
        elif isinstance(props,MT5PortfolioProps):
            return PortfolioMT5(props)
        else:
            raise ValueError(f"Invalid portfolio type: {type(props)}")


    def get_open_positions(self)->tuple:
    
        return self.PORTFOLIO.get_open_positions()
    
    def get_strategy_open_positions(self )->tuple:
        
        return self.PORTFOLIO.get_strategy_open_positions()
    
    def get_number_of_open_positions_by_symbol(self,symbol: str) -> dict[str,int]:
        
                
        return self.PORTFOLIO.get_number_of_open_positions_by_symbol(symbol)
        
    def get_number_of_strategy_open_positions_by_symbol(self,symbol: str)->dict[str,int]:
        
        return self.PORTFOLIO.get_number_of_strategy_open_positions_by_symbol(symbol)
        
     
