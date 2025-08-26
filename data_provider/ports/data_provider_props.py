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


class RabbitMQDataProviderProps(BaseDataProviderProps):
    host: str = "localhost"
    port: int = 5672
    username: str = "guest"
    password: str = "guest"
    exchange: str = "nt8_prices"
    queue_name: str = "nt8_price_queue"
    symbols: list[str]
    timeframes: list[str]


class FileReaderDataProviderProps(BaseDataProviderProps):
    file_path: str
    symbols: list[str]
    timeframes: list[str]
