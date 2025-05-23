from pydantic import BaseModel, ConfigDict
from typing import Any

from trading_platform.ports.trading_platform_interface import ITradingPlatform
from data_provider.ports.data_provider_interface import IDataProvider


class BaseSignalProps(BaseModel):
    # tus campos
    pass
    
class PasantiasProps(BaseSignalProps):
    
    data_provider : Any
    trading_platform : Any
    rule :list[str] 
    output_metadata_path :str
    direction : str
    period_ahead : int
    sl_points : int
    tp_points : int
    week_days : list[dict]

    # model_config = ConfigDict(arbitrary_types_allowed=True)


