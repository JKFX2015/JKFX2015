from datetime import datetime
import time
from queue import Queue
import pandas as pd
import MetaTrader5 as mt5
import os
from dotenv import load_dotenv,find_dotenv

from trading_platform.ports.tick_info import TickInfo
from events.events import DataEvent, ExecutionEvent, OrderEvent, SignalType
from trading_platform.ports.account_info import AccountInfo
from trading_platform.ports.symbol_info import SymbolInfo
from trading_platform.ports.tick_info import TickInfo
from trading_platform.ports.trading_platform_constants import *
from trading_platform.ports.trading_platform_interface import ITradingPlatform
from trading_platform.ports.trading_platform_properties import BaseTradingPlatformProps
from utils.utils import Utils
import pandas as pd
from datetime import datetime
from typing import Dict

class TradingPlatformMt5(ITradingPlatform):
    
    def __init__(self,
                 platform_props:BaseTradingPlatformProps,
                 event_queue:Queue):
        
        self.event_queue = event_queue
        self.platform_props = platform_props
        self.timeframes = self.platform_props.timeframes
        self.symbols = self.platform_props.symbols
        #Buscamos el archivo .env y cargamos los valores
        
        # load_dotenv(find_dotenv())
        # platform initialization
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
            '1min': mt5.TIMEFRAME_M1,
            '2min': mt5.TIMEFRAME_M2,                        
            '3min': mt5.TIMEFRAME_M3,                        
            '4min': mt5.TIMEFRAME_M4,                        
            '5min': mt5.TIMEFRAME_M5,                        
            '6min': mt5.TIMEFRAME_M6,                        
            '10min': mt5.TIMEFRAME_M10,                       
            '12min': mt5.TIMEFRAME_M12,
            '15min': mt5.TIMEFRAME_M15,
            '20min': mt5.TIMEFRAME_M20,                       
            '30min': mt5.TIMEFRAME_M30,                       
            '1h': mt5.TIMEFRAME_H1,                          
            '2h': mt5.TIMEFRAME_H2,                          
            '3h': mt5.TIMEFRAME_H3,                          
            '4h': mt5.TIMEFRAME_H4,                          
            '6h': mt5.TIMEFRAME_H6,                          
            '8h': mt5.TIMEFRAME_H8,                          
            '12h': mt5.TIMEFRAME_H12,
            '1d': mt5.TIMEFRAME_D1,                       
            '1w': mt5.TIMEFRAME_W1,                       
            '1M': mt5.TIMEFRAME_MN1,                       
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
        if mt5.initialize(
            path = self.platform_props.path ,                     
            login = self.platform_props.login  ,              
            password=self.platform_props.password,
            server=self.platform_props.server,          
            timeout=self.platform_props.timeout,          
            portable=self.platform_props.portable):
            
            print("La plataforma se ha lanzado con éxito!!!!")
        else:
            raise Exception(f"Ha ocurrido un error al lanzar una plataforma MT5: {mt5.last_error()}") 
    
    
    def _live_account_warning(self)->None:
        # Check if the account type is live
        account_info= mt5.account_info()
        if account_info.trade_mode == mt5.ACCOUNT_TRADE_MODE_REAL:
            print('Es cuenta real')
            msg = "*"*50 +"\n"
            msg +="ALERTA !!!! cuenta de tipo REAL detectada, \n" \
                    "Capital en riesgo ¿Desea continuar? (Y/N) \n"
            msg_result = input(msg)
            
            if (msg_result.lower()!='y') :
                mt5.shutdown()
                raise Exception(f"Usuario a desidido detener el probrama")
            else:
                print('Arranca')
            
        elif  account_info.trade_mode == mt5.ACCOUNT_TRADE_MODE_DEMO:
            print("*"*50)
            print('Es cuenta DEMO')
        else :
            print("*"*100)
            print('Es cuenta contest')
            
            
    def _check_algo_trading_enable(self)->None:
        """
            check if the algotrading is enabled on the platform
        """
        
        if not mt5.terminal_info().trade_allowed:
            mt5.shutdown()
            
            raise Exception(f"El trading algoritmico está desactivado, por favor activalo manualmente")
        
    def _add_symbols_to_marketwatch(self,symbols:list)->None:
        #1º comprobamos si el simbolo está visible en el marketwatch
        #Si no lo está lo añadimos.
        
        for symbol in symbols:
            if mt5.symbol_info(symbol) is None:
                print(f"No se ha podido añadir el symbol {symbol} al Marketwatch")
                continue
            
            if not mt5.symbol_info(symbol).visible:
                if not mt5.symbol_select(symbol, True):
                    print(f"No se ha podido añadir el symbol {symbol} al Marketwatch: {mt5.last_error()}")
                else:
                    print(f"El símbolo {symbol} se ha añadido con éxito al Marketwatch!" )
                    
            else :
                print(f"El símbolo {symbol} ya estaba en el Marketwatch")
                
    def _print_account_info(self)->None:
        """Recupera un objeto de tipo account info
            return dictionary
        """
        account_info=mt5.account_info()._asdict()
        print("*"*50)
        print(f"Account ID: {account_info['login']}")
        print(f"Name of trader: {account_info['name']}")
        print(f"Broker: {account_info['company']}")
        print(f"Server: {account_info['server']}")
        print(f"Leverage: {account_info['leverage']}")
        print(f"Currency: {account_info['currency']}")
        print(f"Balance: {account_info['balance']}")
        print("*"*50)   
        
    def connect(self)->bool:
        ...
    
    def disconnect(self)->bool:
        ...
    
    def get_account_info(self)->AccountInfo:
        account_info_dict = mt5.account_info()._asdict()
        account_info = AccountInfo()
        account_info.set_values(account_info_dict)
        
        return account_info

    
    
    def get_orders(self,symbol:str="",strategy_code:str="")->list[dict]:
        ...     
        
    
    
    def execute_market_order(self
                              ,order_event : OrderEvent,
                              magic_number:int)->None :
        
        if order_event.signal =='BUY':
            # type order Buy
            order_type = ORDER_TYPE_BUY    
        elif order_event.signal =="SELL":
            # type order Sell
            order_type = ORDER_TYPE_SELL    
        else: 
            raise  Exception(f"{Utils.dateprint()} - Error ORDER EXEC: the signal {order_event.signal} is not valid")
        
        
        market_order_request = {
            "action": TRADE_ACTION_DEAL,
            "symbol": order_event.symbol,
            "volume": order_event.volume,
            "sl": order_event.sl, #mt5.symbol_info_tick(symbol).ask-100*point,
            "tp": order_event.tp, #mt5.symbol_info_tick(symbol).ask+100*point,
            "type": order_type,
            "price": order_event.target_price ,#mt5.symbol_info(order_event.symbol).ask if order_type != mt5.ORDER_TYPE_SELL else mt5.symbol_info(order_event.symbol).bid,
            "deviation": 0,
            "magic": magic_number,
            "comment": self.platform_props.order_comment,
            "type_time": mt5.ORDER_TIME_GTC,
            # "type_filling": mt5.ORDER_FILLING_FOK,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        #send trade request to be executed
        result = mt5.order_send(market_order_request)
        
        #Check the result of the order
        if self._check_execution_status(result):
            #Generate the execution event and let's added to queue
            print(f"{Utils.dateprint()} - Market order {order_event.signal} for {order_event.symbol} with volumne {order_event.volume}: {result.comment}")
            self._create_and_put_execution_event(result)
            
        else : 
            print(f"{Utils.dateprint()} - There was an error in completing the market order {order_event.signal} for {order_event.symbol}: {result.comment}")
            
    def send_pending_order(self,order_event : OrderEvent,
                           magic_number:int=None)->None:
        
        
        #check if it's STOP or LIMIT
        if order_event.target_order == "STOP":
            order_type = mt5.ORDER_TYPE_BUY_STOP if order_event.signal == 'BUY' else mt5.ORDER_TYPE_SELL_STOP
        
        elif order_event.target_order=="LIMIT":
            order_type = mt5.ORDER_TYPE_BUY_LIMIT if order_event.signal == 'BUY' else mt5.ORDER_TYPE_SELL_LIMIT
        else: 
            raise  Exception(f"{Utils.dateprint()} - Error ORDER EXEC: the signal {order_event.target_order} is not valid ")
        
        
        pending_order_request = {
            "action": mt5.TRADE_ACTION_PENDING,
            "symbol": order_event.symbol,
            "volume": order_event.volume,
            "sl": order_event.sl, #mt5.symbol_info_tick(symbol).ask-100*point,
            "tp": order_event.tp, #mt5.symbol_info_tick(symbol).ask+100*point,
            "type": order_type,
            "price": order_event.target_price,
            "deviation": 0,
            "magic": magic_number,
            "comment": self.platform_props.order_comment,
            "type_time": mt5.ORDER_TIME_GTC,
            # "type_filling": mt5.ORDER_FILLING_FOK,
            "type_filling": mt5.ORDER_FILLING_IOC,    
        }
        
        # "put order pending"
        result = mt5.order_send(pending_order_request)
        
    def cancel_pending_order_by_ticket(self,ticket:int) ->None:
        #Let's get the order
        order  = mt5.orders_get(ticket=ticket)[0]
        if order is None:
            print(f"{Utils.dateprint()} - Error, Error ORDER EXEC: There is not order with the ticket {ticket}")
            return
        #Create trade_request to cancel pending order
        cancel_request  = {
            'action' : mt5.TRADE_ACTION_REMOVE,
            'order' : order.ticket,
            'symbol' : order.symbol
        }
        
        result  = mt5.order_send(cancel_request)
        
        #Check the result of the order
        if self._check_execution_status(result):
            #Generate the execution event and let's added to queue
            print(f"{Utils.dateprint()} - Pending order with ticket {ticket} for {position.symbol} with volumne {position.volume} was closed successfully")
            self._create_and_put_execution_event(result)
            
        else : 
            print(f"{Utils.dateprint()} - There was an error in closing the the pending order {ticket} for {position.symbol}: {result.comment}")
    
    def close_position_by_ticket(self, ticket:int)->None:
        
        position = mt5.positions_get(ticket=ticket)[0]
        if position is None :
            print(f"{Utils.dateprint()} - Error, Error ORDER EXEC: There is not position with the ticket {ticket}")
            return
        close_request = {
                'action': mt5.TRADE_ACTION_DEAL,
                'position' : position.ticket,
                'symbol' : position.symbol,
                'volume':position.volume,
                'price': mt5.symbol_info(position.symbol).ask if position.type == mt5.ORDER_TYPE_SELL else mt5.symbol_info(position.symbol).bid,
                'type' : mt5.ORDER_TYPE_BUY if position.type == mt5.ORDER_TYPE_SELL else mt5.ORDER_TYPE_SELL,
                # 'type_filling' : mt5.ORDER_FILLING_FOK,
                'type_filling' : mt5.ORDER_FILLING_IOC,
            }
        result = mt5.order_send(close_request)
            
        #Check the result of the order
        if self._check_execution_status(result):
            #Generate the execution event and let's added to queue
            print(f"{Utils.dateprint()} - Position with ticket {ticket} for {position.symbol} with volumne {position.volume} was closed successfully")
            self._create_and_put_execution_event(result)
            
        else : 
            print(f"{Utils.dateprint()} - There was an error in closing the the position {ticket} for {position.symbol }: {result.comment}")
            
            
    def close_strategy_long_position_by_symbol(self,symbol: str, magic_number:int=None)->None:
        
        #Get all positions opens in our strategy
        positions = self.get_strategy_open_positions(magic_number)
        for position in positions:
            if position.symbol == symbol and position.type==ORDER_TYPE_BUY:
                self.close_position_by_ticket(position.ticket)
                
    def close_strategy_short_position_by_symbol(self,symbol: str, magic_number:int=None)->None:
        
        #Get all positions opens in our strategy
        positions = self.get_strategy_open_positions(magic_number)
        for position in positions:
            if position.symbol == symbol and position.type==mt5.ORDER_TYPE_SELL:
                self.close_position_by_ticket(position.ticket)    
                
    def create_and_put_place_peding_order_event(self,
                                                    order_event:OrderEvent)->None:
        
        #Create pending order event
        place_peding_order_event=PlacedPendingOrderEvent(
                        symbol = order_event.symbol,
                        signal = order_event.signal,
                        target_order = order_event.target_order,
                        target_price  = order_event.target_price,
                        magic_number  = order_event.magic_number,
                        sl = order_event.sl,          #STOP LOSS
                        tp = order_event.tp,          #TAKE PROFIT
                        volume =order_event.volume
                            )
        
        self.event_queue.put(place_peding_order_event)
    
    def _check_execution_status(self, 
                                order_result  )->bool:
        
        if order_result.retcode ==mt5.TRADE_RETCODE_DONE:
            return True
        elif order_result.retcode == mt5.TRADE_RETCODE_DONE_PARTIAL:
            return True
        else: 
            return False
                
    def _create_and_put_execution_event(self, order_result) -> None:
        """
        Creates an execution event based on the order result and puts it into the events queue.

        Args:
            order_result (OrderResult): The result of the order execution.

        Returns:
            None
        """
        # Obtenemos la información del deal resultado de la ejecución de la orden usando la POSICIÓN a la que el deal pertenece (en lugar del ticket del propio deal),
        # ya que en LIVE el resultado del deal suele ser 0 si lo consultamos inmediatamente.
        #deal = mt5.history_deals_get(ticket=order_result.deal)[0]
        deal = None

        # Simulamos un fill_time usando el momento actual
        # fill_time = pd.to_datetime('now', unit='ms')
        fill_time = datetime.now()
        
        # Creamos un pequeño bucle para dar tiempo al servidor a que genere el deal, y definimos un máximo de 5 intentos
        for _ in range(5):
            # Esperamos 0.5 segundos
            time.sleep(0.5)
            try:
                deal = mt5.history_deals_get(position=order_result.order)[0]  # Usamos position en lugar de ticket
            except IndexError:
                deal = None
                
            if not deal:
                # Si no obtenemos el deal, vamos a guardar el fill time como "ahora" para tener una aproximación -> puedes modificarlo si lo consideras necesario
                # fill_time = pd.to_datetime('now', unit='ms')
                fill_time = datetime.now()
                continue
            else:
                break
        
        # Si pasado el bucle no hemos obtenido el deal, mostramos un mensaje de error
        if not deal:
            print(f"{Utils.dateprint()} - ORD EXEC: No se ha podido obtener el deal de la ejecución de la orden {order_result.order}, aunque probablemente haya sido ejecutada.")

        # Creamos el execution event
        execution_event = ExecutionEvent(symbol=order_result.request.symbol,
                                        signal=SignalType.BUY if order_result.request.type == mt5.DEAL_TYPE_BUY else SignalType.SELL,
                                        fill_price=order_result.price,
                                        fill_time=fill_time if not deal else pd.to_datetime(deal.time_msc, unit='ms'),
                                        volume=order_result.request.volume)
        
        # Colocar el execution event a la cola de eventos
        self.event_queue.put(execution_event)
        
    def _map_timeframe(self,timeframe:str)->int:
        timeframe_mapping = {
            '1min': TIMEFRAME_M1,
            '2min': TIMEFRAME_M2,                        
            '3min': TIMEFRAME_M3,                        
            '4min': TIMEFRAME_M4,                        
            '5min': TIMEFRAME_M5,                        
            '6min': TIMEFRAME_M6,                        
            '10min': TIMEFRAME_M10,                       
            '12min': TIMEFRAME_M12,
            '15min': TIMEFRAME_M15,
            '20min': TIMEFRAME_M20,                       
            '30min': TIMEFRAME_M30,                       
            '1h': TIMEFRAME_H1,                          
            '2h': TIMEFRAME_H2,                          
            '3h': TIMEFRAME_H3,                          
            '4h': TIMEFRAME_H4,                          
            '6h': TIMEFRAME_H6,                          
            '8h': TIMEFRAME_H8,                          
            '12h': TIMEFRAME_H12,
            '1d': TIMEFRAME_D1,                       
            '1w': TIMEFRAME_W1,                       
            '1M': TIMEFRAME_MN1,                       
            }   
        
        if not (tf := timeframe_mapping.get(timeframe))==None:
            return tf 
        else:
            raise Exception("Timeframe not valid")
        
    def get_latest_closed_bar(self,symbol: str,timeframe : str)->pd.Series:
        """Return last candle data from trading platform.

        Args:
            symbol (str): symbol used in trading platform
            timeframe (str): time from dictionary
                                   
        Returns:
            _type_: DataFrame with the last candle closed 
        """
        
        tf=self._map_timeframe(timeframe)
        from_pos = 1 #last candle closed ; 0 last candle in formation
        count = 1
        
        bars=mt5.copy_rates_from_pos(symbol,tf,from_pos,count)
        try : 
            if bars is None:
                print(f"The symbol {symbol} doesn't have data" )
                return pd.Series()
            bars = pd.DataFrame(bars)
            #Convert time column to datetime
            bars['time']=pd.to_datetime(bars['time'],unit='s')
            bars.set_index('time',inplace=True)
            bars.rename(columns={'tick_volume':'tickvol','real_volume':'vol'},inplace=True)
            bars = bars[['open','high','low','close','tickvol','vol','spread']]
        
        
        except Exception as e:
            print(f"It doesn't recovery the data from the last candle for {symbol} {timeframe}. MT5 Error {mt5.last_error()}, exception {e}")    
        else: 
            if bars.empty :
                #If dataframe is empty
                return pd.Series()
            else:
                return bars.iloc[-1]
            
    def get_lastest_close_bars(self,symbol:'str',timeframe:'str',num_bars:int=1)->pd.DataFrame:
        """Return last N candles data from mt5.

        Args:
            symbol (str): symbol used in mt5
            timeframe (str): time from dictionary
                    '1min': mt5.TIMEFRAME_M1,
                    '2min': mt5.TIMEFRAME_M2,                        
                    '3min': mt5.TIMEFRAME_M3,                        
                    '4min': mt5.TIMEFRAME_M4,                        
                    '5min': mt5.TIMEFRAME_M5,                        
                    '6min': mt5.TIMEFRAME_M6,                        
                    '10min': mt5.TIMEFRAME_M10,                       
                    '12min': mt5.TIMEFRAME_M12,
                    '15min': mt5.TIMEFRAME_M15,
                    '20min': mt5.TIMEFRAME_M20,                       
                    '30min': mt5.TIMEFRAME_M30,                       
                    '1h': mt5.TIMEFRAME_H1,                          
                    '2h': mt5.TIMEFRAME_H2,                          
                    '3h': mt5.TIMEFRAME_H3,                          
                    '4h': mt5.TIMEFRAME_H4,                          
                    '6h': mt5.TIMEFRAME_H6,                          
                    '8h': mt5.TIMEFRAME_H8,                          
                    '12h': mt5.TIMEFRAME_H12,
                    '1d': mt5.TIMEFRAME_D1,                       
                    '1w': mt5.TIMEFRAME_W1,                       
                    '1M': mt5.TIMEFRAME_MN1,                       
        Returns:
            _type_: DataFrame with the last candle closed  
        """
        tf=self._map_timeframe(timeframe)
        
        from_pos = 1 #last candle closed ; 0 last candle in formation
        count = num_bars if num_bars>0 else 1
        bars=mt5.copy_rates_from_pos(symbol,tf,from_pos,count)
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
            print(f"It doesn't recovery the data from the last candle for {symbol} {timeframe}. MT5 Error {mt5.last_error()}, exception {e}")    
        else: 
            if bars.empty :
                #If dataframe is empty
                return pd.DataFrame()
            else:
                return bars
    
    def get_latest_closed_bar(self,symbol: str,timeframe:str='1min')->pd.Series:
        """Return last candle data from mt5.

        Args:
            symbol (str): symbol used in mt5
            timeframe (str): time from dictionary
                    '1min': mt5.TIMEFRAME_M1,
                    '2min': mt5.TIMEFRAME_M2,                        
                    '3min': mt5.TIMEFRAME_M3,                        
                    '4min': mt5.TIMEFRAME_M4,                        
                    '5min': mt5.TIMEFRAME_M5,                        
                    '6min': mt5.TIMEFRAME_M6,                        
                    '10min': mt5.TIMEFRAME_M10,                       
                    '12min': mt5.TIMEFRAME_M12,
                    '15min': mt5.TIMEFRAME_M15,
                    '20min': mt5.TIMEFRAME_M20,                       
                    '30min': mt5.TIMEFRAME_M30,                       
                    '1h': mt5.TIMEFRAME_H1,                          
                    '2h': mt5.TIMEFRAME_H2,                          
                    '3h': mt5.TIMEFRAME_H3,                          
                    '4h': mt5.TIMEFRAME_H4,                          
                    '6h': mt5.TIMEFRAME_H6,                          
                    '8h': mt5.TIMEFRAME_H8,                          
                    '12h': mt5.TIMEFRAME_H12,
                    '1d': mt5.TIMEFRAME_D1,                       
                    '1w': mt5.TIMEFRAME_W1,                       
                    '1M': mt5.TIMEFRAME_MN1,                       
        Returns:
            _type_: DataFrame with the last candle closed 
        """
        tf=self._map_timeframe(timeframe)
        from_pos = 1 #last candle closed ; 0 last candle in formation
        count = 1
        bars=mt5.copy_rates_from_pos(symbol,tf,from_pos,count)
        try : 
            if bars is None:
                print(f"The symbol {symbol} doesn't have data" )
                return pd.Series()
            bars = pd.DataFrame(bars)
            #Convert time column to datetime
            bars['time']=pd.to_datetime(bars['time'],unit='s')
            bars.set_index('time',inplace=True)
            bars.rename(columns={'tick_volume':'tickvol','real_volume':'vol'},inplace=True)
            bars = bars[['open','high','low','close','tickvol','vol','spread']]
        
        
        except Exception as e:
            print(f"It doesn't recovery the data from the last candle for {symbol} {timeframe}. MT5 Error {mt5.last_error()}, exception {e}")    
        else: 
            if bars.empty :
                #If dataframe is empty
                return pd.Series()
            else:
                return bars.iloc[-1]
    
    def get_latest_closed_bars(self,symbol: str ,timeframe:str='1min',num_bars:int=1)->pd.DataFrame:
        """Return last N candles data from mt5.

        Args:
            symbol (str): symbol used in mt5
            timeframe (str): time from dictionary
                    '1min': mt5.TIMEFRAME_M1,
                    '2min': mt5.TIMEFRAME_M2,                        
                    '3min': mt5.TIMEFRAME_M3,                        
                    '4min': mt5.TIMEFRAME_M4,                        
                    '5min': mt5.TIMEFRAME_M5,                        
                    '6min': mt5.TIMEFRAME_M6,                        
                    '10min': mt5.TIMEFRAME_M10,                       
                    '12min': mt5.TIMEFRAME_M12,
                    '15min': mt5.TIMEFRAME_M15,
                    '20min': mt5.TIMEFRAME_M20,                       
                    '30min': mt5.TIMEFRAME_M30,                       
                    '1h': mt5.TIMEFRAME_H1,                          
                    '2h': mt5.TIMEFRAME_H2,                          
                    '3h': mt5.TIMEFRAME_H3,                          
                    '4h': mt5.TIMEFRAME_H4,                          
                    '6h': mt5.TIMEFRAME_H6,                          
                    '8h': mt5.TIMEFRAME_H8,                          
                    '12h': mt5.TIMEFRAME_H12,
                    '1d': mt5.TIMEFRAME_D1,                       
                    '1w': mt5.TIMEFRAME_W1,                       
                    '1M': mt5.TIMEFRAME_MN1,                       
        Returns:
            _type_: DataFrame with the last candle closed  
        """
        tf=self._map_timeframe(timeframe)
        
        from_pos = 1 #last candle closed ; 0 last candle in formation
        count = num_bars if num_bars>0 else 1
        bars=mt5.copy_rates_from_pos(symbol,tf,from_pos,count)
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
            print(f"It doesn't recovery the data from the last candle for {symbol} {timeframe}. MT5 Error {mt5.last_error()}, exception {e}")    
        else: 
            if bars.empty :
                #If dataframe is empty
                return pd.DataFrame()
            else:
                return bars
    def get_latest_tick(self,symbol:str)->dict:
        try:
            tick_info = TickInfo()
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol. MT5 Error {mt5.last_error()}") 
                return {}
            
        except Exception as exp:
            
            print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol . MT5 Error {mt5.last_error()}, exception {exp}")
        else:
            tick_info.set_values(tick._asdict())
            return tick_info
    
    
    def get_symbol_info(self, symbol:str)->SymbolInfo:
        symbol_info=SymbolInfo()
        
        try:
            symbol_info_dict = mt5.symbol_info(symbol)._asdict()
            symbol_info.set_values(symbol_info_dict)
            # info = mt5.symbol_info(symbol)
            # if symbol_info_dict is None:
            #     print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol. MT5 Error {mt5.last_error()}") 
            #     return {}
            

        except Exception as exp:
            
            print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol . MT5 Error {mt5.last_error()}, exception {exp}")
        else:
            return symbol_info
        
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
                
    def get_open_positions(self)->tuple:
    
        return mt5.positions_get()
    
    def get_strategy_open_positions(self ,magic_number: int = None)->tuple:
        
        positions = []  
        for position in mt5.positions_get():
            if position.magic == magic_number:
                positions.append(position)
        return tuple(positions)
    
    def get_number_of_open_positions_by_symbol(self,symbol: str) -> dict[str,int]:
        
        longs = 0
        shorts = 0
        for position in  mt5.positions_get(symbol=symbol):
            if position.type == mt5.ORDER_TYPE_BUY:
                longs +=1
            else: 
                shorts +=1
                
        return {'LONG':longs,'SHORT':shorts,'TOTAL':longs+shorts}
        
    def get_number_of_strategy_open_positions_by_symbol(self,symbol: str, magic_number: int)->dict[str,int]:
        
        longs = 0
        shorts = 0
        for position in  mt5.positions_get(symbol=symbol):
            if position.magic == magic_number:
                if position.type == mt5.ORDER_TYPE_BUY:
                    longs +=1
                else:
                    shorts +=1
                
        return {'LONG':longs,'SHORT':shorts,'TOTAL':longs+shorts}
    
    def get_symbol_index(self,symbol:str)->int:
        """
        Get the index of a symbol in the symbols list.
        """
        if symbol not in self.symbols:
            raise ValueError(f"The symbol {symbol} is not in the symbols list")
        return self.symbols.index(symbol)
