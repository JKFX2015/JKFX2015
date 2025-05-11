from events.events import SizingEvent
from risk_manager.interfaces.risk_manager_interface import IRiskManager
from risk_manager.properties.risk_manager_properties import MaxLeverageFactorRiskProps
import sys

from trading_platform.ports.trading_platform_interface import ITradingPlatform

class MaxLeverageFactorRiskManager(IRiskManager):
    """
    This class is used to manage the risk of the portfolio.
    It checks if the new position is compliant with the max leverage factor.
    """
    def __init__(self,properties:MaxLeverageFactorRiskProps,
                 trading_platform:ITradingPlatform) -> None:
        """_summary_

        Args:
            properties (MaxLeverageFactorRiskProps): _description_
            trading_platform (ITradingPlatform): _description_
        """
   
        self.max_leverage_factor = properties.max_leverage_factor
        self.TRADING_PLATFORM = trading_platform


    def _compute_leverage_factor(self,account_value_acc_ccy: float)->float:
        account_equity = self.TRADING_PLATFORM.get_account_info().equity
        if account_equity <=0 :
            return sys.float_info.max
        else :
            return account_value_acc_ccy/account_equity
    
    def _check_expected_new_position_is_compliant_with_max_leverage_factor(self,
                                                                           sizing_event : SizingEvent,
                                                                           current_positions_value_acc_ccy: float,
                                                                           new_position_value_acc_ccy: float)->bool:
        #Calculate new expected value account if we execute the new position
        new_account_value = current_positions_value_acc_ccy + new_position_value_acc_ccy
        
        #calculate the new leverage factor with the new position.
        new_leverage_factor =self._compute_leverage_factor(new_account_value)
        
        #let's check the new leverage factor.
        if abs(new_leverage_factor)<=self.max_leverage_factor:
            return True
        else: 
            print(f'Risk MGT: the target position {sizing_event.signal} {sizing_event.volume} has a leverage factor {abs(new_leverage_factor):.2f}' \
                f' wich is more than {self.max_leverage_factor:.2f} allowed' )
            return False
        
    def access_oder(self, sizing_event: SizingEvent,
                    current_positions_value_acc_ccy: float,
                    new_position_value_acc_ccy: float) -> float | None:
        
        # It allows or does not allow the pass for the operation.
        # new_position_value_acc_ccy=0
        # current_positions_value_acc_ccy = 0
                
        if self._check_expected_new_position_is_compliant_with_max_leverage_factor(
            sizing_event=sizing_event,
            current_positions_value_acc_ccy=current_positions_value_acc_ccy,
            new_position_value_acc_ccy=new_position_value_acc_ccy):
            return sizing_event.volume
        else:  
            return 0.0
        