

from pydantic import BaseModel
from datetime import datetime


class PortfolioLine(BaseModel):
    symbol: str
    ticket: str
    magic: str
    type: str #1 buy -1 sell 0 no position
    open_time: datetime
    open_price: float
    close_time: datetime
    close_price: float
    volume: float
    profit: float
    commission: float
    swap: float
    reason: str
    comment: str

