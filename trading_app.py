import argparse
from queue import Queue
import os
import yaml
from data_provider.data_provider import DataProvider
from data_provider.ports.data_provider_props import MT5DataProviderProps
from notifications.notifications import NotificationService
from notifications.properties.properties import TelegramNotificationProperties
from order_executor.order_executor import OrderExecutor

from portfolio.ports.portfolio_properties import MT5PortfolioProps
from trading_platform.trading_platform import TradingPlatform
from trading_platform.ports.trading_platform_properties import MT5PlatformProps

from portfolio.portfolio import Portfolio

from position_sizer.position_sizer import PositionSizer
from position_sizer.properties.position_sizer_properties import MinSizingProps,FixedSizingProps,RiskPctSizingProps

from risk_manager.properties.risk_manager_properties import MaxLeverageFactorRiskProps
from risk_manager.risk_manager import RiskManager

from signal_generator.properties.signal_generator_properties import  PasantiasProps
from trading_director.trading_director import TradingDirector
from signal_generator.signal_generator import  SignalGenerator

if __name__=="__main__":
    #Definición de variales necesarias para la estrategia
    #Leemos argumentos
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=str, default="")
    args = parser.parse_args()
    
    #Leemos el archivo de configuración
    if args.config:
        with open(args.config, "r") as file:
            config = yaml.safe_load(file)       
    else:
        print("Error: No se ha encontrado el archivo de configuración")
        exit()
        
    #si no existe el archivo de configuración, se muestra un mensaje de error
    if config is None:
        print("Error: No se ha encontrado el archivo de configuración")
        exit()
    
    
    
    # with open("config/Bot1.yaml", "r") as file:
    #     config = yaml.safe_load(file)
    config_data = config["platform_data"]
    config_trading = config["platform"]
    symbols = [symbol["name"] for symbol in config_trading["symbols"]]
    timeframes = [symbol["timeframe"] for symbol in config_trading["symbols"]]
    
    symbols_data = [symbol["name"] for symbol in config_data["symbols"]]
    timeframes_data = [symbol["timeframe"] for symbol in config_data["symbols"]]
    
    if len(symbols_data) != len(symbols):
        print("Error: El número de símbolos de datos no coincide con el número de símbolos de trading")
        raise ValueError("El número de símbolos de datos no coincide con el número de símbolos de trading")
    
    magic_number = config["magic_number"]
    
      
    # #Main event stack 
    events_queue= Queue()
    
    rules = [rule["condition"] for rule in config["DMRI_config"]["rules"]]
    output_metadata_path = config["DMRI_config"]["output_metadata_path"]
    period_ahead = config["DMRI_config"]["period_ahead"]
    direction = config["DMRI_config"]["direction"]  
    
    

    
    portfolio_props = MT5PortfolioProps(
                magic_number=magic_number)

    PORTFOLIO = Portfolio(props=portfolio_props)
    
    platform_trading_props = MT5PlatformProps(server=config["platform"]["server"],
                                     path=config["platform"]["path"],
                                     login=config["platform"]["login"],
                                     password=config["platform"]["password"],
                                     timeout=config["platform"]["timeout"],
                                     portable=config["platform"]["portable"],
                                     symbols=symbols,
                                     timeframes=timeframes)
    
    
    
    PLATFORM_TRADING = TradingPlatform(platform_props=platform_trading_props,
                               portfolio=PORTFOLIO,
                               event_queue=events_queue
                               )
    
    platform_data_props = MT5PlatformProps(server=config["platform_data"]["server"],
                                     path=config["platform_data"]["path"],
                                     login=config["platform_data"]["login"],
                                     password=config["platform_data"]["password"],
                                     timeout=config["platform_data"]["timeout"],
                                     portable=config["platform_data"]["portable"],
                                     symbols=symbols_data,
                                     timeframes=timeframes_data)
    
    
    
    PLATFORM_DATA = TradingPlatform(platform_props=platform_data_props,
                               portfolio=PORTFOLIO,
                               event_queue=events_queue
                               )
    # PLATFORM_TRADING.connect()

    #                              )
    DATAPROVIDER = DataProvider (events_queue=events_queue, 
                                 platform=PLATFORM_DATA)
        

 
    
    ORDER_EXECUTOR = OrderExecutor(event_queue=events_queue,
                                   portfolio=PORTFOLIO,
                                   trading_platform=PLATFORM_TRADING)
    

    pasantias_props = PasantiasProps(
                                    rule=rules,
                                    output_metadata_path=output_metadata_path,
                                    direction=direction,  #up or down
                                    period_ahead=period_ahead,  #3 
                                    sl_points=0,
                                tp_points=0)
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
                                   data_provider=DATAPROVIDER,
                                   trading_platform=PLATFORM_TRADING)

    RISK_MANAGER = RiskManager(event_queue=events_queue,
                               data_provider=DATAPROVIDER,
                               portfolio=PORTFOLIO,
                               risk_props=MaxLeverageFactorRiskProps(max_leverage_factor=5),
                               trading_platform=PLATFORM_TRADING)
    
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