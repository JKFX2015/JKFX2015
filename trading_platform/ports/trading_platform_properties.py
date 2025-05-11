from pydantic import BaseModel



class BaseTradingPlatformProps(BaseModel):
    pass

class MT5PlatformProps(BaseTradingPlatformProps):
    server : str
    path : str
    login : int
    password : str
    timeout : int
    portable : bool
    symbol_list : list[str]
    
class MockTradingPlatformProps (BaseTradingPlatformProps):
    pass
    