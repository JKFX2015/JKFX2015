import datetime
from queue import Queue

import numpy as np
import pandas as pd
import polars as pl
from events.events import DataEvent,SignalEvent,SignalType, OrderType
from order_executor.order_executor import OrderExecutor
from signal_generator.properties.signal_generator_props import PasantiasProps
from ..interfaces.signal_generator_interface import ISignalGenerator
from portfolio.portfolio import Portfolio


from .utils_pasantias import get_setup_code,load_metadata,get_min_periods


class SignalPasantias(ISignalGenerator):
    """_summary_
        (ratio_HL >= 1.005158) & (rsi_64 <= 53.295865) & (rsi_64 >= 50.210827) & (ratio_HO >= 1.001031)
    Args:
        ISignalGenerator (_type_): _description_
    """
    def __init__(self, properties: PasantiasProps):
        
        self.rule = properties.rule
        self.direction = properties.direction
        self.period_ahead = properties.period_ahead
        self.period_from_shutter= 0
        output_metadata_path = properties.output_metadata_path
        self.TRADING_PLATFORM = properties.trading_platform
        self.DATA_PROVIDER = properties.data_provider
        self._metadata = load_metadata(output_metadata_path) 
        self.min_periods = get_min_periods(self.rule,self._metadata)
        self.week_days = properties.week_days
        self.on_position = 0
        
        
        
        if self.rule =='':
            raise Exception(f"Error: the rule is not valid : {self.rule} ")
        
        self.sl_points = properties.sl_points if properties.sl_points>0 else 0
        self.tp_points = properties.tp_points if properties.tp_points>0 else 0
        
        
    
    def _compute_rule(self, df_data: pl.DataFrame)->float : 
        
        df ,self.setup_code, _= get_setup_code(df_data , self.rule,self._metadata)
        
        # df y i son variables que se utilizan en el setup_code al momento de evaluar la regla
        i=-1
        if self.setup_code !='' and eval(self.setup_code):
            
            return True
        else:
            
            return False
        
    
    def _is_time_in_range(self, week_days: list[dict], current_time: datetime)->bool:
        for day in week_days:
            if day['day'] == current_time.weekday():
                if current_time.strftime('%H:%M') >= day['start_time'] and current_time.strftime('%H:%M') <= day['end_time']:
                    return True
        return False
        
    def generate_signal(self, data_event: DataEvent,
                        portfolio: Portfolio,
                        order_executor : OrderExecutor,) -> SignalEvent:
        
        #we get the event symbol
        symbol_data = data_event.symbol

        
        symbol_trading = self.TRADING_PLATFORM.platform_props.symbols[self.DATA_PROVIDER.get_symbol_index(symbol_data)]
        
        timeframe = data_event.timeframe
        #get data to calculate RSI indicator
        bars = self.DATA_PROVIDER.get_latest_closed_bars(symbol_data, timeframe=timeframe, num_bars=self.min_periods+1)
               
        #we get open positions for the strategy
        open_positions = self.TRADING_PLATFORM.get_number_of_strategy_open_positions_by_symbol(symbol=symbol_trading, magic_number=portfolio.magic)
                
        #we'll detect a buy signal
        points = self.TRADING_PLATFORM.get_symbol_info(symbol=symbol_trading).point
        signal  =""

        # if not self._is_time_in_range(self.week_days, datetime.datetime.now()) :
        if not self._is_time_in_range(self.week_days, bars.iloc[-1].name.to_pydatetime()) :
            #si estamos fuera de rango y tenemos posiciones abiertas, las cerramos
            #y si estamos fuera de rango y no tenemos posiciones abiertas, no hacemos nada

            if open_positions['LONG'] >= 0:
                order_executor.close_strategy_long_position_by_symbol(symbol=symbol_trading,magic_number=portfolio.magic)
            if open_positions['SHORT'] >= 0:
                order_executor.close_strategy_short_position_by_symbol(symbol=symbol_trading,magic_number=portfolio.magic)
            self.period_from_shutter = 0
            self.on_position = 0
            self.period_from_shutter = 0
            self.on_position = 0
            price = 0
            sl_price = 0
            tp_price = 0
        elif open_positions['LONG'] == 0 and self._compute_rule(bars) and self.direction=='up' and self.period_from_shutter ==0:
            if open_positions['SHORT'] >0:
                #signal buy emited but we have a sell order.
                order_executor.close_strategy_short_position_by_symbol(symbol=symbol_trading,magic_number=portfolio.magic)

            signal = SignalType.BUY
            price  = self.TRADING_PLATFORM.get_latest_tick(symbol=symbol_trading).ask
            self.on_position = 1
            sl_price = price - points*self.sl_points if self.sl_points>0 else 0
            tp_price = price + points*self.tp_points if self.tp_points>0 else 0
            
            self.period_from_shutter = 1
                        
        elif open_positions['SHORT'] == 0  and self._compute_rule(bars) and self.direction=='down' and self.period_from_shutter ==0:
            if open_positions['LONG'] >0:
                #signal buy emited but we have a sell order.
                order_executor.close_strategy_long_position_by_symbol(symbol=symbol_trading,magic_number=portfolio.magic)
            
            signal = SignalType.SELL
            price  = self.TRADING_PLATFORM.get_latest_tick(symbol=symbol_trading).bid
            self.on_position = 1
            sl_price = price + points*self.sl_points if self.sl_points>0 else 0
            tp_price = price - points*self.tp_points if self.tp_points>0 else 0
            self.period_from_shutter = 1
            
        elif (open_positions['LONG'] >0 or open_positions['SHORT'] >0) and self.period_ahead-1< self.period_from_shutter :
            self.period_from_shutter = 0
            self.on_position = 0
            # Close positions
            if open_positions['LONG'] >0:
                order_executor.close_strategy_long_position_by_symbol(symbol=symbol_trading,magic_number=portfolio.magic)
            if open_positions['SHORT'] >0:
                order_executor.close_strategy_short_position_by_symbol(symbol=symbol_trading,magic_number=portfolio.magic)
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
        elif (open_positions['LONG'] >0 or open_positions['SHORT'] >0) and self.on_position==0:
            self.on_position = 1
        if signal != "" :
            
            signal_event = SignalEvent(
                symbol= symbol_trading, 
                signal= signal, 
                taget_order=OrderType.MARKET,
                target_price=price, 
                magic_number=portfolio.magic, 
                sl=sl_price, 
                tp=tp_price)
            return signal_event
            

          