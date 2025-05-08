import MetaTrader5 as mt5
import os
from dotenv import load_dotenv,find_dotenv
# https://www.mql5.com/es/docs/python_metatrader5
class PlatformConnector():
    def __init__(self,symbol_list : list):
        
        self.symbol_list = symbol_list
        #Buscamos el archivo .env y cargamos los valores
        
        load_dotenv(find_dotenv())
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
            PATH = os.getenv("MT5_PATH"),                     
            login = int(os.getenv("MT5_LOGIN")) ,              
            password=os.getenv("MT5_PASSWORD"),
            server=os.getenv("MT5_SERVER"),          
            timeout=int(os.getenv("MT5_TIMEOUT")),          
            # portable=False if os.getenv("MT5_PORTABLE").lower =="false" else True  
            portable=eval(os.getenv("MT5_PORTABLE"))):
            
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
        