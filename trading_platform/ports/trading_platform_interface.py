from typing import Protocol


class ITradingPlatform(Protocol):
    def connect(self)->bool:
        ...
    
    def disconnect(self)->bool:
        ...
        
    def get_account_info(self)->dict:
        ...
    
    def get_symbol_info(self,symbol:str)->dict:
        ...
    
    def get_orders(self,symbol:str="",strategy_code:str="")->list[dict]:
        ...
    
    def get_latest_tick(self,symbol:str)->dict:
        ...
    # def get_min_volume(self,symbol:str)->float:
    #     ...
    
    # def get_max_volume(self,symbol:str)->float:
    #     ...

