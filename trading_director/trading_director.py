import queue
from typing import Dict,Callable
import time
# own modules
from data_provider.data_provider import DataProvider
from events.events import DataEvent, ExecutionEvent, OrderEvent, PlacedPendingOrderEvent,SignalEvent, SizingEvent
from notifications.notifications import NotificationService
from order_executor.order_executor import OrderExecutor
from position_sizer.position_sizer import PositionSizer
from signal_generator.interfaces.signal_generator_interface import ISignalGenerator

from risk_manager.risk_manager import RiskManager
from utils.utils import Utils



class TradingDirector():
    def __init__(self,events_queue:queue.Queue, 
                 data_provider: DataProvider, 
                 signal_generator : ISignalGenerator,
                 position_sizer: PositionSizer,
                 risk_manager : RiskManager,
                 order_executer : OrderExecutor,
                 notification_service : NotificationService):
        
        self.events_queue = events_queue
        #Module reference
        self.DATA_PROVIDER =data_provider
        #trading controller
        self.continue_traiding :bool = True
        
        self.SIGNAL_GENERATOR = signal_generator
        
        self.POSITION_SIZER = position_sizer
        
        self.RISK_MANAGER = risk_manager
        
        #Event handler dictionary
        self.event_handler : Dict[str,Callable] = {
            'DATA': self._handle_data_event,
            'SIGNAL' : self._handle_signal_event,
            'SIZING' :  self._handle_sizing_event,
            'ORDER' : self._handle_order_event,
            'EXECUTION' : self._handle_execution_event,
            'PENDING' : self._handle_pending_order_event,
        }
        self.ORDER_EXECUTOR = order_executer
        self.NOTIFICATIONS = notification_service
        if self.NOTIFICATIONS is not None:
            self.NOTIFICATIONS.send_notification(title=f"Strategy starting",
                                                 message=f"{Utils.dateprint()} -Starting strategy with magic number {self.ORDER_EXECUTOR.PORTFOLIO.magic}")
 
    def _handle_data_event(self, event: DataEvent):
        # handle event data
        print(f'{Utils.dateprint()} - New data recived for symbol {event.symbol}  - last close price {event.data.close} last datetime {event.data.name} ')
        self.SIGNAL_GENERATOR.generate_signal(event)
        
    def _handle_signal_event(self, event : SignalEvent):
        # handle event data
        print(f'{Utils.dateprint()} - New signal event recived for {event.signal} for symbol {event.symbol}')
        self.POSITION_SIZER.size_signal(event)
        
    def _handle_sizing_event(self, event :SizingEvent ):
        #
        print(f'{Utils.dateprint()} - New sizing event with volume {event.volume:.4f} recived for {event.signal} for symbol {event.symbol}')
        print(f'{Utils.dateprint()} - {event.sl} {event.target_price}')
        self.RISK_MANAGER.access_oder(sizing_event=event)
        
        
    def _handle_order_event(self,
                            event : OrderEvent):
        
        print(f"{Utils.dateprint()} - New order event recived with volume {event.volume:.4f} recived for {event.signal} for symbol {event.symbol}")
        self.ORDER_EXECUTOR.execute_order(event)
            
    def _handle_execution_event(self,
                                event : ExecutionEvent)->None:

        print(f"{Utils.dateprint()} - New Execution event recived {event.signal} for symbol {event.symbol} with volume {event.volume:.4f} with price {event.fill_price}")
        
        self._process_execution_or_pending_events(event)
        
        
    def _handle_pending_order_event(self,
                                     event : PlacedPendingOrderEvent) :
        
        print(f"{Utils.dateprint()} - New pending event recived {event.signal} for symbol {event.symbol} with volume {event.volume:.4f} with price {event.target_price}")
        
        self._process_execution_or_pending_events(event)
    
    def _process_execution_or_pending_events(self,event : ExecutionEvent | PlacedPendingOrderEvent)->None:
        #cofigo para mensajes de telegram
        # pass
        if self.NOTIFICATIONS is not None:
            if isinstance(event,ExecutionEvent):
                self.NOTIFICATIONS.send_notification(title=f"Market Order",
                                                     message=f"{Utils.dateprint()}- New Execution event recived {event.signal} for symbol {event.symbol} with volume {event.volume:.4f} with price {event.fill_price}")
            elif isinstance(event,PlacedPendingOrderEvent):
                self.NOTIFICATIONS.send_notification(title="Pending order",
                                                     message=f"{Utils.dateprint()} - New pending event recived {event.signal} for symbol {event.symbol} with volume {event.volume:.4f} with price {event.target_price}")
            
    def _handle_none_event(self,event):
        self.continue_traiding = False
        print(f"{Utils.dateprint()} ERROR : Null event recived ")
        
    def _handle_unknown_event(self,event):
        self.continue_traiding = False
        print(f"{Utils.dateprint()} ERROR : Unknow event recived ")
    
    def execute(self)->None:
        while self.continue_traiding:
            try:
                event = self.events_queue.get(block=False) #get the first event available
                
            except queue.Empty as qexp:
                self.DATA_PROVIDER.check_for_new_data()
            else: 
                if not event is None:
                    handler= self.event_handler.get(event.event_type,self._handle_unknown_event)
                    handler(event)
                else : 
                    self._handle_none_event(event=event)            

            time.sleep(0.01)
            
        print("FIN") 