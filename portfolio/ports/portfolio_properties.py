from pydantic import BaseModel

class BasePortfolioProps(BaseModel):
    pass

class CSVPortfolioProps(BasePortfolioProps):
    path: str
    separator: str
    new_portfolio_file: bool = False
    magic_number: int
    
class MT5PortfolioProps(BasePortfolioProps):
    magic_number: int
    
