from data_provider.data_provider import DataProvider
from ..interfaces.position_sizer_interface import IPositionSizing
from events.events import SignalEvent
import  MetaTrader5  as mt5


class MinSizePositionSizer(IPositionSizing):
    def size_signal(self, 
                    signal_event: SignalEvent ,
                    data_provider :DataProvider)->float:
        volume = mt5.symbol_info(signal_event.symbol).volume_min
        if volume is not None:
            return volume
        else:
            print(f"Error ({__class__.__name__}): can't get the volume for {signal_event.symbol}")
            return 0.0
        
        
