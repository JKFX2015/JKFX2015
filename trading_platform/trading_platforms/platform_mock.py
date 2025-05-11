from queue import Queue

from data_provider.data_provider import DataProvider
from trading_platform.ports.account_info import AccountInfo
from trading_platform.ports.trading_platform_interface import ITradingPlatform
from trading_platform.ports.trading_platform_properties import BaseTradingPlatformProps

class TradingPlatformMock(ITradingPlatform):
    
    ORDER_TYPE_BUY                      = 0      # Market Buy order
    ORDER_TYPE_SELL                     = 1      # Market Sell order
    ORDER_TYPE_BUY_LIMIT                = 2      # Buy Limit pending order
    ORDER_TYPE_SELL_LIMIT               = 3      # Sell Limit pending order
    ORDER_TYPE_BUY_STOP                 = 4      # Buy Stop pending order
    ORDER_TYPE_SELL_STOP                = 5      # Sell Stop pending order
    ORDER_TYPE_BUY_STOP_LIMIT           = 6      # Upon reaching the order price, a pending Buy Limit order is placed at the StopLimit price
    ORDER_TYPE_SELL_STOP_LIMIT          = 7      # Upon reaching the order price, a pending Sell Limit order is placed at the StopLimit price
    ORDER_TYPE_CLOSE_BY                 = 8      # Order to close a position by an opposite one
    
    def __init__(self,
                 data_provider:DataProvider,
                 platform_props:BaseTradingPlatformProps):
        
        # self.event_queue = event_queue
        self.platform_props = platform_props
        self.DATA_PROVIDER = data_provider
        
    def connect(self)->bool:
        ... 
    
    def disconnect(self)->bool:
        ...
    
    def get_account_info(self)->AccountInfo:
        """
        AccountInfo(login=5030689554, trade_mode=0, leverage=33, limit_orders=200, margin_so_mode=0,
        trade_allowed=True, trade_expert=True, margin_mode=2, currency_digits=2, fifo_close=False,
        balance=9939.53, credit=0.0, profit=0.0, equity=9939.53, margin=0.0, margin_free=9939.53, 
        margin_level=0.0, margin_so_call=50.0, margin_so_so=30.0, margin_initial=0.0, margin_maintenance=0.0,
        assets=0.0, liabilities=0.0, commission_blocked=0.0, name='Fernando Lopez', server='MetaQuotes-Demo',
        currency='EUR', company='MetaQuotes Ltd.')
        """
        return dict(
            login=5030689554,
            equity=100000 ,
            trade_mode=0,
            leverage=33,
            limit_orders=200,
            margin_so_mode=0,
            currency='USD',
        )
    
    def get_symbol_info(self,symbol:str)->dict:
        """SymbolInfo(
            custom=False, chart_mode=0, select=True, visible=True,
            session_deals=0, session_buy_orders=0, session_sell_orders=0,
            volume=0, volumehigh=0, volumelow=0, time=1741993139, digits=5,  
            spread=76, spread_float=True, ticks_bookdepth=10, trade_calc_mode=0,
            trade_mode=4, start_time=0, expiration_time=0, trade_stops_level=0,
            trade_freeze_level=0, trade_exemode=1, swap_mode=1, swap_rollover3days=3, 
            margin_hedged_use_leg=False, expiration_mode=15, filling_mode=1, 
            order_mode=127, order_gtc_mode=0, option_mode=0, option_right=0, 
            bid=1.08751, bidhigh=1.09124, bidlow=1.08305, ask=1.08827, 
            askhigh=1.09125, asklow=1.08307, last=0.0, lasthigh=0.0, 
            lastlow=0.0, volume_real=0.0, volumehigh_real=0.0, volumelow_real=0.0, 
            option_strike=0.0, point=1e-05, trade_tick_value=0.9188896137906953, 
            trade_tick_value_profit=0.9188896137906953, trade_tick_value_loss=0.9195317744204652, 
            trade_tick_size=1e-05, trade_contract_size=100000.0, trade_accrued_interest=0.0, 
            trade_face_value=0.0, trade_liquidity_rate=0.0, volume_min=0.01, volume_max=500.0, 
            volume_step=0.01, volume_limit=0.0, swap_long=-0.7, swap_short=-1.0, margin_initial=0.0, 
            margin_maintenance=0.0, session_volume=0.0, session_turnover=0.0, session_interest=0.0, 
            session_buy_orders_volume=0.0, session_sell_orders_volume=0.0, session_open=1.08521, 
            session_close=1.08517, session_aw=0.0, session_price_settlement=0.0, session_price_limit_min=0.0, 
            session_price_limit_max=0.0, margin_hedged=100000.0, price_change=0.2156, price_volatility=0.0, 
            price_theoretical=0.0, price_greeks_delta=0.0, price_greeks_theta=0.0, price_greeks_gamma=0.0, 
            price_greeks_vega=0.0, price_greeks_rho=0.0, price_greeks_omega=0.0, price_sensitivity=0.0, basis='', 
            category='', currency_base='EUR', currency_profit='USD', currency_margin='EUR', bank='', 
            description='Euro vs US Dollar', exchange='', formula='', isin='', name='EURUSD', 
            page='https://www.mql5.com/en/quotes/currencies/eurusd', path='Forex\\EURUSD')"""
        ...
        return dict(
            trade_contract_size=100000.0, # forex
            # trade_contract_size=1.0, stock
            currency_profit='USD',
            currency_margin='EUR',
            currency_base='EUR',
        )
    
    def get_orders(self,symbol:str="",strategy_code:str="")->list[dict]:
        ...     
    def get_latest_tick(self,symbol:str)->dict:
        return self.DATA_PROVIDER.get_latest_tick(symbol)
    
    # def get_min_volume(self,symbol:str)->float:
    #     return 0.01
    
    # def get_max_volume(self,symbol:str)->float:
    #     return 500.0
    

    
    
