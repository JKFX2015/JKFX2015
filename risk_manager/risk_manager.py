from queue import Queue
import MetaTrader5 as mt5

from data_provider.data_provider import DataProvider
from events.events import SizingEvent, OrderEvent
from portfolio.portfolio_back import Portfolio
from risk_manager.properties.risk_manager_properties import BaseRiskProps, MaxLeverageFactorRiskProps
from risk_manager.risk_managers.max_leverage_factor_risk_manager import MaxLeverageFactorRiskManager
from .interfaces.risk_manager_interface import IRiskManager
from utils.utils import Utils

class RiskManager(IRiskManager):
    def __init__(self,
                 event_queue : Queue,
                 data_provider : DataProvider,
                 portfolio : Portfolio,
                 risk_props: BaseRiskProps):
        
        self.event_queue = event_queue
        self.DATA_PROVIDER = data_provider
        self.PORTFOLIO = portfolio
        self.risk_managment_method = self._get_risk_managment_props(risk_props)

    def _get_risk_managment_props(self,risk_props: BaseRiskProps) ->IRiskManager:
        if isinstance(risk_props,MaxLeverageFactorRiskProps):
            return MaxLeverageFactorRiskManager(properties=risk_props)
        else : 
            raise Exception("ERROR : Risk Managment: Risk Managment method unkown!!!!")
       
    def _create_and_put_order_event(self,
                                    sizing_event: SizingEvent,
                                    volume: float)->float: 
        
        order_event  = OrderEvent(symbol=sizing_event.symbol,
                                    signal=sizing_event.signal,
                                    target_order = sizing_event.target_order,
                                    target_price=sizing_event.target_price,
                                    magic_number=sizing_event.magic_number,
                                    sl= sizing_event.sl,
                                    tp = sizing_event.tp,
                                    volume=volume)
        self.event_queue.put(order_event)    
    
    
    def _compute_value_of_position_acc_ccy(self,
                                           symbol: str,
                                           volume : float,
                                           position_type: int)->float:
        
        symbol_info = mt5.symbol_info(symbol)
        """operated units in the symbol units example(amount base, oil barril, etc)
            in unit base XAUUSD   --> gold onze
            in unit sp500         --> SP500
            
        """
        
        
        traded_units = volume * symbol_info.trade_contract_size
        
        
        value_traded_in_profit_ccy =  traded_units * self.DATA_PROVIDER.get_latest_tick(symbol)['bid']
        
        account_ccy= mt5.account_info().currency
        
        value_traded_in_acc_ccy = Utils.convert_currency_amount_to_another_currency(value_traded_in_profit_ccy,
                                                                                    symbol_info.currency_profit,
                                                                                    account_ccy)
        if position_type==mt5.ORDER_TYPE_SELL:
            return -value_traded_in_acc_ccy    
        else:
            return value_traded_in_acc_ccy
        
        
    def _compute_current_value_of_postions_in_account_currency(self)->float:
        current_positions=self.PORTFOLIO.get_strategy_open_positions()
        #let calculate open positions values
        total_value = 0
        for pos in current_positions:
            total_value += self._compute_value_of_position_acc_ccy(pos.symbol,
                                                                   pos.volume,
                                                                   pos.type)
            
        return total_value
        
        
    def access_oder(self, sizing_event: SizingEvent) -> None:
        
        current_positions_value_acc_ccy= self._compute_current_value_of_postions_in_account_currency()
        
        position_type =  mt5.ORDER_TYPE_BUY if sizing_event.signal == "BUY" else mt5.ORDER_TYPE_SELL
        
        """ Get the new position value in the currency account"""
        new_position_value_acc_ccy = self._compute_value_of_position_acc_ccy(sizing_event.symbol,
                                                                             sizing_event.volume,
                                                                             position_type)
        """
        get new volume related the risk manager
        """
        new_volume = self.risk_managment_method.access_oder(sizing_event,
                                                            current_positions_value_acc_ccy,
                                                            new_position_value_acc_ccy)
        if new_volume>0.0: 
            "put order event in the queue"
            self._create_and_put_order_event(sizing_event,new_volume)
            pass
        