


class TickInfo:
    """
    TickInfo is a class that contains the information of a tick.
    """
    time:int
    bid:float
    ask:float
    last:float
    volume:int
    time_msc:int
    flags:int
    volume_real:float
    
    
    def __init__(self):
        self.time=0
        self.bid=0.0
        self.ask=0.0
        self.last=0.0
        self.volume=0
        self.time_msc=0
        self.flags=0
        self.volume_real=0.0
        
    def set_values(self,values:dict)->None:
        for key, value in values.items():
            if hasattr(self, key):
                setattr(self, key, value)
        return self