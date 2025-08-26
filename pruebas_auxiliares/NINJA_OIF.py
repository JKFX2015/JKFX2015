import polars
import os


def set_polars_config(rows=10, cols=100):
	polars.Config.set_float_precision(10)
	polars.Config.set_trim_decimal_zeros()
	polars.Config.set_fmt_float("full")
	polars.Config.set_tbl_rows(rows)
	polars.Config.set_tbl_cols(cols)
	polars.Config.set_fmt_str_lengths(250)
	polars.Config.set_tbl_width_chars(250)
	polars.Config.set_tbl_cell_alignment(format="RIGHT")
	polars.Config.set_tbl_hide_dtype_separator(active=True)


class ninja_oif:
	incoming_path = "C:/Users/flako/OneDrive/Documentos/NinjaTrader 8/incoming"  # C:/Users/****/Documents/NinjaTrader 8/incoming
	outgoing_path = "C:/Users/flako/OneDrive/Documentos/NinjaTrader 8/outgoing"  # C:/Users/****/Documents/NinjaTrader 8/outgoing
	
	def write_oif_file(self, oif):
		"""
		Se recomienda aumentar el número del oif cada vez que se envíe una orden (oif1, oif2, oif3...)
		"""
		file_name = f"oif1.txt"
		complete_path = os.path.join(self.incoming_path, file_name)
		with open(complete_path, 'w') as file:
			file.write(oif)
		print(f"Order written in {file_name}")
		print(oif)
	
	def place_market_order(self, account: str = "Sim101", asset: str = "MNQ SEP25", direction: str = "BUY", qty: int = 1, tif: str = "GTC", oco_id: str = None, order_id: str = None, strategy: str = None, strategy_id: str = None):
		"""
		account: Nombre de la cuenta a operar. ¡OJO!, el Name, no el Display name.
		asset: Mercado a operar, incluido el vencimiento, igual que sale en Ninja.
		direction: BUY o SELL, en MAYUSCULAS.
		qty: Número de contratos a operar.
		tif: DAY o GTC
		oco_id: ID de la operación OCO en caso de necesitarlo. Poner el mismo ID en las 2 ordenes, no se puede repetir después de usado.
		order_id: ID de la operación para poder monitorizarla, no se puede repetir después de usado.
		strategy: ATM previamente creado en Ninja. Para llamarlo, hay que poner el mismo nombre que en Ninja (yo uso directamente el oco_id).
		strategy_id: Para ponerle un nombre a la estrategia usada, yo no lo uso.
		
		El .txt debe tener esto: PLACE;Sim101;NQ 03-25;BUY;1;MARKET;;;GTC;;;;
		"""
		order_data = {
			"action": "PLACE",
			"account": account,
			"asset": asset,
			"direction": direction,
			"qty": qty,
			"order_type": "MARKET",
			"limit_price": "",
			"stop_price": "",
			"tif": tif,
			"oco_id": oco_id if order_id is not None else "",
			"order_id": order_id if order_id is not None else "",
			"strategy": strategy if order_id is not None else "",
			"strategy_id": strategy_id if order_id is not None else ""
		}
		oif = ";".join(map(str, order_data.values()))
		self.write_oif_file(oif)
		return polars.DataFrame(order_data)
	
	def place_limit_order(self, account: str = "Sim101", asset: str = "MNQ SEP25", direction: str = "BUY", qty: int = 1, order_type: str = "LIMIT", limit_price: float = None, stop_price: float = None, tif: str = "GTC", oco_id: str = None, order_id: str = None, strategy: str = None, strategy_id: str = None):
		"""
		account: Nombre de la cuenta a operar. ¡OJO!, el Name, no el Display name.
		asset: Mercado a operar, incluido el vencimiento, igual que sale en Ninja.
		direction: BUY o SELL, en MAYUSCULAS.
		qty: Número de contratos a operar.
		order_type:  LIMIT, STOPMARKET, STOPLIMIT.
		limit_price: Si la orden es LIMIT, rellenar solo este.
		stop_price: Si la orden es STOPMARKET o STOPLIMIT, rellenar limit_price y stop_price con el mismo precio.
		tif: DAY o GTC
		oco_id: ID de la operación OCO en caso de necesitarlo. Poner el mismo ID en las 2 ordenes, no se puede repetir después de usado.
		order_id: ID de la operación para poder monitorizarla, no se puede repetir después de usado.
		strategy: ATM previamente creado en Ninja. Para llamarlo, hay que poner el mismo nombre que en Ninja (yo uso directamente el oco_id).
		strategy_id: Para ponerle un nombre a la estrategia usada, yo no lo uso.
		
		El .txt debe tener esto: PLACE;Sim101;NQ 03-25;BUY;1;LIMIT;19500.0;;GTC;;;;
		"""
		order_data = {
			"action": "PLACE",
			"account": account,
			"asset": asset,
			"direction": direction,
			"qty": qty,
			"order_type": order_type,
			"limit_price": limit_price if limit_price is not None else "",
			"stop_price": stop_price if stop_price is not None else "",
			"tif": tif,
			"oco_id": oco_id if order_id is not None else "",
			"order_id": order_id if order_id is not None else "",
			"strategy": strategy if order_id is not None else "",
			"strategy_id": strategy_id if order_id is not None else ""
		}
		oif = ";".join(map(str, order_data.values()))
		self.write_oif_file(oif)
		return polars.DataFrame(order_data)
	
	def flatten_everything(self):
		"""
		El .txt debe tener esto: FLATTENEVERYTHING;;;;;;;;;;;;
		"""
		order_data = {
			"action": "FLATTENEVERYTHING",
			"account": "",
			"asset": "",
			"direction": "",
			"qty": "",
			"order_type": "",
			"limit_price": "",
			"stop_price": "",
			"tif": "",
			"oco_id": "",
			"order_id": "",
			"strategy": "",
			"strategy_id": ""
		}
		oif = ";".join(map(str, order_data.values()))
		self.write_oif_file(oif)
		return polars.DataFrame(order_data)


if __name__ == '__main__':
	oif_operator = ninja_oif()
	order = oif_operator.place_market_order("Sim101", "MNQ SEP25", "BUY", 1)
	# order = oif_operator.place_limit_order("Sim101", "NQ 03-25", "BUY", 1, "LIMIT", limit_price=19500.0)
	# order = oif_operator.flatten_everything()
	print(f"order = {order}")
	"""
	Diferentes opciones:
	___________
	Para cerrar una orden que esta en mercado, meter una orden inversa a mercado.
	___________
	Para poner un ATM, escribir un oif con 2 filas.
	___Ejemplo___
	Si tenemos una orden BUY en mercado en 20000, crear el .txt en la carpeta incoming con lo siguiente:
	PLACE;Sim101;NQ 03-25;SELL;1;LIMIT;20100.0;;GTC;OCO_1;OCO_1_TP;;
	PLACE;Sim101;NQ 03-25;SELL;1;STOPLIMIT;19900.0;19900.0;GTC;OCO_1;OCO_1_SL;;
	# El OCO_1 lo que hace es asociar las 2 ordenes para que sean OCO.
	# Le estamos dando un nombre a la orden (OCO_1_TP y OCO_1_SL) para poder monitorizar despues si ha salido por take profit o stop loss.
	"""
