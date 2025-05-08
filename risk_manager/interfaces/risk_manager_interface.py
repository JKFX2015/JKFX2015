from typing import Protocol

from events.events import  SizingEvent

class IRiskManager(Protocol):
    
    def access_oder(self,sizing_event:SizingEvent)->float|None:
        ...