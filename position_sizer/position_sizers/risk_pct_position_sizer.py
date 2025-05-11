from data_provider.data_provider import DataProvider
from events.events import OrderType, SignalEvent, SignalType
from position_sizer.interfaces.position_sizer_interface import IPositionSizing
from position_sizer.properties.position_sizer_properties import RiskPctSizingProps
from trading_platform.trading_platform import TradingPlatform

from utils.utils import Utils

class RiskPctPositionSizer(IPositionSizing):
    
    def __init__(self,properties : RiskPctSizingProps,trading_platform:TradingPlatform) -> None:
        self.risk_pct = properties.risk_pct
        self.TRADING_PLATFORM = trading_platform
        
        
    def size_signal(self, signal_event: SignalEvent, data_provider: DataProvider) -> float:
        
        # the risk must be positive.
        if self.risk_pct <=0.0:
            print(f"Error ({__class__.__name__}): The risk percent ({self.risk_pct}) is not valid !!!")
            return 0.0
        
        if signal_event.sl<=0:
            print(f"Error ({__class__.__name__}): The sl is ({signal_event.sl}) is not valid !!!")
            return 0.0
        
        #get base currency from the info account
        account_info = self.TRADING_PLATFORM.get_account_info()
        
        #get symbol info to calculate the risk
        symbol_info = self.TRADING_PLATFORM.get_symbol_info(signal_event.symbol)
        
        #Recover price in 
        
        if signal_event.taget_order == OrderType.MARKET : 
            # get the last price available in the market
            last_tick  = data_provider.get_latest_tick(signal_event.symbol)
            entry_price = last_tick['ask'] if signal_event.signal == SignalType.BUY else last_tick['bid']
            signal_event.target_price = entry_price #Added for control .
        else :     
            #If the type of order is limit or stop
            entry_price : signal_event.target_price
        
        equity = account_info.equity
        
        tick_size = symbol_info.trade_tick_size     
            
        volume_step = symbol_info.volume_step           # step of the volume
        
        account_ccy = account_info.currency             #Account currency
        
        symbol_profit_ccy  = symbol_info.currency_profit       #Currency profit of the symbol.
        
        contract_size =symbol_info.trade_contract_size #1 lot how mnay units in the base currency
        
        tick_value_profit_ccy  = contract_size * tick_size
        
        # transform the tick value to our currency base
        
        tick_value_account_ccy = Utils.convert_currency_amount_to_another_currency(tick_value_profit_ccy,symbol_profit_ccy,account_ccy)
        
        #calculate unit of tick size
        try: 
            price_distance_in_integer_ticksizes = int(abs(entry_price - signal_event.sl) / tick_size)
        
            monetary_risk  = equity * self.risk_pct
            
            volume = monetary_risk / (price_distance_in_integer_ticksizes * tick_value_account_ccy)
            
            volume = round ( volume / volume_step)*volume_step #normalized volume in function of volume step
            
        except Exception as ex:
            print(f"Error: it can't be posible to calculate the amount of riks -> {ex}")
            return 0.0
        return volume
        
        