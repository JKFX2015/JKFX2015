from datetime import datetime
import pandas as pd
from asyncio import Queue

from events.events import ExecutionEvent, PlacedPendingOrderEvent,OrderEvent, SignalType
from portfolio.portfolio_back import Portfolio
import MetaTrader5 as mt5

from utils.utils import Utils
import time
import pandas  as pd

class OrderExecutor():
    
    def __init__(self, 
                 event_queue : Queue,
                 portfolio : Portfolio) -> None:
        
        
        self.event_queue  = event_queue
        self.PORTFOLIO  =portfolio

    def execute_order(self,
                        order_event : OrderEvent)->None:

        if order_event.target_order == 'MARKET':
            self._execute_market_order(order_event=order_event)
        else: 
            #call method pending orders
            self._send_pending_order(order_event=order_event)
    
    
        
    def _execute_market_order(self
                              ,order_event : OrderEvent)->None :
        
        if order_event.signal =='BUY':
            # type order Buy
            order_type = mt5.ORDER_TYPE_BUY    
        elif order_event.signal =="SELL":
            # type order Sell
            
            order_type = mt5.ORDER_TYPE_SELL    
            
        else: 
            raise  Exception(f"{Utils.dateprint()} - Error ORDER EXEC: the signal {order_event.signal} is not valid")
        
        
        market_order_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": order_event.symbol,
            "volume": order_event.volume,
            "sl": order_event.sl, #mt5.symbol_info_tick(symbol).ask-100*point,
            "tp": order_event.tp, #mt5.symbol_info_tick(symbol).ask+100*point,
            "type": order_type,
            "price": order_event.target_price ,#mt5.symbol_info(order_event.symbol).ask if order_type != mt5.ORDER_TYPE_SELL else mt5.symbol_info(order_event.symbol).bid,
            "deviation": 0,
            "magic": self.PORTFOLIO.magic,
            "comment": "FWK Market Order",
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
            
    def _send_pending_order(self,order_event : OrderEvent)->None:
        
        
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
            "magic": self.PORTFOLIO.magic,
            "comment": "FWK Market Order",
            "type_time": mt5.ORDER_TIME_GTC,
            # "type_filling": mt5.ORDER_FILLING_FOK,
            "type_filling": mt5.ORDER_FILLING_IOC,    
        }
        
        # "put order pending"
        result = mt5.order_send(pending_order_request)
        
        #Check the result of the order
        if self._check_execution_status(result):
            #Generate the execution event and let's added to queue
            print(f"{Utils.dateprint()} - Pending order {order_event.signal} for {order_event.symbol} with volumne {order_event.volume} put in {order_event.target_price}: {result.comment}")
            #Create and put the pending event in queue
            self._create_and_put_place_peding_order_event(order_event)
            
            
        else : 
            print(f"{Utils.dateprint()} - There was an error in completing the pending order {order_event.signal} {order_event.target_order} for {order_event.symbol}: {result.comment}")
    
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
            print(f"{Utils.dateprint()} - There was an error in closing the the position {ticket} for {position.symbol}: {result.comment}")
        
    def close_strategy_long_position_by_symbol(self,symbol: str)->None:
        
        #Get all positions opens in our strategy
        positions = self.PORTFOLIO.get_strategy_open_positions()
        for position in positions:
            if position.symbol == symbol and position.type==mt5.ORDER_TYPE_BUY:
                self.close_position_by_ticket(position.ticket)
                
    def close_strategy_short_position_by_symbol(self,symbol: str)->None:
        
        #Get all positions opens in our strategy
        positions = self.PORTFOLIO.get_strategy_open_positions()
        for position in positions:
            if position.symbol == symbol and position.type==mt5.ORDER_TYPE_SELL:
                self.close_position_by_ticket(position.ticket)    
                
    def _create_and_put_place_peding_order_event(self,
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
    
    
    
    # def _create_and_put_execute_event(self, order_result)->None:
        
    #     deal = mt5.history_deals_get(ticket=order_result.deal)[0]
        
        
    #     execution_event = ExecutionEvent(symbol=deal.symbol,
    #                                         signal=SignalType.BUY if deal.type==mt5.DEAL_TYPE_BUY else SignalType.SELL,
    #                                         fill_price=deal.price,
    #                                         fill_time=pd.to_datetime(deal.time_msc,unit='ms'),
    #                                         volume=deal.volume                                        
    #                                     )
                                            
    #     # put the execution event in the event queue
                        
    #     self.event_queue.put(execution_event)