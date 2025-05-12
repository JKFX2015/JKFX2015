from enum import Enum
import queue
import polars as pl
from data_provider.ports.data_provider_interface import IDataProvider
from data_provider.ports.data_provider_props import BaseDataProviderProps
from events.events import DataEvent

class MT_type(dict):
    MT5 : str = "MT5"
    MT4 : str = "MT4"

class DataProviderMTCSV(IDataProvider):
    def __init__(self,events_queue:queue.Queue, props: BaseDataProviderProps):
        
        self.events_queue = events_queue
        self.props = props
        self.path = props.path
        self.symbol = props.symbol
        self.timeframe = props.timeframe
        self.mt_version = props.mt_version
        if not (self.mt_version == MT_type.MT5 or self.mt_version == MT_type.MT4):
            raise ValueError("Invalid MT version")
        
        self.df = self.process_df()
        self.index_position = 0
        self.spread_mean=self.df['spread'].mean()
        
        
    def process_df(self,symbol:str=None)->pl.DataFrame:
        type_data= self._get_type_data()
        
        
        if self.mt_version == MT_type.MT5:
            #read csv file
            df=pl.read_csv(self.path,separator=self.props.separator)
                #convert date and time to datetime
            df=df.with_columns(
                ((pl.col("date")+" "+pl.col("time")).str.strptime(pl.Datetime, "%Y.%m.%d %H:%M:%S")).alias("datetime")
            )['datetime','open','high', 'low' , 'close','volume','spread']
        
        elif self.mt_version == MT_type.MT4:
            df=pl.read_csv(self.path,separator=self.props.separator,has_header=False)
            df.columns=['date','time','open','high','low','close','volume']
            #convert date and time to datetime
            df=df.with_columns(
                ((pl.col("date")+" "+pl.col("time")).str.strptime(pl.Datetime, "%Y.%m.%d %H:%M")).alias("datetime"),
                (pl.lit(0).alias('spread'))
                )['datetime','open','high', 'low' , 'close','volume','spread']
    
        df=df.sort("datetime")
        if self.props.start_date:
            df=df.filter(pl.col("datetime")>=self.props.start_date)
        if self.props.end_date:
            df=df.filter(pl.col("datetime")<=self.props.end_date)
        print(f"Formato del dataframe: {df.shape}")
        return df
    
    def get_latest_closed_bar(self,symbol:str=None,timeframe : str="")->pl.Series:
        df_polars=self.df[self.index_position,:]
        return  {col: df_polars[col][0] for col in df_polars.columns}
        
    def get_lastest_closed_bars(self,symbol:str='',timeframe : str="", num_bars:int=1)->pl.DataFrame:
        if self.df.shape[0]<self.index_position:
            self.index_position=self.df.shape[0]
            
        if (self.index_position-num_bars)<=0:
            return self.df[0:self.index_position,:]
        
        return self.df[self.index_position-num_bars:self.index_position,:]
    
    
    def get_latest_tick(self,symbol:str=None)->dict:
        tick=self.df[self.index_position,'close']
        spread=self.df[self.index_position,'spread']
        ask= tick #+spread
        bid=tick #-spread
        return {'ask':ask,'bid':bid}

    def check_for_new_data(self)->None:
        if self.df.shape[0]==self.index_position:
            return None
        else:
            df_polars=self.df[self.index_position,:]
            data_output={col: df_polars[col][0] for col in df_polars.columns}
            self.index_position+=1
            data_event= DataEvent(
                symbol=self.symbol,
                data=data_output,
                ts=data_output['datetime'].timestamp()
                )
            self.events_queue.put(data_event)
            

