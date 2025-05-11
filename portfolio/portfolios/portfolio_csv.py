from portfolio.dominio.csv_format import CSVFormat
from portfolio.ports.portfolio_interface import IPortfolio
from portfolio.ports.portfolio_properties import CSVPortfolioProps
from portfolio.dominio.portfolio_line import PortfolioLine
import os
import polars as pl

class PortfolioCSV(IPortfolio):
    def __init__(self,props:CSVPortfolioProps):
        self.props:CSVPortfolioProps = props
        self.magic:int = props.magic_number
        self.schema_overrides = CSVFormat().scheme_overrides()

        if not os.path.exists(self.props.path) or self.props.new_portfolio_file:
            self._create_empty_csv(self.props.path,self.props.separator)
        else:   
            self.df = pl.read_csv(self.props.path,separator=self.props.separator)
        
        
    def _create_empty_csv(self,path:str,separator:str):
        self.df = pl.DataFrame(
            data=[],
            schema=self.schema_overrides
        )
        self.df.write_csv(path,separator=separator)
    
    def _read_csv(self):
        self.df = pl.read_csv(self.props.path,separator=self.props.separator,
                              schema_overrides=self.schema_overrides)
          
        
    def get_open_positions(self)->tuple:
        self._read_csv()
        
        return self.df.filter(pl.col("CloseTime")=="")
    
    def get_strategy_open_positions(self )->tuple:
        
        positions = []
        open_positions = self.get_open_positions()
        open_positions = open_positions.filter(pl.col("MagicNumber") == self.magic)
        # positions =  open_positions.to_numpy().tolist()
        positions =  open_positions.to_dicts()
        return positions
    
    def get_number_of_open_positions_by_symbol(self,symbol: str) -> dict[str,int]:
        
        open_positions = self.get_open_positions()
        longs = open_positions.filter(pl.col("Action") == 'buy').shape[0]
        shorts = open_positions.filter(pl.col("Action") == 'sell').shape[0]
                
        return {'LONG':longs,'SHORT':shorts,'TOTAL':longs+shorts}
        
    def get_number_of_strategy_open_positions_by_symbol(self,symbol: str)->dict[str,int]:
        
        open_positions = self.get_open_positions()
        longs = open_positions.filter((pl.col("Action") == 'buy') & (pl.col("MagicNumber") == self.magic)).shape[0]
        shorts = open_positions.filter((pl.col("Action") == 'sell') & (pl.col("MagicNumber") == self.magic)).shape[0]
                
        return {'LONG':longs,'SHORT':shorts,'TOTAL':longs+shorts}
        