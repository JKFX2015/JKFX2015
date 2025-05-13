from datetime import datetime
from pydantic import BaseModel


class BaseDataProviderProps(BaseModel):
    pass

    
class MT5DataProviderProps(BaseDataProviderProps):
    symbols: list[str]
    timeframe: str
