from queue import Queue

import numpy as np
import pandas as pd
from data_provider.data_provider import DataProvider
from events.events import DataEvent,SignalEvent,SignalType, OrderType
from order_executor.order_executor import OrderExecutor
from signal_generator.properties.signal_generator_properties import RSIMRProps
from ..interfaces.signal_generator_interface import ISignalGenerator
from portfolio.portfolio_back import Portfolio


class SignalRSI(ISignalGenerator):
    
    def __init__(self, properties: RSIMRProps):
        
        self.timeframe = properties.timeframe
        self.rsi_period = properties.rsi_period if properties.rsi_period>2 else 2
        
        
        if properties.rsi_upper >100 or properties.rsi_upper<0:
            self.rsi_upper =70
        else :
            self.rsi_upper = properties.rsi_upper  
            
        if properties.rsi_lower >100 or properties.rsi_lower<0:
            self.rsi_lower =30
        else:
            self.rsi_lower = properties.rsi_lower
        
            
        if self.rsi_lower>=self.rsi_upper:
            raise Exception(f"Error: the upper level {self.rsi_upper} is less than lower level {self.rsi_lower}")
        
        self.sl_points = properties.sl_points if properties.sl_points>0 else 0
        self.tp_points = properties.tp_points if properties.tp_points>0 else 0
        
        
    def _compute_rsi(self, prices: pd.Series)->float : 
        
        deltas = prices.diff()
        gains = (np.where(deltas>0,deltas,0))
        loses = (np.where(deltas<0,-deltas,0))
        average_gain = np.mean(gains[self.rsi_period:])
        average_loss = np.mean(loses[self.rsi_period:])
        rs = average_gain/average_loss if average_loss>0 else 0
        
        
        return 100-(100/(1+(rs)))
    
            
    def generate_signal(self, data_event: DataEvent,
                        data_provider: DataProvider, 
                        portfolio: Portfolio,
                        order_executor : OrderExecutor,) -> SignalEvent:
        
        #we get the event symbol
        symbol = data_event.symbol
        
        #get data to calculate RSI indicator
        bars = data_provider.get_lastest_close_bars(symbol,self.timeframe, self.rsi_period+1)
        
        #calculate RSI
        rsi = self._compute_rsi(bars['close'])

        #we get open positions for the strategy
        open_positions = portfolio.get_number_of_strategy_open_positions_by_symbol(symbol=symbol)
                
        #we'll detect a buy signal
        points = data_provider.get_symbol_info(symbol=symbol)['point']
        if open_positions['LONG'] == 0 and rsi < self.rsi_lower:
            if open_positions['SHORT'] >0:
                #signal buy emited but we have a sell order.
                order_executor.close_strategy_short_position_by_symbol(symbol=symbol)
            
            signal = SignalType.BUY
            price  = data_provider.get_latest_tick(symbol=symbol)['ask']
            
            sl_price = price - points*self.sl_points if self.sl_points>0 else 0
            tp_price = price + points*self.tp_points if self.tp_points>0 else 0
            
            
                        
        elif open_positions['SHORT'] == 0  and rsi > self.rsi_upper:
            if open_positions['LONG'] >0:
                #signal buy emited but we have a sell order.
                order_executor.close_strategy_long_position_by_symbol(symbol=symbol)
            
            signal = SignalType.SELL
            price  = data_provider.get_latest_tick(symbol=symbol)['bid']
            sl_price = price + points*self.sl_points if self.sl_points>0 else 0
            tp_price = price - points*self.tp_points if self.tp_points>0 else 0
            
        else: 
            signal  =""

        if signal != "" :
            
            signal_event = signal_event = SignalEvent(symbol= symbol, 
                                                      signal= signal, 
                                                      taget_order=OrderType.MARKET,
                                                      target_price=price, 
                                                      magic_number=portfolio.magic, 
                                                      sl=sl_price, 
                                                      tp=tp_price)
            return signal_event
            

          