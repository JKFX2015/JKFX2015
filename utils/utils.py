from zoneinfo import ZoneInfo
import MetaTrader5 as mt5
from datetime import datetime as dt, timezone


class Utils():
    def __init__(self):
        pass
    
    #static method to convert between currencies
    @staticmethod
    def convert_currency_amount_to_another_currency(amount: float, from_ccy:str, to_ccy:str,platform_type:str="mt5"):
        if platform_type == "mt5":
            if from_ccy == to_ccy:
                return amount
            all_fx_symbol = ("AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CADCHF", "CADJPY", "CHFJPY", "EURAUD", "EURCAD",
                    "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD", "GBPAUD", "GBPCAD", "GBPCHF", "GBPJPY", "GBPNZD",
                    "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY", "NZDUSD", "USDCAD", "USDCHF", "USDJPY", "USDSEK", "USDNOK")
            from_ccy = from_ccy.upper()
            to_ccy = to_ccy.upper()
            try: 
                fx_symbol = [symbol for symbol in all_fx_symbol if from_ccy in symbol and to_ccy in symbol][0]
                fx_symbol_base = fx_symbol[:3]
                tick  = mt5.symbol_info_tick(fx_symbol)
                if tick is None: 
                    raise Exception(f"the symbol {fx_symbol} is not available in the platform, please review the available symbols")
                # print(f'{tick} ')
                
            except Exception as ex:
                print(f"ERROR It can't be posible recover the {fx_symbol} - {ex}")
            else : 
                # last_price = tick.bid
                
                # converted_amount = amount*(tick.bid if from_ccy in fx_symbol[:3] else 1/(tick.bid))
                # return converted_amount
            # print(f'{amount} {from_ccy}{to_ccy}')
            
                # Recuperamos el último precio disponible del símbolo
                last_price = tick.bid

                # Convertimos la cantidad de la divisa origen a la divisa destino
                converted_amount = amount / last_price if fx_symbol_base == to_ccy else amount * last_price
                return converted_amount
        elif platform_type == "nt8":
            return amount
            

        
    # Utils.convert_currency_amount_to_another_currency(33.22,'USD','USD')
    @staticmethod
    def dateprint():
        # return f'{dt.now().strftime("%d/%m/%y %H:%M:%S.%f")[:-3]}'
        # return f'{dt.now(timezone.utc).strftime("%d/%m/%y %H:%M:%S.%f")[:-3]}'
        return f'{dt.now(ZoneInfo("Asia/Nicosia")).strftime("%d/%m/%y %H:%M:%S.%f")[:-3]} A/N'