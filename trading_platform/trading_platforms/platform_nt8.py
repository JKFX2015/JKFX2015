from datetime import datetime
import time
from queue import Queue
import pandas as pd
import os
from dotenv import load_dotenv,find_dotenv
import clr
import sys
import time
import sqlite3


from trading_platform.ports.tick_info import TickInfo
from events.events import DataEvent, ExecutionEvent, OrderEvent, SignalType
from trading_platform.ports.account_info import AccountInfo
from trading_platform.ports.symbol_info import SymbolInfo
from trading_platform.ports.tick_info import TickInfo
from trading_platform.ports.trading_platform_constants import *
from trading_platform.ports.trading_platform_interface import ITradingPlatform
from trading_platform.ports.trading_platform_properties import BaseTradingPlatformProps
from trading_platform.ports.trading_position_info import TradePosition
from utils.utils import Utils
import pandas as pd
from datetime import datetime
from typing import Dict
class OrderResult:
    def __init__(self,
                 symbol:str,
                 signal:SignalType,
                 fill_price:float,
                 fill_time:datetime,
                 volume:float):
        self.symbol = symbol    
        self.signal = signal
        self.fill_price = fill_price
        self.fill_time = fill_time
        self.volume = volume
        
        
        
class TradingPlatformNT8(ITradingPlatform):
    
    def __init__(self,
                 platform_props:BaseTradingPlatformProps,
                 event_queue:Queue):
        
        self.event_queue = event_queue
        self.platform_props = platform_props
        self.working_path = self.platform_props.working_path
        self.path = self.platform_props.path
        self.timeframes = self.platform_props.timeframes
        self.symbols = self.platform_props.symbols
        self.symbol_ids = self.platform_props.symbol_ids
        self.account_id = self.platform_props.account_id
        #Buscamos el archivo .env y cargamos los valores

        
        self._initialize_platform()
        #Account info
        self._print_account_info()
        #Añadimos simbolos al market watch
        self._add_symbols_to_marketwatch(self.symbols)
        #dictionary to save the last datetime from the last candle for every symbol.
        self.last_bar_datetime : Dict [str,datetime] = {symbol:datetime.min for symbol in self.symbols}
        
    def _ticks_to_datetime(self,ticks:int)->datetime:
        # Fecha base de .NET
        net_epoch = datetime.datetime(1, 1, 1)
        # Cada tick es 100 nanosegundos
        seconds = ticks / 10_000_000
        # Sumar los segundos a la fecha base
        return net_epoch + datetime.timedelta(seconds=seconds)
    
    
    def _map_timeframe(self,timeframe:str)->int:
        ...
                
        # if (tf:=timeframe_mapping.get(timeframe))!=None:
        #     return tf 
        # else:
        #     raise Exception("Timeframe not valid")   
         
    def _initialize_platform(self)->None:
        """
            initializes Platform.
              
            Raises:
                Exception: If there is any error while initializing the platform.
                
            return : 
                None
            
        """
        ninjatrader_path = self.platform_props.path
        sys.path.append(ninjatrader_path)
        clr.AddReference("NinjaTrader.Client")
        clr.AddReference("System.Core")
        from NinjaTrader.Client import Client
        from System import TimeSpan
        
        print("*"*50)
        client = Client()
        # Intentar conectar y explorar la API
        try:
            # client.SetUp(host, port)
            # Verificar si NinjaTrader está en ejecución
            if hasattr(client, "Connected") and client.Connected:
                print("Ya estás conectado a NinjaTrader")
                self.client = client
            else:
                print("Intentando conectar a NinjaTrader...")
        # client.TearDown()
        except Exception as e:
            print(f"Error: {str(e)}")
            self.client = None
   
    def _add_symbols_to_marketwatch(self,symbols:list)->None:
        try:
            if self.client is not None:
                print(f"Adding symbols to marketwatch: {symbols}")
                for symbol in symbols:
                    print(f"Subscribing to {symbol}")
                    self.client.UnsubscribeMarketData(symbol)
                    if self.client.SubscribeMarketData(symbol)==0 and self.get_symbol_info(symbol).ask >0:
                        print(f"Suscripto a {symbol}")
                    else:
                        raise Exception(f"Error al suscribirse a {symbol}")
                    time.sleep(0.2)
            else:
                print("No se ha podido conectar a la plataforma")
        except Exception as e:
            raise Exception(f"Error al añadir los símbolos al marketwatch: {e}")
       
           
    def _print_account_info(self)->None:
        """Recupera un objeto de tipo account info
            return dictionary
        """
        print("*"*50)
        if self.client is not None:
            print(f"Account ID: {self.platform_props.account_id}")
            print(f"Buying Power: {self.client.BuyingPower(self.platform_props.account_id)}")
            print(f"CashValue: {self.client.CashValue(self.platform_props.account_id)}")
            print(f"RealizedPnL: {self.client.RealizedPnL(self.platform_props.account_id)}")
            # print(f"Orders: {self.client.Orders(self.platform_props.account_id)}")
            
        else:
            print("No se ha podido conectar a la plataforma")
        print("*"*50)   

    def connect(self)->bool:
        ...
    
    def disconnect(self)->bool:
        ...
    
    def get_account_info(self)->AccountInfo:
        # conn = self._get_connection()
        # cursor = conn.cursor()
        # cursor.execute(f'SELECT * FROM Accounts where Name ="{self.platform_props.account_id}"')
        # account_info_sql = cursor.fetchone()
        # conn.close()
        account_info = AccountInfo()
        initial_cash = self.client.CashValue(self.platform_props.account_id)
        account_info.balance = initial_cash
        account_info.currency = "USD"
        account_info.equity = initial_cash 
        
        return account_info
    
    def get_orders(self,symbol:str="",strategy_code:str="")->list[dict]:
        raise Exception("Not implemented")
    
    
    def execute_market_order(self
                              ,order_event : OrderEvent,
                              magic_number:int)->None :
        
        if order_event.signal =='BUY':
            # type order Buy
            order_type = 'BUY'    
        elif order_event.signal =="SELL":
            # type order Sell
            order_type = 'SELL'
        else: 
            raise  Exception(f"{Utils.dateprint()} - Error ORDER EXEC: the signal {order_event.signal} is not valid")
        
        self.client.Command(
            "PLACE",
            self.account_id,
            order_event.symbol,
            order_type,
            int(order_event.volume),
            "MARKET", #orderType
            order_event.tp,  #limitPrice
            order_event.sl,  #stopPrice
            "GTC", #GTC ,DAY timeInForce
            "",  #OCO
            "", #order_id
            "", #strategy
            "" #strategy_id
        )
        time.sleep(1)
        new_order_id = self.client.Orders(self.account_id).split("|")[-1]
        #Check the result of the order
        
        order_result = OrderResult(symbol=order_event.symbol,
                                   signal=order_event.signal,
                                   fill_price=self.client.AvgFillPrice(new_order_id),
                                   fill_time=datetime.now(),
                                   volume=order_event.volume)
        
        if self._check_execution_status(new_order_id, order_result):
            #Generate the execution event and let's added to queue
            print(f"{Utils.dateprint()} - Market order {order_event.signal} for {order_event.symbol} with volumne {order_event.volume} order id {new_order_id}  ")
            self._create_and_put_execution_event(new_order_id, order_result)
            
        # else : 
            # print(f"{Utils.dateprint()} - There was an error in completing the market order {order_event.signal} for {order_event.symbol}: {result.comment}")
        
            # magic_number = "99944"
            sql_query1 = f"UPDATE Orders SET Name='{magic_number}' WHERE OrderId='{new_order_id}'"
            # sql_query2 = f"UPDATE Executions SET Name='{magic_number}' WHERE OrderId='{new_order_id}'"

            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                print(f"{Utils.dateprint()} - Ejecutando: {sql_query1}")
                cursor.execute(sql_query1)
                print(f"{Utils.dateprint()} - Filas modificadas en Orders: {cursor.rowcount}")
                conn.commit()
                print(f"{Utils.dateprint()} - Order updated successfully")
                
            except Exception as exp:
                print(f"{Utils.dateprint()} - Error updating the order name {exp} \n {sql_query1}")
                print(f"{Utils.dateprint()} - Revisa que el antivirus no este bloqueando la conexión a la base de datos")
                
            finally:
                conn.close()
        else:
            print(f"{Utils.dateprint()} - There was an error in completing the market order {order_event.signal} for {order_event.symbol}")

    def send_pending_order(self,order_event : OrderEvent,
                           magic_number:int=None)->None:
        
        raise Exception("Not implemented")
       

            
    def cancel_pending_order_by_ticket(self,ticket:int) ->None:
        raise Exception("Not implemented")
        
    
    def close_position_by_ticket(self, ticket:int)->None:
        
        conn = self._get_connection()
        cursor = conn.cursor()
        sql_query = f'SELECT OrderAction,Quantity,instrument FROM orders WHERE orderid= {ticket}'
        cursor.execute(sql_query)   
        order_info = cursor.fetchone()
        conn.close()
        if order_info is not None:
            if order_info[0] == 0 or order_info[0] == 1:
                order_type = 'SELL'
            else:
                
                order_type = 'BUY'
            symbol = [name for name in self.symbols if self.symbol_ids[self.symbols.index(name)] == order_info[2]][0]
            volume = order_info[1]
            self.client.Command(
                "CLOSEPOSITION",
                self.account_id,
                symbol,
                order_type,
                volume,
                "LIMIT", #orderType
                0.0,  #limitPrice
                0.0,  #stopPrice
                "GTC", #GTC ,DAY timeInForce
                "",  #OCO
                "", #order_id
                "", #strategy
                "" #strategy_id
            )
            
            print(f'{Utils.dateprint()} - Close position by ticket {ticket} -- review plaform!!!!')
            time.sleep(1)
            new_order_id = self.client.Orders(self.account_id).split("|")[-1]
            
            order_result = OrderResult(symbol=symbol,
                                   signal=order_type,
                                   fill_price=self.client.AvgFillPrice(new_order_id),
                                   fill_time=datetime.now(),
                                   volume=volume)
            #Check the result of the order
            if self._check_execution_status(new_order_id,order_result):
                #Generate the execution event and let's added to queue
                print(f"{Utils.dateprint()} - Market order {order_result.signal} for {order_result.symbol} with volumne {order_result.volume} order id {new_order_id}  ")
                self._create_and_put_execution_event(new_order_id,order_result)
            
            # else : 
                # print(f"{Utils.dateprint()} - There was an error in completing the market order {order_event.signal} for {order_event.symbol}: {result.comment}")
            
                
                sql_query1 = f"UPDATE orders SET Name='{self.platform_props.magic_number}' WHERE  OrderId='{new_order_id}'"
                try:
                    conn = self._get_connection()
                    cursor = conn.cursor()
                    cursor.execute(sql_query1)
                    conn.commit()
                except Exception as exp:
                    print(f"{Utils.dateprint()} - Error updating the order name {exp}")
                    print(f"{Utils.dateprint()} - Revisa que el antivirus no este bloqueando la conexión a la base de datos")
                    
                finally:
                    conn.close()
            else:
                print(f"{Utils.dateprint()} - There was an error in completing the market order {order_type} for {symbol}")
          
        else:
            raise Exception(f"{Utils.dateprint()} - Error ORDER EXEC: the order action is not valid")
        

            
    def close_strategy_long_position_by_symbol(self,symbol: str, magic_number:int=None)->None:
       
        position = self.get_number_of_strategy_open_positions_by_symbol(symbol,magic_number)
        
        
        # conn.close()
        if position is not None:
            volume = position['LONG']
            if volume > 0:
                self.client.Command(
                    "CLOSEPOSITION",
                    self.account_id,
                    symbol,
                    "SELL",
                    volume,
                    "MARKET", #orderType
                    0,  #limitPrice
                    0,  #stopPrice
                    "GTC", #GTC ,DAY timeInForce
                    "",  #OCO
                    "", #order_id
                    "", #strategy
                    "" #strategy_id
                )
                time.sleep(1)
                new_order_id = self.client.Orders(self.account_id).split("|")[-1]
                
                order_result = OrderResult(symbol=symbol,
                                   signal='SELL',
                                   fill_price=self.client.AvgFillPrice(new_order_id),
                                   fill_time=datetime.now(),
                                   volume=volume)
                #Check the result of the order
                if self._check_execution_status(new_order_id,order_result):
                    #Generate the execution event and let's added to queue
                    print(f"{Utils.dateprint()} - Market order SELL for {symbol} with volumne {order_result.volume} order id {new_order_id}  ")
                    self._create_and_put_execution_event(new_order_id,order_result)
                    
                # else : 
                    # print(f"{Utils.dateprint()} - There was an error in completing the market order {order_event.signal} for {order_event.symbol}: {result.comment}")
                
                    
                    sql_query1 = f"UPDATE Orders SET Name='{magic_number}' WHERE  OrderId='{new_order_id}'"
                    # sql_query2 = f'UPDATE Executions SET Name={magic_number} WHERE  OrderId={new_order_id};'
                    
                    
                    try:
                        conn = self._get_connection()
                        cursor = conn.cursor()
                        cursor.execute(sql_query1)
                        # time.sleep(0.1)
                        # cursor.execute(sql_query2)
                        conn.commit()
                    except Exception as exp:
                        print(f"{Utils.dateprint()} - Error updating the order name {exp}")
                        print(f"{Utils.dateprint()} - Revisa que el antivirus no este bloqueando la conexión a la base de datos")
                        
                    finally:
                        conn.close()
                else:
                    print(f"{Utils.dateprint()} - There was an error in completing the market order SELL for {symbol}")

            
        else:
            print(f'{Utils.dateprint()} - No se encontró una posición abierta para el símbolo {symbol} y el número de estrategia {magic_number}')
            
        
    def close_strategy_short_position_by_symbol(self,symbol: str, magic_number:int=None)->None:
        position = self.get_number_of_strategy_open_positions_by_symbol(symbol,magic_number)
        
        
        # conn.close()
        if position is not None:
            volume = position['SHORT']
            if volume > 0:
                self.client.Command(
                    "CLOSEPOSITION",
                    self.account_id,
                    symbol,
                    "BUY",
                    volume,
                    "MARKET", #orderType
                    0,  #limitPrice
                    0,  #stopPrice
                    "GTC", #GTC ,DAY timeInForce
                    "",  #OCO
                    "", #order_id
                    "", #strategy
                    "" #strategy_id
                )
                time.sleep(1)
                new_order_id = self.client.Orders(self.account_id).split("|")[-1]
                #Check the result of the order
                order_result = OrderResult(symbol=symbol,
                                   signal='BUY',
                                   fill_price=self.client.AvgFillPrice(new_order_id),
                                   fill_time=datetime.now(),
                                   volume=volume)
                if self._check_execution_status(new_order_id,order_result):
                    #Generate the execution event and let's added to queue
                    print(f"{Utils.dateprint()} - Market order BUY for {symbol} with volumne {order_result.volume} order id {new_order_id}  ")
                    self._create_and_put_execution_event(new_order_id,order_result)
                    
                # else : 
                    # print(f"{Utils.dateprint()} - There was an error in completing the market order {order_event.signal} for {order_event.symbol}: {result.comment}")
                
                    
                    sql_query1 = f"UPDATE Orders SET Name='{magic_number}' WHERE  OrderId='{new_order_id}'"
                    # sql_query2 = f'UPDATE Executions SET Name={magic_number} WHERE  OrderId={new_order_id};'
                    
                    
                    try:
                        conn = self._get_connection()
                        cursor = conn.cursor()
                        cursor.execute(sql_query1)
                        # time.sleep(0.1)
                        # cursor.execute(sql_query2)
                        conn.commit()
                    except Exception as exp:
                        print(f"{Utils.dateprint()} - Error updating the order name {exp}")
                        print(f"{Utils.dateprint()} - Revisa que el antivirus no este bloqueando la conexión a la base de datos")
                        
                    finally:
                        conn.close()
                else:
                    print(f"{Utils.dateprint()} - There was an error in completing the market order SELL for {symbol}")

            
        else:
            print(f'{Utils.dateprint()} - No se encontró una posición abierta para el símbolo {symbol} y el número de estrategia {magic_number}')
            
    def create_and_put_place_peding_order_event(self,
                                                    order_event:OrderEvent)->None:
        
        raise Exception("Not implemented")
        
    def _check_execution_status(self, 
                                order_id , order_result:OrderResult)->bool:
        
        order_filled = self.client.Filled(order_id)
        if order_filled == order_result.volume: 
        
            return True
        elif order_filled < order_result.volume and order_filled > 0:
            return False
        else: 
            return False
        

    def _create_and_put_execution_event(self, order_id, order_result:OrderResult) -> None:
        # """
        # Creates an execution event based on the order result and puts it into the events queue.

        # Args:
        #     order_result (OrderResult): The result of the order execution.

        # Returns:
        #     None
        # """
        # Obtenemos la información del deal resultado de la ejecución de la orden usando la POSICIÓN a la que el deal pertenece (en lugar del ticket del propio deal),
        # ya que en LIVE el resultado del deal suele ser 0 si lo consultamos inmediatamente.
        deal = None

        # Simulamos un fill_time usando el momento actual
        fill_time = datetime.now()
        
        # Creamos un pequeño bucle para dar tiempo al servidor a que genere el deal, y definimos un máximo de 5 intentos
        for _ in range(5):
            # Esperamos 0.5 segundos
            time.sleep(0.5)
          
            filled_order = self.client.Filled(order_id)
            if filled_order == order_result.volume:
                deal = True
        
                
            if not deal:
                # Si no obtenemos el deal, vamos a guardar el fill time como "ahora" para tener una aproximación -> puedes modificarlo si lo consideras necesario
                # fill_time = pd.to_datetime('now', unit='ms')
                fill_time = datetime.now()
                continue
            else:
                break
        
        
        # Si pasado el bucle no hemos obtenido el deal, mostramos un mensaje de error
        if filled_order == order_result.volume:
            print(f"{Utils.dateprint()} - ORD EXEC: Se ha completado la orden con volumen {filled_order} de {order_result.volume}")
            
        execution_event = ExecutionEvent(symbol=order_result.symbol,
                signal=order_result.signal,
                fill_price=order_result.fill_price,
                fill_time=fill_time if not deal else order_result.fill_time,
                volume=order_result.volume)
        
        # Colocar el execution event a la cola de eventos
        self.event_queue.put(execution_event)
          
    def get_latest_closed_bar(self,symbol: str,timeframe:str='1min')->pd.Series:
        
        pass
    def get_latest_closed_bars(self,symbol: str ,timeframe:str='1min',num_bars:int=1)->pd.DataFrame:
      
        pass
    def get_latest_tick(self,symbol:str)->dict:
        try:
            tick_info = TickInfo()
            tick_info.bid = self.client.MarketData(symbol,1)
            tick_info.ask = self.client.MarketData(symbol,2)
            tick_info.last = self.client.MarketData(symbol,0)
            return tick_info
        except Exception as exp:
            print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol . NT8 Error  exception {exp}")
        

    def _get_connection(self)->sqlite3.Connection:
        return sqlite3.connect(os.path.join(self.working_path,'db', "NinjaTrader.sqlite"))
    
    def _get_point_value(self, symbol_id:int)->float:

        
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT PointValue FROM MasterInstruments where ID IN (SELECT masterinstrument FROM Instruments WHERE id = ?)", (symbol_id,))
        point_value = cursor.fetchone() 
        conn.close()
        return point_value[0]
    
    def _get_tick_size(self, symbol_id:int)->float:
        conn = sqlite3.connect(os.path.join(config["working_path"],'db', "NinjaTrader.sqlite"))
        
        
        cursor = conn.cursor()
        cursor.execute("SELECT TickSize FROM MasterInstruments where ID IN (SELECT masterinstrument FROM Instruments WHERE id = ?)", (symbol_id,))
        tick_size = cursor.fetchone() 
        conn.close()
        return tick_size[0]
    def _get_symbol_description(self, symbol_id:str)->str:
        
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Description FROM MasterInstruments where ID IN (SELECT masterinstrument FROM Instruments WHERE id = ?)", (symbol_id,))
        description = cursor.fetchone() 
        conn.close()
        return description[0]
    
    def get_symbol_info(self, symbol:str)->SymbolInfo:
        symbol_info=SymbolInfo()
        
        try:
            symbol_info.name = symbol
            symbol_id = self.symbol_ids[self.symbols.index(symbol)]
            
            
            
            symbol_info.timeframe = self.timeframes[self.symbols.index(symbol)]
            symbol_info.bid = self.client.MarketData(symbol,1)
            symbol_info.ask = self.client.MarketData(symbol,2)
            symbol_info.last = self.client.MarketData(symbol,0)
            
            symbol_info.isin = f"{symbol_id}"
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT Description,PointValue,TickSize FROM MasterInstruments where ID IN (SELECT masterinstrument FROM Instruments WHERE id = ?)", (symbol_id,))
            
            description,point_value,tick_size = cursor.fetchone() 
            conn.close()
            
            
            symbol_info.point =point_value
            symbol_info.description = description
            symbol_info.trade_contract_size = tick_size
            
            

        except Exception as exp:
            
            print(f"The symbol {symbol} doesn't exist or it is not posible to get information from symbol . NT8 Error  exception {exp}")
        else:
            return symbol_info

    def check_for_new_data(self)->None:
        
        raise Exception("check_for_new_data - Not implemented")
    
    def get_open_positions(self)->tuple:
        """
        0  548297723 2020-03-18 15:00:55     1      0   548297723       3    0.01     1.09301  1.11490  1.06236        1.10104 -0.10   -8.03  EURUSD 
        """        
        # return mt5.positions_get()
        sql_query = f"SELECT SUM(filled),orderAction,instrument FROM Orders where  account = (SELECT id FROM accounts WHERE name ={self.platform_props.account_id}) GROUP BY orderAction,Instrument ORDER BY instrument "

        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(sql_query)
        positions = cursor.fetchone()
        conn.close()
        
        
        instruments_id = list[set([pos[2] for pos in positions])]
      
                    
        # for position in positions:
        
        trading_positions = []
        # for instrument_id in instruments_id:
        #     for position in positions:
                
        #         if position[2] == instrument_id:
                    
                    
            
            
        # if position_buy is None:
        # trading_position = TradePosition()
        # if position is None:
        #     trading_position.type = 0
        # else:
        #     if position[0] > 0:
        #         trading_position.type = 1
        #         trading_position.volume = position[0]
        #     elif position[0] < 0:
        #         trading_position.type = 2
        #         trading_position.volume = -position[0]
        #     else:
        #         trading_position.type = 0
        #         trading_position.time = position[1]
        #     trading_position.symbol = symbol
        #     trading_position.price_open = position[2]

        return trading_position
            
            
            
    def get_strategy_open_positions(self ,magic_number: int = None)->tuple:
        
        sql_query = f"SELECT position,Time,Price,Quantity,Instrument from executions  WHERE Name = {magic_number} order by id desc LIMIT 1"
        # print(sql_query)
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(sql_query)
        position = cursor.fetchone()
        conn.close()
        trading_positions = []
        trading_position = TradePosition()
        if position is None:
            return trading_positions
        else:
            if position[0] > 0:
                trading_position.type = 1
                trading_position.volume = position[0]
            elif position[0] < 0:
                trading_position.type = 2
                trading_position.volume = -position[0]
            else:
                trading_position.type = 0
                trading_position.time = position[1]
            trading_position.symbol = self.symbols[self.symbol_ids.index(position[4])]
            trading_position.price_open = position[2]
        trading_positions.append(trading_position)
        return trading_positions

    def get_number_of_open_positions_by_symbol(self,symbol: str) -> dict[str,int]:
        
        symbol_id = self.symbol_ids[self.symbols.index(symbol)]
        sql_query = f"SELECT position from executions  WHERE Instrument = {symbol_id} order by id desc LIMIT 1"
        # print(sql_query)
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(sql_query)
        position = cursor.fetchone()
        conn.close()
        
        if position is None:
            return {'LONG':0,'SHORT':0,'TOTAL':0}
        elif position[0] ==0:
            return {'LONG':0,'SHORT':0,'TOTAL':0}
        elif position[0] > 0:
            return {'LONG':position[0],'SHORT':0,'TOTAL':position[0]}
        else:
            return {'LONG':0,'SHORT':-position[0],'TOTAL':-position[0]}
        
        
    def get_number_of_strategy_open_positions_by_symbol(self,symbol: str, magic_number: int)->dict[str,int]:
        
        longs = 0
        shorts = 0
        symbol_id = self.symbol_ids[self.symbols.index(symbol)]
        # print(
        
        sql_query_buy = f"SELECT sum(Filled) AS filled FROM Orders WHERE Instrument = {symbol_id} AND name= {magic_number} AND filled>=1 and OrderAction <=1 "
        sql_query_sell = f"SELECT sum(Filled) AS filled FROM Orders WHERE Instrument = {symbol_id} AND name= {magic_number} AND filled>=1 and OrderAction >1 "
        
        # print(sql_query)
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(sql_query_buy)
        position_buy = cursor.fetchone()
        cursor.execute(sql_query_sell)
        position_sell = cursor.fetchone()
        conn.close()
        
        
        if position_buy[0] is None:
            longs = 0
        else:
            longs = position_buy[0]
            
        if position_sell[0] is None:
            shorts = 0
        else:
            shorts = position_sell[0]
        total = longs-shorts
        if total == 0:
            return {'LONG':0,'SHORT':0,'TOTAL':0}
        if total >0:
            return {'LONG':abs(total),'SHORT':0,'TOTAL':abs(total)}
        else:
            return {'LONG':0,'SHORT':abs(total),'TOTAL':abs(total)}
    
          
    def get_symbol_index(self,symbol:str)->int:
        # """
        # Get the index of a symbol in the symbols list.
        # """
        raise Exception("Not implemented")
        return self.symbols.index(symbol)
        # if symbol not in self.symbols:
        #     raise ValueError(f"The symbol {symbol} is not in the symbols list")
        # return self.symbols.index(symbol)
        # pass
    
    
