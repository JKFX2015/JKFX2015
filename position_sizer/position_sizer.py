

from queue import Queue

from data_provider.data_provider import DataProvider
from events.events import SignalEvent, SizingEvent
from trading_platform.trading_platform import TradingPlatform
from .interfaces.position_sizer_interface import IPositionSizing
from .position_sizers.fix_size_position_sizer import FixSizePositionSizer
from .position_sizers.min_size_position_sizer import MinSizePositionSizer
from .position_sizers.risk_pct_position_sizer import RiskPctPositionSizer
from .properties.position_sizer_properties import BaseSizerProps, FixedSizingProps, MinSizingProps, RiskPctSizingProps

"""
Position sizer service

"""
class PositionSizer(IPositionSizing):
    
    def __init__(self, 
                 event_queue:Queue , 
                 sizing_properties:BaseSizerProps,
                 data_provider : DataProvider,
                 trading_platform:TradingPlatform):
        self.event_queue  = event_queue
        self.DATA_PROVIDER  = data_provider
        self.TRADING_PLATFORM = trading_platform
        self.position_sizing_method = self._get_position_sizing_method(sizing_properties)
         
        
    def _get_position_sizing_method(self,
                                    sizing_props : BaseSizerProps)->IPositionSizing:
        """
        Depending on the properties, returns an instance of the Position Sizer.

        Args:
            sizing_props (_type_): _description_

        Returns:
            IPositionSizing: _description_
        """
        if isinstance(sizing_props,MinSizingProps):
            return  MinSizePositionSizer(trading_platform=self.TRADING_PLATFORM)
        
        elif isinstance(sizing_props,FixedSizingProps):
            return FixSizePositionSizer(properties=sizing_props,trading_platform=self.TRADING_PLATFORM)
        
        elif isinstance(sizing_props,RiskPctSizingProps):
            return RiskPctPositionSizer(properties=sizing_props,trading_platform=self.TRADING_PLATFORM)
        else: 
            raise Exception (f"ERROR : Sizing method unknown: {sizing_props}")
        
    def _create_and_put_sizing_event(self, 
                                     signal_event:SignalEvent,
                                     volume: float)->None:
        
        
        sizing_event  = SizingEvent(symbol=signal_event.symbol,
                                    signal=signal_event.signal,
                                    target_order = signal_event.taget_order,
                                    target_price=signal_event.target_price,
                                    magic_number=signal_event.magic_number,
                                    sl= signal_event.sl,
                                    tp = signal_event.tp,
                                    volume=volume)
        
        
        #put sizing_Event on the queue
        self.event_queue.put(sizing_event)
           
    def size_signal(self, signal_event: SignalEvent) -> None:
        #get the volume from the sizing selected
        volume = self.position_sizing_method.size_signal(
                                                        signal_event=signal_event,
                                                        data_provider=self.DATA_PROVIDER)
        
               
        # we can check the volume
        if volume < self.TRADING_PLATFORM.get_symbol_info(signal_event.symbol).volume_min:
            print(f"Error : the volumen {volume} is less than the minimun volume allowed for the symbol {signal_event.symbol}")
            return None
        
        self._create_and_put_sizing_event(signal_event=signal_event,volume=volume)
        
        #put the sizing_event in the queue
        