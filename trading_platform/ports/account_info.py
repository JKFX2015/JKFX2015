class AccountInfo:
    login:str
    trade_mode:int
    leverage:int
    limit_orders:int
    # margin_so_mode:int
    trade_allowed:bool
    trade_expert:bool
    margin_mode:int
    currency_digits:int
    # fifo_close:bool
    balance:float
    credit:float
    profit:float
    equity:float
    margin:float
    margin_free:float
    margin_level:float
    margin_so_call:float
    margin_so_so:float
    margin_initial:float
    margin_maintenance:float
    assets:float
    liabilities:float
    commission_blocked:float
    server:str
    currency:str
    company:str
    
    def __init__(self):
        
        self.login=''
        self.trade_mode=0
        self.leverage=100
        self.limit_orders=200
        self.margin_so_mode=0
        self.trade_allowed=True
        self.trade_expert=True
        self.margin_mode=2
        self.currency_digits=2
        self.fifo_close=False
        self.balance=0.0
        self.credit=0.0
        self.profit=0.0
        self.equity=0.0
        self.margin=0.0
        self.margin_free=0.0
        self.margin_level=0.0
        self.margin_so_call=50.0
        self.margin_so_so=30.0
        self.margin_initial=0.0
        self.margin_maintenance=0.0
        self.assets=0.0
        self.liabilities=0.0
        self.commission_blocked=0.0
        self.server=''
        self.currency=''
        self.company=''
        
    def set_values(self,values:dict)->None:
        for key, value in values.items():
            if hasattr(self, key):
                setattr(self, key, value)
        return self