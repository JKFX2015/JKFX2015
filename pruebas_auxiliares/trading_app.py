import argparse
from queue import Queue
import os
import yaml
from data_provider.data_provider import DataProvider
# from data_provider.ports.data_provider_props import MT5DataProviderProps
from data_provider.ports.data_provider_props import MT5DataProviderProps, RabbitMQDataProviderProps, FileReaderDataProviderProps
from notifications.notifications import NotificationService
from notifications.properties.properties import TelegramNotificationProperties
from order_executor.order_executor import OrderExecutor

from portfolio.ports.portfolio_properties import MT5PortfolioProps
from trading_platform.trading_platform import TradingPlatform
from trading_platform.ports.trading_platform_properties import MT5PlatformProps, NT8PlatformProps

from portfolio.portfolio import Portfolio

from position_sizer.position_sizer import PositionSizer
from position_sizer.properties.position_sizer_properties import MinSizingProps,FixedSizingProps,RiskPctSizingProps

from risk_manager.properties.risk_manager_properties import MaxLeverageFactorRiskProps
from risk_manager.risk_manager import RiskManager

from signal_generator.properties.signal_generator_props import  PasantiasProps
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
    week_days = config["DMRI_config"]["week_days"]
      
    # #Main event stack 
    events_queue= Queue()
    
    rules = [rule["condition"] for rule in config["DMRI_config"]["rules"]]
    output_metadata_path = config["DMRI_config"]["output_metadata_path"]
    period_ahead = config["DMRI_config"]["period_ahead"]
    direction = config["DMRI_config"]["direction"]  
    
    if config_data["type"] == "mt5":    
        data_provider_props = MT5DataProviderProps(
            symbols=symbols_data,
            timeframes=timeframes_data,
            server=config_data["server"],
            path=config_data["path"],
            login=config_data["login"],
            password=config_data["password"],
            timeout=config_data["timeout"],
            portable=config_data["portable"],
        )
    elif config_data["type"] == "rabbitmq":
        data_provider_props = RabbitMQDataProviderProps(
            symbols=symbols_data,
            timeframes=timeframes_data,
            host=config_data.get("host", "localhost"),
            port=config_data.get("port", 5672),
            username=config_data.get("username", "guest"),
            password=config_data.get("password", "guest"),
            exchange=config_data.get("exchange", "nt8_prices"),
            queue_name=config_data.get("queue_name", "nt8_price_queue")
        )
    elif config_data["type"] == "file_reader":
        data_provider_props = FileReaderDataProviderProps(
            symbols=symbols_data,
            timeframes=timeframes_data,
            file_path=config_data.get("file_path", "C:\\temp\\nt8_data.txt")
        )
    else:
        raise ValueError("El tipo de plataforma de datos no es válido") 
        
    DATAPROVIDER = DataProvider (events_queue=events_queue, 
                                 props=data_provider_props)

    if config_trading["type"] == "mt5":
        platform_trading_props = MT5PlatformProps(
                server=config_trading["server"],
                path=config_trading["path"],
                login=config_trading["login"],
                password=config_trading["password"],
                timeout=config_trading["timeout"],
                portable=config_trading["portable"],
                symbols=symbols,
                timeframes=timeframes,
                order_comment=config_trading.get("order_comment", "FWK Market Order"))
        
    elif config_trading["type"] == "nt8":
        symbol_ids = [symbol["id"] for symbol in config_trading["symbols"]]
        platform_trading_props = NT8PlatformProps(
            path=config_trading["path"],
            working_path=config_trading["working_path"],
            host=config_trading["host"],
            port=config_trading["port"],
            account_id=config_trading["account_id"],
            timeout=config_trading["timeout"],
            symbols=symbols,
            timeframes=timeframes,
            symbol_ids = symbol_ids,
            order_comment=config_trading.get("order_comment", "FWK Market Order")
            )
    else:
        raise ValueError("El tipo de plataforma de trading no es válido") 
    
    
    PLATFORM_TRADING = TradingPlatform(platform_props=platform_trading_props,
                               event_queue=events_queue
                               )
        

    PORTFOLIO = Portfolio(platform=PLATFORM_TRADING,magic_number=magic_number)

    
    ORDER_EXECUTOR = OrderExecutor(event_queue=events_queue,
                                   portfolio=PORTFOLIO,
                                   trading_platform=PLATFORM_TRADING)
    

    pasantias_props = PasantiasProps(
        data_provider=DATAPROVIDER,
        trading_platform=PLATFORM_TRADING,
        rule=rules,
        output_metadata_path=output_metadata_path,
        direction=direction,  #up or down
        period_ahead=period_ahead,  #3 
        sl_points=0,
        tp_points=0,
        week_days=week_days)
    
    SIGNAL_GENERATOR = SignalGenerator(
        events_queue=events_queue,
        data_provider=DATAPROVIDER,
        portfolio=PORTFOLIO,
        order_executor=ORDER_EXECUTOR,
        signal_properties=pasantias_props)
    
    
    
    POSITION_SIZER = PositionSizer(event_queue=events_queue,
                                #    sizing_properties=MinSizingProps(),
                                   sizing_properties=FixedSizingProps(volume=0.01),  #(volume=0.09),         #9% de riesgo
                                #    sizing_properties=RiskPctSizingProps(risk_pct=0.01),
                                   data_provider=DATAPROVIDER,
                                   trading_platform=PLATFORM_TRADING)

    RISK_MANAGER = RiskManager(event_queue=events_queue,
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
                                       notification_service=None)  # Cambiar NOTIFICATIONS por None
    
    TRADING_DIRECTOR.execute()
   