from datetime import datetime
from pydantic import BaseModel

class BaseDataProviderProps(BaseModel):
    pass

class MTCSVDataProviderProps(BaseDataProviderProps):
    path: str
    symbol: str
    timeframe: str
    separator: str
    start_date: datetime =None
    end_date: datetime = None
    mt_version: str
    
    
class MT5DataProviderProps(BaseDataProviderProps):
    symbol_list: list[str]
    timeframe: str