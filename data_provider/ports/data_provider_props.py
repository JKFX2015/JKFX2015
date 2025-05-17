from datetime import datetime
from pydantic import BaseModel


class BaseDataProviderProps(BaseModel):
    pass

    
class MT5DataProviderProps(BaseDataProviderProps):
    server : str
    path : str
    login : int
    password : str
    timeout : int
    portable : bool
    symbols : list[str]
    timeframes : list[str]
