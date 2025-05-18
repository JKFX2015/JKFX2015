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

class NT8PlatformProps(BaseTradingPlatformProps):
    host : str
    port : int
    path : str
    account : str
    timeout : int
    symbols : list[str]
    timeframes : list[str]