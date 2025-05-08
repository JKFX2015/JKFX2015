from pydantic import BaseModel



class BaseSignalProps(BaseModel):
    pass

class MACrossoverProps(BaseSignalProps):
    timeframe :str
    fast_period : int
    slow_period : int
    
class RSIMRProps(BaseSignalProps):
    timeframe: str
    rsi_period : int
    rsi_upper :float
    rsi_lower :float
    sl_points : int
    tp_points : int
    
class PasantiasProps(BaseSignalProps):
    timeframe :str
    rule :list[str] 
    output_metadata_path :str
    direction : str
    period_ahead : int
    sl_points : int
    tp_points : int
    