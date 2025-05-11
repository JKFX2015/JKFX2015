from data_provider.data_provider import DataProvider
from ..interfaces.position_sizer_interface import IPositionSizing
from events.events import SignalEvent
from trading_platform.trading_platform import TradingPlatform


class MinSizePositionSizer(IPositionSizing):
    def __init__(self,trading_platform:TradingPlatform):
        self.TRADING_PLATFORM = trading_platform
        
    def size_signal(self, 
                    signal_event: SignalEvent ,
                    data_provider :DataProvider)->float:
        volume = self.TRADING_PLATFORM.get_min_volume(signal_event.symbol)
        if volume is not None:
            return volume
        else:
            print(f"Error ({__class__.__name__}): can't get the volume for {signal_event.symbol}")
            return 0.0
        
        
