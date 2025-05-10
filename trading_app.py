from queue import Queue
# from  platform_connector.platform_connector import PlatformConnec
from notifications.notifications import NotificationService
from notifications.properties.properties import TelegramNotificationProperties
from order_executor.order_executor import OrderExecutor
from platform_connector.platform_connector import PlatformConnector
from data_provider.data_provider import DataProvider
from portfolio.portfolio import Portfolio
from position_sizer.position_sizer import PositionSizer
from position_sizer.properties.position_sizer_properties import MinSizingProps,FixedSizingProps,RiskPctSizingProps
from risk_manager.properties.risk_manager_properties import MaxLeverageFactorRiskProps
from risk_manager.risk_manager import RiskManager
from signal_generator.properties.signal_generator_properties import MACrossoverProps, PasantiasProps, RSIMRProps
from trading_director.trading_director import TradingDirector
from signal_generator.signal_generator import  SignalGenerator

if __name__=="__main__":
    #Definición de variales necesarias para la estrategia
    symbols=[
        ".USTECHCash",
        # "AUDUSD",
        # "USDJPY",
        # "USDKKK"
        # "BTCUSD",
        # "ETHUSD",
    ]
    timeframe = "1min"
    
    magic_number = 99988
    #Main event stack 
    events_queue= Queue()
    
    mac_props = MACrossoverProps(timeframe=timeframe,fast_period=25,slow_period=50)
        
    rsi_props= RSIMRProps(timeframe=timeframe,
                          rsi_period=14,
                          rsi_lower=30,
                          rsi_upper=70,
                          sl_points=200,
                          tp_points=400)
    
    pasantias_props = PasantiasProps(timeframe=timeframe,
                                    #  rule=["(ratio_HL <= 1.0003614) & (rsi_64 <= 53.51) & (rsi_64 >= 43.48) & (ratio_HO <= 1.000331)"],
                                     rule=["(ratio_HL <= 1.00053) & (rsi_64 <= 60.51) & (rsi_64 >= 43.48) & (ratio_HO <= 1.00053)",
                                           "(ratio_HL >= 1.00053) & (rsi_64 <= 60.51) & (rsi_64 >= 43.48) & (ratio_HO >= 1.00053)"],
                                     output_metadata_path="DMRI_files/_metadata.json",
                                     direction="up",  #up or down
                                     period_ahead=2,  #3 
                                     sl_points=0,
                                    tp_points=0)
    
    #Main modules frameworks
    
    connect= PlatformConnector(symbol_list=symbols)
    DATAPROVIDER = DataProvider (events_queue=events_queue,symbol_list=symbols,timeframe=timeframe)
    
    PORTFOLIO  = Portfolio(magic_number=magic_number)
    
    ORDER_EXECUTOR = OrderExecutor(event_queue=events_queue,
                                   portfolio=PORTFOLIO)
    
    # SIGNAL_GENERATOR = SignalMACrossover(events_queue=events_queue, 
    #                                         data_provider=DATAPROVIDER,
    #                                         portfolio=PORTFOLIO,
    #                                         timeframe=timeframe,
    #                                         fast_period=25,
    #                                         slow_period=50,
    #                                         order_executor=ORDER_EXECUTOR,)
    
    # SIGNAL_GENERATOR = SignalGenerator(
    #     events_queue=events_queue,
    #     data_provider=DATAPROVIDER,
    #     portfolio=PORTFOLIO,
    #     order_executor=ORDER_EXECUTOR,
    #     signal_properties=mac_props)
    
    SIGNAL_GENERATOR = SignalGenerator(
        events_queue=events_queue,
        data_provider=DATAPROVIDER,
        portfolio=PORTFOLIO,
        order_executor=ORDER_EXECUTOR,
        signal_properties=pasantias_props)
    
    
    
    POSITION_SIZER = PositionSizer(event_queue=events_queue,
                                #    sizing_properties=MinSizingProps(),
                                   sizing_properties=FixedSizingProps(volume=0.05),  #(volume=0.09),         #9% de riesgo
                                #    sizing_properties=RiskPctSizingProps(risk_pct=0.01),
                                   data_provider=DATAPROVIDER)

    RISK_MANAGER = RiskManager(event_queue=events_queue,
                               data_provider=DATAPROVIDER,
                               portfolio=PORTFOLIO,
                               risk_props=MaxLeverageFactorRiskProps(max_leverage_factor=5))
    
    NOTIFICATIONS  = NotificationService(
       TelegramNotificationProperties(
           token="7119168722:AAGKcv8lUNh_AYbMxEU2fD2t9QyzTdy0hH8",
           chat_id="-1002250846065")
       )
    
    TRADING_DIRECTOR = TradingDirector(events_queue=events_queue,
                                       data_provider=DATAPROVIDER,
                                       signal_generator=SIGNAL_GENERATOR,
                                       position_sizer=POSITION_SIZER,
                                       risk_manager=RISK_MANAGER,
                                       order_executer=ORDER_EXECUTOR,
                                       notification_service=NOTIFICATIONS)
    
    TRADING_DIRECTOR.execute()