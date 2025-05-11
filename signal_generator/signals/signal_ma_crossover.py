from queue import Queue
from data_provider.data_provider import DataProvider
from events.events import DataEvent,SignalEvent,SignalType, OrderType
from order_executor.order_executor import OrderExecutor
from signal_generator.properties.signal_generator_properties import MACrossoverProps
from ..interfaces.signal_generator_interface import ISignalGenerator
from portfolio.portfolio_back import Portfolio

class SignalMACrossover(ISignalGenerator):
    
    def __init__(self, properties: MACrossoverProps):
        
        self.timeframe = properties.timeframe
        self.fast_period = properties.fast_period if properties.fast_period > 1 else 2 
        self.slow_period = properties.slow_period if properties.slow_period > 1 else 2
        
        if self.fast_period>=self.slow_period:
            raise Exception(f"Error: the fast period {self.fast_period} is greater than slow period {self.slow_period}")
        
        
    def generate_signal(self, data_event: DataEvent,
                        data_provider: DataProvider, 
                        portfolio: Portfolio,
                        order_executor : OrderExecutor,) -> SignalEvent:
        
        #we get the event symbol
        symbol = data_event.symbol
        
        #get data to calculate MA indicators
        bars = data_provider.get_lastest_close_bars(symbol,self.timeframe, self.slow_period)
        
        #we get open positions for the strategy
        open_positions = portfolio.get_number_of_strategy_open_positions_by_symbol(symbol=symbol)
                
        #Let's calculate the indicators
        fast_ma =bars['close'][-self.fast_period:].mean()
        slow_ma =bars['close'][-self.slow_period:].mean()
        
        #we'll detect a buy signal
        if open_positions['LONG'] == 0 and fast_ma>slow_ma:
            if open_positions['SHORT'] >0:
                #signal buy emited but we have a sell order.
                order_executor.close_strategy_short_position_by_symbol(symbol=symbol)
            
            signal = SignalType.BUY
            price  = data_provider.get_latest_tick(symbol=symbol)['ask']
                        
        elif open_positions['SHORT'] == 0  and slow_ma>fast_ma:
            if open_positions['LONG'] >0:
                #signal buy emited but we have a sell order.
                order_executor.close_strategy_long_position_by_symbol(symbol=symbol)
            
            signal = SignalType.SELL
            price  = data_provider.get_latest_tick(symbol=symbol)['bid']
            
        else: 
            signal  =""

        if signal != "" :
            signal_event = signal_event = SignalEvent(symbol= symbol, 
                                                      signal= signal, 
                                                      taget_order=OrderType.MARKET,
                                                      target_price=price, 
                                                      magic_number=portfolio.magic, 
                                                      sl=0.0, 
                                                      tp=0.0)
            return signal_event
            

          