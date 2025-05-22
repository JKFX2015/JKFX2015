

from queue import Queue
from events.events import OrderEvent
from portfolio.portfolio import Portfolio
import polars as pl
from trading_platform.ports.account_info import AccountInfo
from trading_platform.ports.symbol_info import SymbolInfo
from trading_platform.ports.tick_info import TickInfo
from trading_platform.trading_platforms.platform_mt5 import TradingPlatformMt5
from trading_platform.ports.trading_platform_interface import ITradingPlatform
from trading_platform.ports.trading_platform_properties import BaseTradingPlatformProps, MT5PlatformProps, NT8PlatformProps
from trading_platform.trading_platforms.platform_nt8 import TradingPlatformNT8


class TradingPlatform(ITradingPlatform):

    
    def __init__(self,
                 platform_props : BaseTradingPlatformProps,
                 event_queue:Queue):
        
        self.platform_props = platform_props
        self.event_queue = event_queue
        self.platform_type = self._get_platform_type(platform_props)
        
    def _get_platform_type(self,platform_props:BaseTradingPlatformProps)->str:
        
        if isinstance(platform_props,MT5PlatformProps):
            return TradingPlatformMt5(
                                      platform_props , 
                                      event_queue=self.event_queue)
        elif isinstance(platform_props,NT8PlatformProps):
            return TradingPlatformNT8(
                                      platform_props , 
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
    
    def execute_market_order(self, order_event : OrderEvent,
                             magic_number:int)->None:
        self.platform_type.execute_market_order(order_event,magic_number)
    
    def send_pending_order(self, order_event : OrderEvent,
                           magic_number:int)->None:
        self.platform_type.send_pending_order(order_event,magic_number)
    
    def cancel_pending_order_by_ticket(self, ticket : int)->None:
        self.platform_type.cancel_pending_order_by_ticket(ticket)
    
    def close_position_by_ticket(self,ticket:int )->None:
        self.platform_type.close_position_by_ticket(ticket)  
    
    def close_strategy_long_position_by_symbol(self,symbol:str,magic_number:int)->None:
        self.platform_type.close_strategy_long_position_by_symbol(symbol,magic_number)
    
    def close_strategy_short_position_by_symbol(self,symbol:str,magic_number:int)->None:
        self.platform_type.close_strategy_short_position_by_symbol(symbol,magic_number)  
        
        
    def get_latest_closed_bar(self,symbol:str=None,timeframe:str='1min')->pl.Series:
        return self.platform_type.get_latest_closed_bar(symbol,timeframe)

    def get_latest_closed_bars(self,symbol:str=None,timeframe:str='1min',num_bars:int=1)->pl.DataFrame:
        return self.platform_type.get_latest_closed_bars(symbol,timeframe=timeframe,num_bars=  num_bars)
    
    def get_latest_tick(self, symbol:str=None)->TickInfo:
        return self.platform_type.get_latest_tick(symbol)

    def check_for_new_data(self)->None:
        return self.platform_type.check_for_new_data()
    
    def get_symbol_info(self, symbol:str)->SymbolInfo:
        return self.platform_type.get_symbol_info(symbol)
    
    def get_open_positions(self)->tuple:
    
        return self.platform_type.get_open_positions()
    
    def get_strategy_open_positions(self ,magic_number:int)->tuple:
        
        return self.platform_type.get_strategy_open_positions(magic_number)
    
    def get_number_of_open_positions_by_symbol(self,symbol: str) -> dict[str,int]:
        
        return self.platform_type.get_number_of_open_positions_by_symbol(symbol)
        
        
    def get_number_of_strategy_open_positions_by_symbol(self,symbol: str, magic_number: int)->dict[str,int]:
        
        return self.platform_type.get_number_of_strategy_open_positions_by_symbol(symbol, magic_number)
    
    def get_symbol_index(self,symbol:str)->int:
        return self.platform_type.get_symbol_index(symbol)

