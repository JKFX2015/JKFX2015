from pydantic import BaseModel

# class SymbolProps(BaseModel):
#     name : str
#     timeframe : str
    
    

class BaseTradingPlatformProps(BaseModel):
    pass

class MT5PlatformProps(BaseTradingPlatformProps):
    server : str
    path : str
    login : int
    password : str
    timeout : int
    portable : bool
    symbols : list[str]
    timeframes : list[str]
    order_comment : str = "FWK Market Order"

class NT8PlatformProps(BaseTradingPlatformProps):
    host : str
    port : int
    path : str
    working_path : str
    account_id : str
    timeout : int
    symbols : list[str]
    timeframes : list[str]
    symbol_ids : list[int]
    order_comment : str = "FWK Market Order"