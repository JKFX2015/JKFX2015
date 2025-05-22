from datetime import datetime
from enum import Enum
import queue
from typing import Dict
import polars as pl
from data_provider.ports.data_provider_interface import IDataProvider
from data_provider.ports.data_provider_props import BaseDataProviderProps
from events.events import DataEvent
import MetaTrader5 as mt5B
import pandas as pd

class DataProviderMT5(IDataProvider):
    def __init__(self,event_queue:queue.Queue,
                 props: BaseDataProviderProps):
        
        self.path = props.path
        self.login = props.login
        self.password = props.password
        self.server = props.server
        self.timeout = props.timeout
        self.portable = props.portable
        self.event_queue = event_queue
        self.symbols:list[str] = props.symbols
        self.timeframes :list[str]= props.timeframes    
        self._initialize_platform()
        #Account info
        self._print_account_info()
        self._live_account_warning()
        self._check_algo_trading_enable()
        #Añadimos simbolos al market watch
        self._add_symbols_to_marketwatch(self.symbols)
        
        
        #dictionary to save the last datetime from the last candle for every symbol.
        self.last_bar_datetime : Dict [str,datetime] = {symbol:datetime.min for symbol in self.symbols}
    
    def _map_timeframe(self,timeframe:str)->int:
        timeframe_mapping = {
            '1min': mt5B.TIMEFRAME_M1,
            '2min': mt5B.TIMEFRAME_M2,                        
            '3min': mt5B.TIMEFRAME_M3,                        
            '4min': mt5B.TIMEFRAME_M4,                        
            '5min': mt5B.TIMEFRAME_M5,                        
            '6min': mt5B.TIMEFRAME_M6,                        
            '10min': mt5B.TIMEFRAME_M10,                       
            '12min': mt5B.TIMEFRAME_M12,
            '15min': mt5B.TIMEFRAME_M15,
            '20min': mt5B.TIMEFRAME_M20,                       
            '30min': mt5B.TIMEFRAME_M30,                       
            '1h': mt5B.TIMEFRAME_H1,                          
            '2h': mt5B.TIMEFRAME_H2,                          
            '3h': mt5B.TIMEFRAME_H3,                          
            '4h': mt5B.TIMEFRAME_H4,                          
            '6h': mt5B.TIMEFRAME_H6,                          
            '8h': mt5B.TIMEFRAME_H8,                          
            '12h': mt5B.TIMEFRAME_H12,
            '1d': mt5B.TIMEFRAME_D1,                       
            '1w': mt5B.TIMEFRAME_W1,                       
            '1M': mt5B.TIMEFRAME_MN1,                       
            }   
        
        if (tf:=timeframe_mapping.get(timeframe))!=None:
            return tf 
        else:
            raise Exception("Timeframe not valid")
        
    def _initialize_platform(self)->None:
        """
            initializes Platform.
              
            Raises:
                Exception: If there is any error while initializing the platform.
                
            return : 
                None
            
        """
        print("*"*50)
        if mt5B.initialize(
            path = self.path ,                     
            login = self.login  ,              
            password=self.password,
            server=self.server,          
            timeout=self.timeout,          
            portable=self.portable):
            
            print("La plataforma se ha lanzado con éxito!!!!")
        else:
            raise Exception(f"Ha ocurrido un error al lanzar una plataforma MT5: {mt5B.last_error()}") 
    
    
    def _live_account_warning(self)->None:
        # Check if the account type is live
        account_info= mt5B.account_info()
        if account_info.trade_mode == mt5B.ACCOUNT_TRADE_MODE_REAL:
            print('Es cuenta real')
            msg = "*"*50 +"\n"
            msg +="ALERTA !!!! cuenta de tipo REAL detectada, \n" \
                    "Capital en riesgo ¿Desea continuar? (Y/N) \n"
            msg_result = input(msg)
            
            if (msg_result.lower()!='y') :
                mt5B.shutdown()
                raise Exception(f"Usuario a desidido detener el probrama")
            else:
                print('Arranca')
            
        elif  account_info.trade_mode == mt5B.ACCOUNT_TRADE_MODE_DEMO:
            print("*"*50)
            print('Es cuenta DEMO')
        else :
            print("*"*100)
            print('Es cuenta contest')
            
            
    def _check_algo_trading_enable(self)->None:
        """
            check if the algotrading is enabled on the platform
        """
        
        if not mt5B.terminal_info().trade_allowed:
            mt5B.shutdown()
            
            raise Exception(f"El trading algoritmico está desactivado, por favor activalo manualmente")
        
    def _add_symbols_to_marketwatch(self,symbols:list)->None:
        #1º comprobamos si el simbolo está visible en el marketwatch
        #Si no lo está lo añadimos.
        
        for symbol in symbols:
            if mt5B.symbol_info(symbol) is None:
                print(f"No se ha podido añadir el symbol {symbol} al Marketwatch")
                continue
            
            if not mt5B.symbol_info(symbol).visible:
                if not mt5B.symbol_select(symbol, True):
                    print(f"No se ha podido añadir el symbol {symbol} al Marketwatch: {mt5B.last_error()}")
                else:
                    print(f"El símbolo {symbol} se ha añadido con éxito al Marketwatch!" )
                    
            else :
                print(f"El símbolo {symbol} ya estaba en el Marketwatch")   
    def _print_account_info(self)->None:
        """Recupera un objeto de tipo account info
            return dictionary
        """
        account_info=mt5B.account_info()._asdict()
        print("*"*50)
        print(f"Account ID: {account_info['login']}")
        print(f"Name of trader: {account_info['name']}")
        print(f"Broker: {account_info['company']}")
        print(f"Server: {account_info['server']}")
        print(f"Leverage: {account_info['leverage']}")
        print(f"Currency: {account_info['currency']}")
        print(f"Balance: {account_info['balance']}")
        print("*"*50)   
         
    def get_latest_closed_bar(self,symbol: str, timeframe : str='1d')->pd.Series:
        """Return last candle data from mt5B.

        Args:
            symbol (str): symbol used in mt5
            timeframe (str): time from dictionary
                    '1min': mt5B.TIMEFRAME_M1,
                    '2min': mt5B.TIMEFRAME_M2,                        
                    '3min': mt5B.TIMEFRAME_M3,                        
                    '4min': mt5B.TIMEFRAME_M4,                        
                    '5min': mt5B.TIMEFRAME_M5,                        
                    '6min': mt5B.TIMEFRAME_M6,                        
                    '10min': mt5B.TIMEFRAME_M10,                       
                    '12min': mt5B.TIMEFRAME_M12,
                    '15min': mt5B.TIMEFRAME_M15,
                    '20min': mt5B.TIMEFRAME_M20,                       
                    '30min': mt5B.TIMEFRAME_M30,                       
                    '1h': mt5B.TIMEFRAME_H1,                          
                    '2h': mt5B.TIMEFRAME_H2,                          
                    '3h': mt5B.TIMEFRAME_H3,                          
                    '4h': mt5B.TIMEFRAME_H4,                          
                    '6h': mt5B.TIMEFRAME_H6,                          
                    '8h': mt5B.TIMEFRAME_H8,                          
                    '12h': mt5B.TIMEFRAME_H12,
                    '1d': mt5B.TIMEFRAME_D1,                       
                    '1w': mt5B.TIMEFRAME_W1,                       
                    '1M': mt5B.TIMEFRAME_MN1,                       
        Returns:
            _type_: DataFrame with the last candle closed 
        """
        tf=self._map_timeframe(timeframe)
        from_pos = 1 #last candle closed ; 0 last candle in formation
        count = 1
        bars=mt5B.copy_rates_from_pos(symbol,tf,from_pos,count)
        try : 
            if bars is None:
                print(f"The symbol {symbol} doesn't have data" )
                raise Exception(f"The symbol {symbol} doesn't have data")
                
            bars = pd.DataFrame(bars)
                #Convert time column to datetime
            bars['time']=pd.to_datetime(bars['time'],unit='s')
            bars.set_index('time',inplace=True)
            bars.rename(columns={'tick_volume':'tickvol','real_volume':'vol'},inplace=True)
            bars = bars[['open','high','low','close','tickvol','vol','spread']]
        
        
        except Exception as e:
            print(f"It doesn't recovery the data from the last candle for {symbol} {timeframe}. MT5 Error {mt5B.last_error()}, exception {e}")    
            exit()
        else: 
            if bars.empty :
                #If dataframe is empty
                return pd.Series()
            else:
                return bars.iloc[-1]
    
    def get_latest_closed_bars(self,symbol:'str',timeframe:'str',num_bars:int=1)->pd.DataFrame:
        """Return last N candles data from mt5B.

        Args:
            symbol (str): symbol used in mt5
            timeframe (str): time from dictionary
                    '1min': mt5B.TIMEFRAME_M1,
                    '2min': mt5B.TIMEFRAME_M2,                        
                    '3min': mt5B.TIMEFRAME_M3,                        
                    '4min': mt5B.TIMEFRAME_M4,                        
                    '5min': mt5B.TIMEFRAME_M5,                        
                    '6min': mt5B.TIMEFRAME_M6,                        
                    '10min': mt5B.TIMEFRAME_M10,                       
                    '12min': mt5B.TIMEFRAME_M12,
                    '15min': mt5B.TIMEFRAME_M15,
                    '20min': mt5B.TIMEFRAME_M20,                       
                    '30min': mt5B.TIMEFRAME_M30,                       
                    '1h': mt5B.TIMEFRAME_H1,                          
                    '2h': mt5B.TIMEFRAME_H2,                          
                    '3h': mt5B.TIMEFRAME_H3,                          
                    '4h': mt5B.TIMEFRAME_H4,                          
                    '6h': mt5B.TIMEFRAME_H6,                          
                    '8h': mt5B.TIMEFRAME_H8,                          
                    '12h': mt5B.TIMEFRAME_H12,
                    '1d': mt5B.TIMEFRAME_D1,                       
                    '1w': mt5B.TIMEFRAME_W1,                       
                    '1M': mt5B.TIMEFRAME_MN1,                       
        Returns:
            _type_: DataFrame with the last candle closed  
        """
        tf=self._map_timeframe(timeframe)
        
        from_pos = 1 #last candle closed ; 0 last candle in formation
        count = num_bars if num_bars>0 else 1
        bars=mt5B.copy_rates_from_pos(symbol,tf,from_pos,count)
        try : 
            if bars is None:
                "if doen't have data return a dataframe empty"
                print(f"The symbol {symbol} doesn't have data" )
                return pd.DataFrae()
            
            bars = pd.DataFrame(bars)
            #Convert time column to datetime
            bars['time']=pd.to_datetime(bars['time'],unit='s')
            bars.set_index('time',inplace=True)
            bars.rename(columns={'tick_volume':'tickvol','real_volume':'vol'},inplace=True)
            bars = bars[['open','high','low','close','tickvol','vol','spread']]

        
        except Exception as e:
            print(f"It doesn't recovery the data from the last candle for {symbol} {timeframe}. MT5 Error {mt5B.last_error()}, exception {e}")    
        else: 
            if bars.empty :
                #If dataframe is empty
                return pd.DataFrame()
            else:
                return bars

    def get_latest_tick(self, symbol:str)->dict:
        try:
            
            tick = mt5B.symbol_info_tick(symbol)
            if tick is None:
                print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol. MT5 Error {mt5B.last_error()}") 
                return {}
            
        except Exception as exp:
            
            print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol . MT5 Error {mt5B.last_error()}, exception {exp}")
        else:
            return tick._asdict()
        
    def get_symbol_info(self, symbol:str)->dict:
        
        try:
            info = mt5B.symbol_info(symbol)
            if info is None:
                print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol. MT5 Error {mt5B.last_error()}") 
                return {}
            
        except Exception as exp:
            
            print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol . MT5 Error {mt5B.last_error()}, exception {exp}")
        else:
            return info._asdict()
        
    # def check_for_new_data(self)->None:
        
    #     #Check if there is new data for each symbol
    #     #If there is new data, we create a data event and add it to the event stack.
        
    #     for symbol in self.symbols:
    #         #we'll access to the last data available
    #         latest_bar= self.get_latest_closed_bar(symbol,timeframe=self.timeframes)
    #         if latest_bar is None:
    #             continue
    #         if not latest_bar.empty and latest_bar.name>self.last_bar_datetime[symbol]:
    #             self.last_bar_datetime[symbol]=latest_bar.name
    #             data_event  = DataEvent(symbol=symbol, data=latest_bar)
    #             # we have to add the event to the event stack
    #             self.event_queue.put(data_event)
    def check_for_new_data(self)->None:
        
        #Check if there is new data for each symbol
        #If there is new data, we create a data event and add it to the event stack.
        
        for symbol,timeframe in zip(self.symbols,self.timeframes):
            #we'll access to the last data available
            latest_bar= self.get_latest_closed_bar(symbol,timeframe)
            if latest_bar is None:
                continue
            if not latest_bar.empty and latest_bar.name>self.last_bar_datetime[symbol]:
                self.last_bar_datetime[symbol]=latest_bar.name
                data_event  = DataEvent(symbol=symbol, data=latest_bar,timeframe=timeframe)
                # we have to add the event to the event stack
                self.event_queue.put(data_event)