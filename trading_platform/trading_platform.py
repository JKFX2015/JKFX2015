

from queue import Queue
from data_provider.data_provider import DataProvider
from trading_platform.ports.account_info import AccountInfo
from trading_platform.ports.symbol_info import SymbolInfo
from trading_platform.trading_platforms.platform_mock import TradingPlatformMock
from trading_platform.trading_platforms.platform_mt5 import TradingPlatformMt5
from trading_platform.ports.trading_platform_interface import ITradingPlatform
from trading_platform.ports.trading_platform_properties import BaseTradingPlatformProps, MT5PlatformProps, MockTradingPlatformProps


class TradingPlatform(ITradingPlatform):

    
    def __init__(self,
                 data_provider:DataProvider,
                 platform_props:BaseTradingPlatformProps,
                 event_queue:Queue):
        
        # self.TRADING_PLATFORM_CONSTANTS = TradingPlatformConstants()
        self.platform_props = platform_props
        self.DATA_PROVIDER = data_provider
        self.event_queue = event_queue
        self.platform_type = self._get_platform_type(platform_props)
        
    def _get_platform_type(self,platform_props:BaseTradingPlatformProps)->str:
        
        if isinstance(platform_props,MT5PlatformProps):
            return TradingPlatformMt5(self.DATA_PROVIDER,platform_props,self.event_queue)
        
        elif isinstance(platform_props,MockTradingPlatformProps):
            
            return TradingPlatformMock(self.DATA_PROVIDER,platform_props)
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
    
    def get_orders(self,symbol:str="",strategy_code:str="")->list[dict]:
        return self.platform_type.get_orders(symbol,strategy_code)

    def get_latest_tick(self,symbol:str)->dict:
        return self.platform_type.get_latest_tick(symbol)
    
    # def get_min_volume(self,symbol:str)->float:
    #     return self.platform_type.get_min_volume(symbol)
    
    # def get_max_volume(self,symbol:str)->float:
    #     return self.platform_type.get_max_volume(symbol)


