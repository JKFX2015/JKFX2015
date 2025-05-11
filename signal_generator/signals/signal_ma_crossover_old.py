from queue import Queue
from data_provider.data_provider import DataProvider
from events.events import DataEvent,SignalEvent,SignalType, OrderType
from order_executor.order_executor import OrderExecutor
from ..interfaces.signal_generator_interface import ISignalGenerator
from portfolio.portfolio_back import Portfolio
# import pandas as pd
# import MetaTrader5 as mt5


class SignalMACrossover(ISignalGenerator):
    
    def __init__(self, events_queue:Queue,data_provider: DataProvider, 
                 portfolio: Portfolio,
                 order_executor : OrderExecutor,
                 timeframe : str,
                 fast_period: int,
                 slow_period : int):
        
        
        self.events_queue = events_queue
        self.DATA_PROVIDER  = data_provider
        self.PORTFOLIO = portfolio
        self.fast_period = fast_period if fast_period > 1 else 2 
        self.slow_period = slow_period if slow_period > 1 else 2
        self.timeframe = timeframe
        self.ORDER_EXECUTOR  =  order_executor
        
        if self.fast_period>=self.slow_period:
            raise Exception(f"Error: the fast period {fast_period} is greater than slow period {slow_period}")
        
    def create_and_put_signal_event(self, symbol:str, signal: str, target_order:str,target_price:float,
                                    magic_number:int, sl:float,tp:float) -> None:
        
        signal_event = SignalEvent(symbol= symbol, signal= signal, taget_order=target_order, 
                                   target_price=target_price, magic_number=magic_number, 
                                   sl=sl, tp=tp)
        # we put the signal event in the stack
        
        self.events_queue.put(signal_event)
        
        
        
    def generate_signal(self, data_event: DataEvent) -> None:
        # return super().generate_signal(data_event)
        #we get the event symbol
        symbol = data_event.symbol
        

        #get data to calculate MA indicators
        bars = self.DATA_PROVIDER.get_lastest_close_bars(symbol,self.timeframe, self.slow_period)
        
        #Let's calculate the indicators
        # fast_m = bars['close'].rolling(window=self.fast_period).mean().iloc[-1]
        # slow_m = bars['close'].rolling(window=self.slow_period).mean().iloc[-1]
        
        #we get open positions for the strategy
        
        open_positions = self.PORTFOLIO.get_number_of_strategy_open_positions_by_symbol(symbol=symbol)
        
        
        
        fast_ma =bars['close'][-self.fast_period:].mean()
        slow_ma =bars['close'][-self.slow_period:].mean()
        #we'll detect a buy signal
        if open_positions['LONG'] == 0 and fast_ma>slow_ma:
            if open_positions['SHORT'] >0:
                #signal buy emited but we have a sell order.
                self.ORDER_EXECUTOR.close_strategy_short_position_by_symbol(symbol=symbol)
            
            signal = SignalType.BUY
                        
        elif open_positions['SHORT'] == 0  and slow_ma>fast_ma:
            if open_positions['LONG'] >0:
                #signal buy emited but we have a sell order.
                self.ORDER_EXECUTOR.close_strategy_long_position_by_symbol(symbol=symbol)
            
            signal = SignalType.SELL
            
        else: 
            signal  =""

        if signal != "" :
            self.create_and_put_signal_event(symbol=symbol,signal=signal, 
                                             target_order= OrderType.MARKET,
                                             target_price=0, #we ignore, that because it's a market order.
                                             magic_number= self.PORTFOLIO.magic,
                                             sl=0.0,
                                             tp=0.0)
            # self.create_and_put_signal_event(symbol=symbol,signal=signal, 
            #                                  target_order= OrderType.LIMIT,
            #                                  target_price=mt5.symbol_info(data_event.symbol).ask 
            #                                     if signal != mt5.ORDER_TYPE_SELL else mt5.symbol_info(data_event.symbol).bid, #we ignore, that because it's a market order.
            #                                  magic_number= self.PORTFOLIO.magic,
            #                                  sl=0.0,
            #                                  tp=0.0)
        