class TradePosition:
    ticket:int
    time:int
    time_msc:int
    time_update:int
    time_update_msc:int
    type:int
    magic:int   
    identifier:int
    reason:int
    volume:float
    price_open:float
    sl:float
    tp:float
    price_current:float 
    swap:float
    profit:float
    symbol:str
    comment:str
    external_id:str
    
    def __init__(self):
        self.ticket=0
        self.time=0
        self.time_msc=0
        self.time_update=0
        self.time_update_msc=0
        self.type=0
        self.magic=0
        self.identifier=0
        self.reason=0
        self.volume=0.0
        self.price_open=0.0
        self.sl=0.0
        self.tp=0.0
        self.price_current=0.0
        self.swap=0.0
        self.profit=0.0
        self.symbol=''
        self.comment=''
        self.external_id=''
    
    def set_values(self,values:dict)->None:
        for key,value in values.items():
            setattr(self,key,value)
            
            
