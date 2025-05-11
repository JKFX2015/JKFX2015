from queue import Queue

import numpy as np
import pandas as pd
import polars as pl
from data_provider.data_provider import DataProvider
from events.events import DataEvent,SignalEvent,SignalType, OrderType
from order_executor.order_executor import OrderExecutor
from signal_generator.properties.signal_generator_properties import PasantiasProps
from ..interfaces.signal_generator_interface import ISignalGenerator
from portfolio.portfolio_back import Portfolio


from .utils_pasantias import get_setup_code,load_metadata,get_min_periods


class SignalPasantias(ISignalGenerator):
    """_summary_
        (ratio_HL >= 1.005158) & (rsi_64 <= 53.295865) & (rsi_64 >= 50.210827) & (ratio_HO >= 1.001031)
    Args:
        ISignalGenerator (_type_): _description_
    """
    def __init__(self, properties: PasantiasProps):
        
        self.timeframe = properties.timeframe
        self.rule = properties.rule
        self.direction = properties.direction
        self.period_ahead = properties.period_ahead
        self.period_from_shutter= 0
        output_metadata_path = properties.output_metadata_path
        
        self._metadata = load_metadata(output_metadata_path) 
        self.min_periods = get_min_periods(self.rule,self._metadata)
        
        self.on_position = 0
        
        
        
        if self.rule =='':
            raise Exception(f"Error: the rule is not valid : {self.rule} ")
        
        self.sl_points = properties.sl_points if properties.sl_points>0 else 0
        self.tp_points = properties.tp_points if properties.tp_points>0 else 0
        
        
    
    def _compute_rule(self, df_data: pl.DataFrame)->float : 
        
        df,self.setup_code = get_setup_code(df_data , self.rule,self._metadata)
        
        # print(self.setup_code)
        i=-1
        if eval(self.setup_code):
            
            return True
        else:
            
            return False
        
    
            
    def generate_signal(self, data_event: DataEvent,
                        data_provider: DataProvider, 
                        portfolio: Portfolio,
                        order_executor : OrderExecutor,) -> SignalEvent:
        
        #we get the event symbol
        symbol = data_event.symbol
        
        #get data to calculate RSI indicator
        bars = data_provider.get_lastest_close_bars(symbol,self.timeframe, self.min_periods+1)
        
        # calculate RSI
        # rsi = self._compute_rsi(bars['close'])
        
        #we get open positions for the strategy
        open_positions = portfolio.get_number_of_strategy_open_positions_by_symbol(symbol=symbol)
                
        #we'll detect a buy signal
        points = data_provider.get_symbol_info(symbol=symbol)['point']
        signal  =""
        if open_positions['LONG'] == 0 and self._compute_rule(bars) and self.direction=='up' and self.period_from_shutter ==0:
            if open_positions['SHORT'] >0:
                #signal buy emited but we have a sell order.
                order_executor.close_strategy_short_position_by_symbol(symbol=symbol)

            signal = SignalType.BUY
            price  = data_provider.get_latest_tick(symbol=symbol)['ask']
            self.on_position = 1
            sl_price = price - points*self.sl_points if self.sl_points>0 else 0
            tp_price = price + points*self.tp_points if self.tp_points>0 else 0
            
            self.period_from_shutter = 1
                        
        elif open_positions['SHORT'] == 0  and self._compute_rule(bars) and self.direction=='down' and self.period_from_shutter ==0:
            if open_positions['LONG'] >0:
                #signal buy emited but we have a sell order.
                order_executor.close_strategy_long_position_by_symbol(symbol=symbol)
            
            signal = SignalType.SELL
            price  = data_provider.get_latest_tick(symbol=symbol)['bid']
            self.on_position = 1
            sl_price = price + points*self.sl_points if self.sl_points>0 else 0
            tp_price = price - points*self.tp_points if self.tp_points>0 else 0
            self.period_from_shutter = 1
            
        elif (open_positions['LONG'] >0 or open_positions['SHORT'] >0) and self.period_ahead-1< self.period_from_shutter :
            self.period_from_shutter = 0
            self.on_position = 0
            # Close positions
            if open_positions['LONG'] >0:
                order_executor.close_strategy_long_position_by_symbol(symbol=symbol)
            if open_positions['SHORT'] >0:
                order_executor.close_strategy_short_position_by_symbol(symbol=symbol)
            # Reset the period from shutter
            self.period_from_shutter = 0
            self.on_position = 0
            price = 0
            sl_price = 0
            tp_price = 0
        elif (open_positions['LONG'] >0 or open_positions['SHORT'] >0) and self.on_position!=0:
            self.period_from_shutter +=1
        # else: 
            # signal  =""

        if signal != "" :
            
            signal_event = signal_event = SignalEvent(symbol= symbol, 
                                                      signal= signal, 
                                                      taget_order=OrderType.MARKET,
                                                      target_price=price, 
                                                      magic_number=portfolio.magic, 
                                                      sl=sl_price, 
                                                      tp=tp_price)
            return signal_event
            

          