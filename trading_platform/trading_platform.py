

from queue import Queue
from events.events import DataEvent, OrderEvent
from pandas import Series, DataFrame
from portfolio.portfolio import Portfolio
from trading_platform.ports.account_info import AccountInfo
from trading_platform.ports.symbol_info import SymbolInfo
from trading_platform.trading_platforms.platform_mock import TradingPlatformMock
from trading_platform.trading_platforms.platform_mt5 import TradingPlatformMt5
from trading_platform.ports.trading_platform_interface import ITradingPlatform
from trading_platform.ports.trading_platform_properties import BaseTradingPlatformProps, MT5PlatformProps, MockTradingPlatformProps
import pandas as pd

class TradingPlatform(ITradingPlatform):

    
    def __init__(self,
                #  data_provider : DataProvider,
                 platform_props : BaseTradingPlatformProps,
                 portfolio : Portfolio,
                 event_queue:Queue):
        
        # self.TRADING_PLATFORM_CONSTANTS = TradingPlatformConstants()
        self.platform_props = platform_props
        # self.DATA_PROVIDER = data_provider
        self.event_queue = event_queue
        self.PORTFOLIO = portfolio
        self.platform_type = self._get_platform_type(platform_props)
        
    def _get_platform_type(self,platform_props:BaseTradingPlatformProps)->str:
        
        if isinstance(platform_props,MT5PlatformProps):
            return TradingPlatformMt5(
                        # self.DATA_PROVIDER,
                        platform_props , 
                        portfolio=self.PORTFOLIO,
                        event_queue=self.event_queue)
        
        elif isinstance(platform_props,MockTradingPlatformProps):
            
            return TradingPlatformMock(
                #   self.DATA_PROVIDER,
                platform_props , 
                portfolio=self.PORTFOLIO,
                event_queue=self.event_queue)
        else:
            raise ValueError(f"Invalid platform type: {type(platform_props)}")
        
    def connect(self)->bool:
        self.platform_type.connect()
    
    def disconnect(self)->bool:
        self.platform_type.disconnect()
    
    def get_account_info(self)->AccountInfo:
        return self.platform_type.get_account_info()
    

    def get_symbol_info(self,symbol:str)->SymbolInfo:
        return self.platform_type.get_symbol_info(symbol)
    
    def get_orders(self,symbol:str="", strategy_code : str = "")->list[dict]:
        return self.platform_type.get_orders(symbol,strategy_code)

    # def get_latest_tick(self, symbol : str)->dict:
    #     return self.platform_type.get_latest_tick(symbol)
    
    def execute_market_order(self, order_event : OrderEvent)->None:
        self.platform_type.execute_market_order(order_event)
    
    def send_pending_order(self, order_event : OrderEvent)->None:
        self.platform_type.send_pending_order(order_event)
    
    def cancel_pending_order_by_ticket(self, ticket : int)->None:
        self.platform_type.cancel_pending_order_by_ticket(ticket)
    
    def close_position_by_ticket(self,ticket:int , data_event:DataEvent)->None:
        self.platform_type.close_position_by_ticket(ticket,data_event)  
    
    def close_strategy_long_position_by_symbol(self,symbol:str, data_event:DataEvent)->None:
        self.platform_type.close_strategy_long_position_by_symbol(symbol,data_event)
    
    def close_strategy_short_position_by_symbol(self,symbol:str, data_event : DataEvent)->None:
        self.platform_type.close_strategy_short_position_by_symbol(symbol,data_event)   
    
    def get_latest_closed_bar(self,symbol: str,timeframe : str)->pd.Series:
        return self.platform_type.get_latest_closed_bar(symbol,timeframe)
    
    def get_lastest_close_bars(self,symbol:'str',timeframe:'str',num_bars:int=1)->pd.DataFrame:
        return self.platform_type.get_lastest_close_bars(symbol,timeframe,num_bars)
    
    def get_latest_tick(self, symbol:str)->dict:
        return self.platform_type.get_latest_tick(symbol)
    
    def get_symbol_info(self, symbol:str)->dict:
        return self.platform_type.get_symbol_info(symbol)
    
    def check_for_new_data(self,timeframe:str)->None:
        self.platform_type.check_for_new_data(timeframe)