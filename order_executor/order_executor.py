from datetime import datetime
import pandas as pd
from asyncio import Queue

from events.events import ExecutionEvent, PlacedPendingOrderEvent,OrderEvent, SignalType
from portfolio.portfolio import Portfolio
from trading_platform.trading_platform import TradingPlatform


from utils.utils import Utils
import time
import pandas  as pd

class OrderExecutor():
    
    def __init__(self, 
                 event_queue : Queue,
                 portfolio : Portfolio,
                 trading_platform : TradingPlatform) -> None:
        
        
        self.event_queue  = event_queue
        self.PORTFOLIO  =portfolio
        self.TRADING_PLATFORM = trading_platform
        
    def execute_order(self,
                        order_event : OrderEvent)->None:

        if order_event.target_order == 'MARKET':
            self.TRADING_PLATFORM.execute_market_order(order_event = order_event)
        else: 
            #call method pending orders
            self.TRADING_PLATFORM.send_pending_order(order_event = order_event)
    
    
    def cancel_pending_order_by_ticket(self,ticket:int) ->None:
        self.TRADING_PLATFORM.cancel_pending_order_by_ticket(ticket)
        

    def close_position_by_ticket(self, ticket:int)->None:
        self.TRADING_PLATFORM.close_position_by_ticket(ticket)
        
    def close_strategy_long_position_by_symbol(self,symbol: str)->None:
        self.TRADING_PLATFORM.close_strategy_long_position_by_symbol(symbol)
        
                
    def close_strategy_short_position_by_symbol(self,symbol: str)->None:
        self.TRADING_PLATFORM.close_strategy_short_position_by_symbol(symbol)

                
    def create_and_put_place_peding_order_event(self,
                                                    order_event:OrderEvent)->None:
        self.TRADING_PLATFORM.create_and_put_place_peding_order_event(order_event)
        
    
   
    
