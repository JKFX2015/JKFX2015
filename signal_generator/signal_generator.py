from queue import Queue

from data_provider.data_provider import DataProvider
from events.events import DataEvent, SignalEvent
from order_executor.order_executor import OrderExecutor
from portfolio.portfolio_back import Portfolio
from signal_generator.interfaces.signal_generator_interface import ISignalGenerator
from signal_generator.properties.signal_generator_properties import BaseSignalProps, MACrossoverProps, PasantiasProps,RSIMRProps

from signal_generator.signals.signal_ma_crossover import SignalMACrossover
from signal_generator.signals.signal_pasantias import SignalPasantias
from signal_generator.signals.signal_rsi_mr import SignalRSI

"""Signal generator service """

class SignalGenerator(ISignalGenerator):
    
    def __init__(self,
                 events_queue: Queue,
                 data_provider: DataProvider,
                 portfolio: Portfolio,
                 order_executor : OrderExecutor,
                 signal_properties : BaseSignalProps) -> None:
        
        self.events_queue= events_queue
        self.DATA_PROVIDER = data_provider
        self.PORTFOLIO = portfolio
        self.ORDER_EXECUTOR = order_executor
        self.signal_generator_method = self._get_signal_generator_method(signal_properties)
    
    
    def _get_signal_generator_method(self,signal_properties: BaseSignalProps)->ISignalGenerator:
        
        if isinstance(signal_properties,MACrossoverProps):
            return SignalMACrossover(signal_properties)
        
        elif isinstance(signal_properties,RSIMRProps):
            return SignalRSI(signal_properties)    
        
        elif isinstance(signal_properties,PasantiasProps):
            return SignalPasantias(signal_properties)
        else: 
            raise Exception (f"ERROR : Signal method unknown: {signal_properties}")        
    
    def generate_signal(self, 
                        data_event: DataEvent) ->  None:
            
        #Get signal event from in logic
        signal_event = self.signal_generator_method.generate_signal(data_event,
                                                     self.DATA_PROVIDER,
                                                     self.PORTFOLIO,
                                                     self.ORDER_EXECUTOR)
        if not signal_event is None:
            self.events_queue.put(signal_event)   
        