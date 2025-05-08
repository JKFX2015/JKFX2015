

from data_provider.data_provider import DataProvider
from events.events import SignalEvent
from position_sizer.interfaces.position_sizer_interface import IPositionSizing
from position_sizer.properties.position_sizer_properties import FixedSizingProps


class FixSizePositionSizer(IPositionSizing):
    def __init__(self,properties : FixedSizingProps) -> None:
        self.fix_volume = properties.volume
    
    def size_signal(self, signal_event: SignalEvent, data_provider: DataProvider) -> float:
        #get fix position
        if self.fix_volume >= 0.0 :
            return self.fix_volume
        else :
            return 0
        