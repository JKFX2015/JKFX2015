from queue import Queue
import MetaTrader5 as mt5
import os
from dotenv import load_dotenv,find_dotenv

from data_provider.data_provider import DataProvider
from trading_platform.ports.account_info import AccountInfo
from trading_platform.ports.symbol_info import SymbolInfo
from trading_platform.ports.trading_platform_interface import ITradingPlatform
from trading_platform.ports.trading_platform_properties import BaseTradingPlatformProps


class TradingPlatformMt5(ITradingPlatform):
    
    def __init__(self,
                 data_provider:DataProvider,
                 platform_props:BaseTradingPlatformProps,
                 event_queue:Queue):
        
        self.event_queue = event_queue
        self.platform_props = platform_props
        self.DATA_PROVIDER = data_provider
        
        
        self.symbol_list = self.platform_props.symbol_list
        #Buscamos el archivo .env y cargamos los valores
        
        # load_dotenv(find_dotenv())
        # platform initialization
        self._initialize_platform()
        #Account info
        self._print_account_info()
        self._live_account_warning()
        self._check_algo_trading_enable()
        #Añadimos simbolos al market watch
        self._add_symbols_to_marketwatch(self.symbol_list)
        
    def _initialize_platform(self)->None:
        """
            initializes Platform.
              
            Raises:
                Exception: If there is any error while initializing the platform.
                
            return : 
                None
            
        """
        print("*"*50)
        if mt5.initialize(
            PATH = self.platform_props.path ,                     
            login = self.platform_props.login  ,              
            password=self.platform_props.password,
            server=self.platform_props.server,          
            timeout=self.platform_props.timeout,          
            portable=self.platform_props.portable):
            
            print("La plataforma se ha lanzado con éxito!!!!")
        else:
            raise Exception(f"Ha ocurrido un error al lanzar una plataforma MT5: {mt5.last_error()}") 
    
    
    def _live_account_warning(self)->None:
        # Check if the account type is live
        account_info= mt5.account_info()
        if account_info.trade_mode == mt5.ACCOUNT_TRADE_MODE_REAL:
            print('Es cuenta real')
            msg = "*"*50 +"\n"
            msg +="ALERTA !!!! cuenta de tipo REAL detectada, \n" \
                    "Capital en riesgo ¿Desea continuar? (Y/N) \n"
            msg_result = input(msg)
            
            if (msg_result.lower()!='y') :
                mt5.shutdown()
                raise Exception(f"Usuario a desidido detener el probrama")
            else:
                print('Arranca')
            
        elif  account_info.trade_mode == mt5.ACCOUNT_TRADE_MODE_DEMO:
            print("*"*50)
            print('Es cuenta DEMO')
        else :
            print("*"*100)
            print('Es cuenta contest')
            
            
    def _check_algo_trading_enable(self)->None:
        """
            check if the algotrading is enabled on the platform
        """
        
        if not mt5.terminal_info().trade_allowed:
            mt5.shutdown()
            
            raise Exception(f"El trading algoritmico está desactivado, por favor activalo manualmente")
        
    def _add_symbols_to_marketwatch(self,symbols:list)->None:
        #1º comprobamos si el simbolo está visible en el marketwatch
        #Si no lo está lo añadimos.
        
        for symbol in symbols:
            if mt5.symbol_info(symbol) is None:
                print(f"No se ha podido añadir el symbol {symbol} al Marketwatch")
                continue
            
            if not mt5.symbol_info(symbol).visible:
                if not mt5.symbol_select(symbol, True):
                    print(f"No se ha podido añadir el symbol {symbol} al Marketwatch: {mt5.last_error()}")
                else:
                    print(f"El símbolo {symbol} se ha añadido con éxito al Marketwatch!" )
                    
            else :
                print(f"El símbolo {symbol} ya estaba en el Marketwatch")
                
    def _print_account_info(self)->None:
        """Recupera un objeto de tipo account info
            return dictionary
        """
        account_info=mt5.account_info()._asdict()
        print("*"*50)
        print(f"Account ID: {account_info['login']}")
        print(f"Name of trader: {account_info['name']}")
        print(f"Broker: {account_info['company']}")
        print(f"Server: {account_info['server']}")
        print(f"Leverage: {account_info['leverage']}")
        print(f"Currency: {account_info['currency']}")
        print(f"Balance: {account_info['balance']}")
        print("*"*50)   
        
    def connect(self)->bool:
        ... 
    
    def disconnect(self)->bool:
        ...
    
    def get_account_info(self)->AccountInfo:
        account_info_dict = mt5.account_info()._asdict()
        account_info = AccountInfo()
        account_info.set_values(account_info_dict)
        
        return account_info

    def get_symbol_info(self,symbol:str)->SymbolInfo:
        symbol_info=SymbolInfo()
        symbol_info_dict = mt5.symbol_info(symbol)._asdict()
        symbol_info.set_values(symbol_info_dict)
        
        
        return symbol_info
    
    def get_orders(self,symbol:str="",strategy_code:str="")->list[dict]:
        ...     
        
    def get_latest_tick(self,symbol:str)->dict:
        return self.DATA_PROVIDER.get_latest_tick(symbol)
    # def get_min_volume(self,symbol:str)->float:
    #     return self.get_symbol_info(symbol)['volume_min']
    
    # def get_max_volume(self,symbol:str)->float:
    #     return self.get_symbol_info(symbol)['volume_max']
