import argparse
import sqlite3
import yaml
import os
# parser = argparse.ArgumentParser()
# parser.add_argument("--config", type=str, default="")
# args = parser.parse_args()


import datetime

def ticks_to_datetime(ticks):
    # Fecha base de .NET
    net_epoch = datetime.datetime(1, 1, 1)
    # Cada tick es 100 nanosegundos
    seconds = ticks / 10_000_000
    # Sumar los segundos a la fecha base
    return net_epoch + datetime.timedelta(seconds=seconds)
if __name__ == "__main__":
    with open("config/ninja_trader_8.yaml", "r") as file:
        config = yaml.safe_load(file)
    parser = argparse.ArgumentParser()
    
    parser.add_argument("--instrument", type=str, default=None, help="Instrument to get data for (e.g. 'MNQ JUN25')")
    # parser.add_argument("--accounts", type=str, default=None)
    parser.add_argument("--get_accounts", action="store_true", help="Obtiene las cuentas si se especifica el flag")

    args = parser.parse_args()
    if args.instrument is not None:
        print(f"Getting data for {args.instrument}")
        db  = sqlite3.connect(os.path.join(config["working_path"],'db', "NinjaTrader.sqlite"))
        cursor = db.cursor()
        cursor.execute("SELECT * FROM MasterInstruments WHERE Name LIKE ?", (f"%{args.instrument}%",))
        instruments = cursor.fetchall()
    
        if instruments is not None:
            for instrument in instruments:
                id_instrument = instrument[0]
                description = instrument[2]
                name_instrument = instrument[5]
                point_value = instrument[6]
                tick_size = instrument[8]
                url = instrument[10]
                print(id_instrument,name_instrument, name_instrument,description, point_value, tick_size, url)
                print("--------------------------------")
                print("----Vencimientos---")
                print("--------------------------------")
                
                cursor.execute("SELECT * FROM Instruments WHERE Masterinstrument = ?", (id_instrument,))
                instrument = cursor.fetchall()
                for i in instrument:
                    id_i = i[0]
                    exchange_id = i[1]
                    expiration_date = ticks_to_datetime(i[2])
                    if expiration_date > datetime.datetime.now():
                        print(f"name : {name_instrument} {expiration_date.strftime('%b%y')} \nid : {id_i} " )
                # print(id_i, exchange_id, expiration_date, dt)
                # print(i)
                cursor.close()
        else:
            print("Error: No se ha encontrado el instrumento")
    
    if args.get_accounts:
        print("--------------------------------")
        print(f"Getting data for accounts")
        print("--------------------------------")
        cursor = db.cursor()
        cursor.execute("SELECT * FROM Accounts")
        accounts = cursor.fetchall()
        for account in accounts:
            print(account[9] )
        cursor.close()
    else:
        print("Error: No se ha proporcionado un instrumento")

    print(args.instrument)



