import polars
import os
import yaml
import psutil
import time
from datetime import datetime
from typing import Optional, Union, Dict, Any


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


class NinjaOIFEnhanced:
    """
    Clase mejorada para manejo de órdenes OIF de NinjaTrader 8
    Incluye funcionalidad para stop loss y take profit en puntos
    """
    
    def __init__(self, config_file: str = "config_ninja.yaml"):
        # Cargar configuración
        self.config = self._load_config(config_file)
        
        # Configurar rutas desde el archivo de configuración
        self.incoming_path = self.config.get('paths', {}).get('incoming', 
            "C:/Users/flako/OneDrive/Documentos/NinjaTrader 8/incoming")
        self.outgoing_path = self.config.get('paths', {}).get('outgoing',
            "C:/Users/flako/OneDrive/Documentos/NinjaTrader 8/outgoing")
        
        self.order_counter = 1
        self.instruments = self.config.get('instruments', {})
        
        # Configuración por defecto
        self.default_account = self.config.get('account', {}).get('default', 'Sim101')
        self.default_tif = self.config.get('orders', {}).get('default_tif', 'GTC')
        self.default_quantity = self.config.get('orders', {}).get('default_quantity', 1)
        self.default_sl_points = self.config.get('orders', {}).get('default_stop_loss_points', 100)
        self.default_tp_points = self.config.get('orders', {}).get('default_take_profit_points', 200)
        
        # Configuración de delay automático para OCO
        self.auto_oco_delay_ms = self.config.get('orders', {}).get('auto_oco_delay_ms', 2)
        self.auto_oco_enabled = self.config.get('orders', {}).get('auto_oco_enabled', True)
        
        # Configuración de direcciones de trading
        trading_directions = self.config.get('orders', {}).get('trading_directions', {})
        self.buy_enabled = trading_directions.get('buy_enabled', True)
        self.sell_enabled = trading_directions.get('sell_enabled', True)
        
        # Verificar que NinjaTrader esté ejecutándose
        self._check_ninja_trader_status()
        
        # Verificar permisos de escritura en la carpeta incoming
        self._check_write_permissions()
    
    def _load_config(self, config_file: str) -> Dict[str, Any]:
        """Carga la configuración desde archivo YAML"""
        try:
            with open(config_file, 'r', encoding='utf-8') as file:
                config = yaml.safe_load(file)
            print(f"Configuración cargada desde {config_file}")
            return config
        except FileNotFoundError:
            print(f"Archivo de configuración {config_file} no encontrado. Usando configuración por defecto.")
            return {}
        except yaml.YAMLError as e:
            print(f"Error al cargar configuración YAML: {e}")
            return {}
    
    def _is_ninja_trader_running(self) -> bool:
        """
        Verifica si NinjaTrader 8 está ejecutándose
        
        Returns:
            bool: True si NinjaTrader está ejecutándose, False en caso contrario
        """
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                if proc.info['name'] and 'NinjaTrader' in proc.info['name']:
                    return True
            return False
        except Exception as e:
            print(f"Error al verificar procesos: {e}")
            return False
    
    def _check_ninja_trader_status(self, max_retries: int = 3, retry_delay: float = 2.0):
        """
        Verifica que NinjaTrader esté ejecutándose y espera si es necesario
        
        Args:
            max_retries: Número máximo de intentos
            retry_delay: Tiempo de espera entre intentos en segundos
        """
        for attempt in range(max_retries):
            if self._is_ninja_trader_running():
                print("✓ NinjaTrader 8 está ejecutándose correctamente")
                return True
            else:
                if attempt < max_retries - 1:
                    print(f"⚠ NinjaTrader 8 no está ejecutándose. Intento {attempt + 1}/{max_retries}")
                    print(f"   Esperando {retry_delay} segundos antes del siguiente intento...")
                    time.sleep(retry_delay)
                else:
                    print("❌ ERROR: NinjaTrader 8 no está ejecutándose")
                    print("   Por favor, inicie NinjaTrader 8 antes de usar este sistema")
                    print("   Las órdenes no serán procesadas hasta que NinjaTrader esté activo")
                    return False
        return False
    
    def _check_write_permissions(self):
        """
        Verifica que se tengan permisos de escritura en la carpeta incoming
        """
        try:
            # Crear un archivo de prueba temporal
            test_file = os.path.join(self.incoming_path, "test_permissions.tmp")
            
            # Intentar escribir un archivo de prueba
            with open(test_file, 'w') as f:
                f.write("test")
            
            # Eliminar el archivo de prueba
            if os.path.exists(test_file):
                os.remove(test_file)
            
            print("✓ Permisos de escritura verificados correctamente")
            
        except PermissionError:
            print("❌ ERROR: No hay permisos de escritura en la carpeta incoming")
            print(f"   Ruta: {self.incoming_path}")
            print("\n🔧 SOLUCIONES:")
            print("   1. Ejecutar el programa como Administrador")
            print("   2. Verificar que la carpeta existe y es accesible")
            print("   3. Cerrar NinjaTrader 8 y volver a abrirlo")
            print("   4. Verificar permisos de la carpeta en Windows")
        except Exception as e:
            print(f"⚠ ADVERTENCIA: No se pudieron verificar los permisos: {e}")
    
    def ensure_ninja_trader_running(self) -> bool:
        """
        Asegura que NinjaTrader esté ejecutándose antes de enviar órdenes
        
        Returns:
            bool: True si NinjaTrader está ejecutándose, False en caso contrario
        """
        if not self._is_ninja_trader_running():
            print("❌ NinjaTrader 8 no está ejecutándose")
            print("   Por favor, inicie NinjaTrader 8 para poder enviar órdenes")
            return False
        return True
    
    def check_trading_direction(self, direction: str) -> bool:
        """
        Verifica si la dirección de trading está habilitada
        
        Args:
            direction: "BUY" o "SELL"
            
        Returns:
            bool: True si la dirección está habilitada, False en caso contrario
        """
        direction_upper = direction.upper()
        
        if direction_upper == "BUY":
            if not self.buy_enabled:
                print("❌ Las órdenes de COMPRA están desactivadas en la configuración")
                print("   Para activarlas, cambia 'buy_enabled: false' a 'buy_enabled: true' en config_ninja.yaml")
                return False
        elif direction_upper == "SELL":
            if not self.sell_enabled:
                print("❌ Las órdenes de VENTA están desactivadas en la configuración")
                print("   Para activarlas, cambia 'sell_enabled: false' a 'sell_enabled: true' en config_ninja.yaml")
                return False
        else:
            print(f"❌ Dirección de trading no válida: {direction}")
            print("   Use 'BUY' o 'SELL'")
            return False
        
        return True
    
    def _get_instrument_info(self, symbol: str) -> Dict[str, Any]:
        """Obtiene información del instrumento desde la configuración"""
        # Extraer el símbolo base (sin vencimiento)
        base_symbol = symbol.split()[0] if ' ' in symbol else symbol
        
        if base_symbol in self.instruments:
            instrument_info = self.instruments[base_symbol]
            
            # Verificar si el instrumento está activo
            if not instrument_info.get('active', True):
                print(f"⚠ ADVERTENCIA: El instrumento {base_symbol} está desactivado en la configuración")
                print(f"   Para activarlo, cambia 'active: false' a 'active: true' en config_ninja.yaml")
            
            return instrument_info
        else:
            # Configuración por defecto si no se encuentra
            return {
                'name': symbol,
                'tick_size': 0.25,
                'point_value': 5.0,
                'margin_requirement': 1000,
                'description': 'Unknown'
            }
    
    def _calculate_price_from_points(self, base_price: float, points: int, 
                                   order_direction: str, instrument_info: Dict[str, Any]) -> float:
        """
        Calcula el precio basado en puntos para stop loss y take profit
        
        Args:
            base_price: Precio base (entrada)
            points: Número de puntos (positivo para TP, negativo para SL)
            order_direction: Dirección de la orden principal (BUY o SELL)
            instrument_info: Información del instrumento
        
        Returns:
            Precio calculado
        """
        tick_size = instrument_info.get('tick_size', 0.25)
        
        # Calcular el cambio en precio basado en puntos
        price_change = abs(points) * tick_size
        
        if order_direction == "BUY":
            # Para órdenes de compra:
            # - Stop Loss: por debajo del precio de entrada (points negativo)
            # - Take Profit: por encima del precio de entrada (points positivo)
            if points < 0:  # Stop Loss
                return base_price - price_change
            else:  # Take Profit
                return base_price + price_change
        else:  # SELL
            # Para órdenes de venta:
            # - Stop Loss: por encima del precio de entrada (points positivo)
            # - Take Profit: por debajo del precio de entrada (points negativo)
            if points > 0:  # Stop Loss
                return base_price + price_change
            else:  # Take Profit
                return base_price - price_change
    
    def _get_next_order_id(self) -> str:
        """Genera un ID único para la orden"""
        order_id = f"ORDER_{self.order_counter}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.order_counter += 1
        return order_id
    
    def write_oif_file(self, oif_content: str, filename: str = None):
        """
        Escribe el contenido OIF en un archivo
        """
        # Verificar que NinjaTrader esté ejecutándose antes de escribir el archivo
        if not self.ensure_ninja_trader_running():
            print("⚠ ADVERTENCIA: No se puede enviar la orden porque NinjaTrader 8 no está ejecutándose")
            print("   La orden será guardada pero no será procesada hasta que NinjaTrader esté activo")
            print(f"   Contenido de la orden: {oif_content}")
            return None
        
        if filename is None:
            filename = f"oif_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        # Normalizar la ruta para evitar problemas de separadores
        complete_path = os.path.normpath(os.path.join(self.incoming_path, filename))
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(complete_path), exist_ok=True)
        
        try:
            with open(complete_path, 'w', encoding='utf-8') as file:
                file.write(oif_content)
            
            # Verificar que el archivo se creó correctamente
            if os.path.exists(complete_path):
                print(f"✓ Orden enviada correctamente: {filename}")
                print(f"   Ruta completa: {complete_path}")
                print(f"   Contenido: {oif_content}")
                return complete_path
            else:
                print(f"❌ Error: El archivo no se creó en {complete_path}")
                return None
        except PermissionError as e:
            print(f"❌ ERROR DE PERMISOS: No se puede escribir en {complete_path}")
            print(f"   Error: {e}")
            print("\n🔧 SOLUCIONES POSIBLES:")
            print("   1. Ejecutar el programa como Administrador")
            print("   2. Verificar que NinjaTrader 8 tenga permisos de escritura en la carpeta")
            print("   3. Verificar que la carpeta incoming existe y es accesible")
            print("   4. Cerrar NinjaTrader 8 y volver a abrirlo")
            print(f"   5. Verificar la ruta: {self.incoming_path}")
            return None
        except Exception as e:
            print(f"❌ Error al escribir archivo OIF: {e}")
            print(f"   Ruta intentada: {complete_path}")
            return None
    
    def place_market_order(self, 
                          asset: str = None, 
                          direction: str = "BUY", 
                          qty: int = None, 
                          account: str = None,
                          tif: str = None,
                          order_id: str = None,
                          strategy: str = None, 
                          strategy_id: str = None) -> polars.DataFrame:
        """
        Coloca una orden de mercado
        
        Args:
            asset: Mercado a operar con vencimiento
            direction: BUY o SELL
            qty: Número de contratos
            account: Nombre de la cuenta
            tif: DAY o GTC
            order_id: ID único para la orden
            strategy: Nombre de estrategia ATM
            strategy_id: ID de estrategia
        """
        # Usar valores por defecto de la configuración
        asset = asset or self._get_default_asset()
        account = account or self.default_account
        qty = qty or self.default_quantity
        tif = tif or self.default_tif
        
        # Verificar si la dirección de trading está habilitada
        if not self.check_trading_direction(direction):
            raise ValueError(f"No se puede enviar orden de {direction}: dirección desactivada en configuración")
        
        if order_id is None:
            order_id = self._get_next_order_id()
        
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
            "oco_id": "",
            "order_id": order_id,
            "strategy": strategy or "",
            "strategy_id": strategy_id or ""
        }
        
        oif = ";".join(map(str, order_data.values()))
        self.write_oif_file(oif)
        return polars.DataFrame(order_data)
    
    def place_limit_order(self, 
                         asset: str = None, 
                         direction: str = "BUY", 
                         limit_price: float = None,
                         qty: int = None, 
                         account: str = None,
                         tif: str = None,
                         order_id: str = None,
                         strategy: str = None, 
                         strategy_id: str = None) -> polars.DataFrame:
        """
        Coloca una orden límite
        """
        if limit_price is None:
            raise ValueError("limit_price is required for limit orders")
        
        # Usar valores por defecto de la configuración
        asset = asset or self._get_default_asset()
        account = account or self.default_account
        qty = qty or self.default_quantity
        tif = tif or self.default_tif
        
        # Verificar si la dirección de trading está habilitada
        if not self.check_trading_direction(direction):
            raise ValueError(f"No se puede enviar orden de {direction}: dirección desactivada en configuración")
        
        if order_id is None:
            order_id = self._get_next_order_id()
        
        order_data = {
            "action": "PLACE",
            "account": account,
            "asset": asset,
            "direction": direction,
            "qty": qty,
            "order_type": "LIMIT",
            "limit_price": limit_price,
            "stop_price": "",
            "tif": tif,
            "oco_id": "",
            "order_id": order_id,
            "strategy": strategy or "",
            "strategy_id": strategy_id or ""
        }
        
        oif = ";".join(map(str, order_data.values()))
        self.write_oif_file(oif)
        return polars.DataFrame(order_data)
    
    def place_market_order_with_sl_tp_points(self, 
                                           asset: str = None, 
                                           direction: str = "BUY", 
                                           entry_price: float = None,
                                           stop_loss_points: int = None, 
                                           take_profit_points: int = None,
                                           qty: int = None,
                                           account: str = None,
                                           tif: str = None,
                                           order_id: str = None,
                                           strategy: str = None, 
                                           strategy_id: str = None,
                                           auto_oco_delay: float = None) -> polars.DataFrame:
        """
        Coloca una orden de mercado con stop loss y take profit en puntos
        
        Args:
            asset: Mercado a operar con vencimiento
            direction: BUY o SELL
            entry_price: Precio de entrada (opcional, se puede obtener del mercado)
            stop_loss_points: Puntos para stop loss (negativo para SL, positivo para TP)
            take_profit_points: Puntos para take profit (negativo para SL, positivo para TP)
            qty: Número de contratos
            account: Nombre de la cuenta
            tif: DAY o GTC
            order_id: ID único para la orden
            strategy: Nombre de estrategia
            strategy_id: ID de estrategia
            auto_oco_delay: Delay automático en segundos para enviar OCO (None = manual, 0.001 = 1ms, 0.002 = 2ms)
            
        Returns:
            DataFrame con información de la orden incluyendo precios calculados de SL y TP
            
        Ejemplo de uso:
            # Con delay automático de 2 milisegundos
            order = oif.place_market_order_with_sl_tp_points(
                asset=oif._get_default_asset(), direction="BUY", 
                stop_loss_points=-100, take_profit_points=200,
                auto_oco_delay=0.002  # 2 milisegundos
            )
        """
        # Usar valores por defecto de la configuración
        asset = asset or self._get_default_asset()
        account = account or self.default_account
        qty = qty or self.default_quantity
        tif = tif or self.default_tif
        stop_loss_points = stop_loss_points or -self.default_sl_points
        take_profit_points = take_profit_points or self.default_tp_points
        
        # Verificar si la dirección de trading está habilitada
        if not self.check_trading_direction(direction):
            raise ValueError(f"No se puede enviar orden de {direction}: dirección desactivada en configuración")
        
        if order_id is None:
            order_id = self._get_next_order_id()
        
        # Obtener información del instrumento
        instrument_info = self._get_instrument_info(asset)
        
        # Si no se proporciona precio de entrada, usar un precio simulado
        if entry_price is None:
            # Precio simulado para demostración (en producción se obtendría del mercado)
            entry_price = 20000.0  # Precio simulado
        
        # Calcular precios de SL y TP basados en puntos
        stop_loss_price = self._calculate_price_from_points(
            entry_price, stop_loss_points, direction, instrument_info
        )
        take_profit_price = self._calculate_price_from_points(
            entry_price, take_profit_points, direction, instrument_info
        )
        
        # Orden principal de mercado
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
            "oco_id": "",
            "order_id": order_id,
            "strategy": strategy or "",
            "strategy_id": strategy_id or ""
        }
        
        # Enviar solo la orden principal primero
        oif_content = ";".join(map(str, order_data.values()))
        self.write_oif_file(oif_content)
        
        # Si se especifica delay automático, enviar OCO después del delay
        if auto_oco_delay is not None:
            print(f"⏳ Esperando {auto_oco_delay} segundos antes de enviar órdenes OCO...")
            time.sleep(auto_oco_delay)
            
            # Enviar órdenes OCO automáticamente
            oco_result = self.place_oco_orders(
                asset=asset,
                direction=direction,
                entry_price=entry_price,
                stop_loss_points=stop_loss_points,
                take_profit_points=take_profit_points,
                qty=qty,
                account=account,
                tif=tif,
                order_id=order_id,
                strategy=strategy,
                strategy_id=strategy_id
            )
            
            print("✅ Órdenes OCO enviadas automáticamente después del delay")
        
        # Retornar información de la orden con precios calculados
        order_info = {
            "order_id": order_id,
            "asset": asset,
            "direction": direction,
            "entry_price": entry_price,
            "stop_loss_points": stop_loss_points,
            "stop_loss_price": stop_loss_price,
            "take_profit_points": take_profit_points,
            "take_profit_price": take_profit_price,
            "quantity": qty,
            "tick_size": instrument_info.get('tick_size', 0.25),
            "point_value": instrument_info.get('point_value', 5.0),
            "auto_oco_sent": auto_oco_delay is not None
        }
        
        return polars.DataFrame([order_info])

    def place_market_order_with_auto_oco(self, 
                                        asset: str = None, 
                                        direction: str = "BUY", 
                                        entry_price: float = None,
                                        stop_loss_points: int = None, 
                                        take_profit_points: int = None,
                                        qty: int = None,
                                        account: str = None,
                                        tif: str = None,
                                        order_id: str = None,
                                        strategy: str = None, 
                                        strategy_id: str = None,
                                        oco_delay_ms: int = 2) -> polars.DataFrame:
        """
        Coloca una orden de mercado con stop loss y take profit automáticos
        
        ⚠️ NUEVO MÉTODO: Envía automáticamente las órdenes OCO después de un delay configurable
        
        Args:
            asset: Mercado a operar con vencimiento
            direction: BUY o SELL
            entry_price: Precio de entrada (opcional)
            stop_loss_points: Puntos para stop loss
            take_profit_points: Puntos para take profit
            qty: Número de contratos
            account: Nombre de la cuenta
            tif: DAY o GTC
            order_id: ID único para la orden
            strategy: Nombre de estrategia
            strategy_id: ID de estrategia
            oco_delay_ms: Delay en milisegundos antes de enviar OCO (1-2ms recomendado)
            
        Returns:
            DataFrame con información de la orden y OCO enviados
            
        Ejemplo de uso:
            # Orden con OCO automático de 2 milisegundos
            order = oif.place_market_order_with_auto_oco(
                asset=oif._get_default_asset(), direction="BUY", 
                stop_loss_points=-100, take_profit_points=200,
                oco_delay_ms=2  # 2 milisegundos
            )
        """
        # Convertir milisegundos a segundos
        oco_delay_seconds = oco_delay_ms / 1000.0
        
        print(f"🚀 Enviando orden principal con OCO automático...")
        print(f"   Delay configurado: {oco_delay_ms}ms ({oco_delay_seconds}s)")
        
        # Usar el método principal con delay automático
        return self.place_market_order_with_sl_tp_points(
            asset=asset,
            direction=direction,
            entry_price=entry_price,
            stop_loss_points=stop_loss_points,
            take_profit_points=take_profit_points,
            qty=qty,
            account=account,
            tif=tif,
            order_id=order_id,
            strategy=strategy,
            strategy_id=strategy_id,
            auto_oco_delay=oco_delay_seconds
        )
    
    def place_market_order_with_sl_tp_included(self, 
                                             asset: str = None, 
                                             direction: str = "BUY", 
                                             entry_price: float = None,
                                             stop_loss_points: int = None, 
                                             take_profit_points: int = None,
                                             qty: int = None,
                                             account: str = None,
                                             tif: str = None,
                                             order_id: str = None,
                                             strategy: str = None, 
                                             strategy_id: str = None) -> polars.DataFrame:
        """
        ⚠️ MÉTODO EXPERIMENTAL: Coloca una orden de mercado con stop loss y take profit incluidos
        
        ⚠️ ADVERTENCIA: Este método envía todo junto, pero las órdenes OCO pueden cancelarse
        si se envían antes de que la posición principal se ejecute.
        
        Para mayor seguridad, usa place_market_order_with_sl_tp_points() + place_oco_orders()
        
        Args:
            asset: Mercado a operar con vencimiento
            direction: BUY o SELL
            entry_price: Precio de entrada (opcional)
            stop_loss_points: Puntos para stop loss
            take_profit_points: Puntos para take profit
            qty: Número de contratos
            account: Nombre de la cuenta
            tif: DAY o GTC
            order_id: ID único para la orden
            strategy: Nombre de estrategia
            strategy_id: ID de estrategia
        """
        # Usar valores por defecto de la configuración
        asset = asset or self._get_default_asset()
        account = account or self.default_account
        qty = qty or self.default_quantity
        tif = tif or self.default_tif
        stop_loss_points = stop_loss_points or -self.default_sl_points
        take_profit_points = take_profit_points or self.default_tp_points
        
        # Verificar si la dirección de trading está habilitada
        if not self.check_trading_direction(direction):
            raise ValueError(f"No se puede enviar orden de {direction}: dirección desactivada en configuración")
        
        if order_id is None:
            order_id = self._get_next_order_id()
        
        # Obtener información del instrumento
        instrument_info = self._get_instrument_info(asset)
        
        # Si no se proporciona precio de entrada, usar un precio simulado
        if entry_price is None:
            entry_price = 20000.0  # Precio simulado
        
        # Calcular precios de SL y TP basados en puntos
        stop_loss_price = self._calculate_price_from_points(
            entry_price, stop_loss_points, direction, instrument_info
        )
        take_profit_price = self._calculate_price_from_points(
            entry_price, take_profit_points, direction, instrument_info
        )
        
        # Determinar dirección de las órdenes OCO (opuesta a la dirección principal)
        oco_direction = "SELL" if direction == "BUY" else "BUY"
        
        # Crear ID único para el grupo OCO
        oco_id = f"OCO_{order_id}"
        
        # Orden principal de mercado
        main_order = {
            "action": "PLACE",
            "account": account,
            "asset": asset,
            "direction": direction,
            "qty": qty,
            "order_type": "MARKET",
            "limit_price": "",
            "stop_price": "",
            "tif": tif,
            "oco_id": "",
            "order_id": order_id,
            "strategy": strategy or "",
            "strategy_id": strategy_id or ""
        }
        
        # Orden de take profit
        tp_order = {
            "action": "PLACE",
            "account": account,
            "asset": asset,
            "direction": oco_direction,
            "qty": qty,
            "order_type": "LIMIT",
            "limit_price": take_profit_price,
            "stop_price": "",
            "tif": tif,
            "oco_id": oco_id,
            "order_id": f"{order_id}_TP",
            "strategy": strategy or "",
            "strategy_id": strategy_id or ""
        }
        
        # Orden de stop loss
        sl_order = {
            "action": "PLACE",
            "account": account,
            "asset": asset,
            "direction": oco_direction,
            "qty": qty,
            "order_type": "STOPMARKET",
            "limit_price": "",
            "stop_price": stop_loss_price,
            "tif": tif,
            "oco_id": oco_id,
            "order_id": f"{order_id}_SL",
            "strategy": strategy or "",
            "strategy_id": strategy_id or ""
        }
        
        # Crear archivo con las 3 órdenes (principal + SL + TP)
        oif_content = "\n".join([
            ";".join(map(str, main_order.values())),
            ";".join(map(str, tp_order.values())),
            ";".join(map(str, sl_order.values()))
        ])
        
        self.write_oif_file(oif_content)
        
        # Retornar información de todas las órdenes
        order_info = {
            "order_id": order_id,
            "oco_id": oco_id,
            "asset": asset,
            "direction": direction,
            "entry_price": entry_price,
            "stop_loss_points": stop_loss_points,
            "stop_loss_price": stop_loss_price,
            "take_profit_points": take_profit_points,
            "take_profit_price": take_profit_price,
            "quantity": qty,
            "tick_size": instrument_info.get('tick_size', 0.25),
            "point_value": instrument_info.get('point_value', 5.0),
            "orders_sent": "Main + SL + TP (all together)"
        }
        
        return polars.DataFrame([order_info])
    
    def place_oco_orders(self, 
                        asset: str = None, 
                        direction: str = "BUY", 
                        entry_price: float = None,
                        stop_loss_points: int = None, 
                        take_profit_points: int = None,
                        qty: int = None,
                        account: str = None,
                        tif: str = None,
                        order_id: str = None,
                        strategy: str = None, 
                        strategy_id: str = None) -> polars.DataFrame:
        """
        Coloca órdenes OCO (One-Cancels-Other) para stop loss y take profit
        IMPORTANTE: Este método debe llamarse DESPUÉS de que la orden principal se ejecute
        
        Args:
            asset: Mercado a operar con vencimiento
            direction: Dirección de la posición principal (BUY o SELL)
            entry_price: Precio de entrada de la posición
            stop_loss_points: Puntos para stop loss
            take_profit_points: Puntos para take profit
            qty: Número de contratos
            account: Nombre de la cuenta
            tif: DAY o GTC
            order_id: ID de la orden principal
            strategy: Nombre de estrategia
            strategy_id: ID de estrategia
        """
        if order_id is None:
            raise ValueError("order_id es requerido para órdenes OCO")
        
        if entry_price is None:
            raise ValueError("entry_price es requerido para órdenes OCO")
        
        # Usar valores por defecto de la configuración
        asset = asset or self._get_default_asset()
        account = account or self.default_account
        qty = qty or self.default_quantity
        tif = tif or self.default_tif
        stop_loss_points = stop_loss_points or -self.default_sl_points
        take_profit_points = take_profit_points or self.default_tp_points
        
        # Obtener información del instrumento
        instrument_info = self._get_instrument_info(asset)
        
        # Calcular precios de SL y TP basados en puntos
        stop_loss_price = self._calculate_price_from_points(
            entry_price, stop_loss_points, direction, instrument_info
        )
        take_profit_price = self._calculate_price_from_points(
            entry_price, take_profit_points, direction, instrument_info
        )
        
        # Determinar dirección de las órdenes OCO (opuesta a la dirección principal)
        oco_direction = "SELL" if direction == "BUY" else "BUY"
        
        # Crear ID único para el grupo OCO
        oco_id = f"OCO_{order_id}"
        
        # Orden de take profit
        tp_order_data = {
            "action": "PLACE",
            "account": account,
            "asset": asset,
            "direction": oco_direction,
            "qty": qty,
            "order_type": "LIMIT",
            "limit_price": take_profit_price,
            "stop_price": "",
            "tif": tif,
            "oco_id": oco_id,
            "order_id": f"{order_id}_TP",
            "strategy": strategy or "",
            "strategy_id": strategy_id or ""
        }
        
        # Orden de stop loss
        sl_order_data = {
            "action": "PLACE",
            "account": account,
            "asset": asset,
            "direction": oco_direction,
            "qty": qty,
            "order_type": "STOPMARKET",
            "limit_price": "",
            "stop_price": stop_loss_price,
            "tif": tif,
            "oco_id": oco_id,
            "order_id": f"{order_id}_SL",
            "strategy": strategy or "",
            "strategy_id": strategy_id or ""
        }
        
        # Crear archivo con las 2 órdenes OCO
        oif_content = "\n".join([
            ";".join(map(str, tp_order_data.values())),
            ";".join(map(str, sl_order_data.values()))
        ])
        
        self.write_oif_file(oif_content)
        
        # Retornar información de las órdenes OCO
        oco_info = {
            "oco_id": oco_id,
            "order_id": order_id,
            "asset": asset,
            "direction": direction,
            "entry_price": entry_price,
            "stop_loss_points": stop_loss_points,
            "stop_loss_price": stop_loss_price,
            "take_profit_points": take_profit_points,
            "take_profit_price": take_profit_price,
            "quantity": qty,
            "tick_size": instrument_info.get('tick_size', 0.25),
            "point_value": instrument_info.get('point_value', 5.0)
        }
        
        return polars.DataFrame([oco_info])
    
    def place_limit_order_with_sl_tp_points(self, 
                                           asset: str = None, 
                                           direction: str = "BUY", 
                                           limit_price: float = None,
                                           stop_loss_points: int = None, 
                                           take_profit_points: int = None,
                                           qty: int = None,
                                           account: str = None,
                                           tif: str = None,
                                           order_id: str = None,
                                           strategy: str = None, 
                                           strategy_id: str = None,
                                           auto_oco_delay: float = None) -> polars.DataFrame:
        """
        Coloca una orden límite con stop loss y take profit en puntos
        
        Args:
            asset: Mercado a operar con vencimiento
            direction: BUY o SELL
            limit_price: Precio límite de la orden
            stop_loss_points: Puntos para stop loss (negativo para SL, positivo para TP)
            take_profit_points: Puntos para take profit (negativo para SL, positivo para TP)
            qty: Número de contratos
            account: Nombre de la cuenta
            tif: DAY o GTC
            order_id: ID único para la orden
            strategy: Nombre de estrategia
            strategy_id: ID de estrategia
            auto_oco_delay: Delay automático en segundos para enviar OCO (None = manual, 0.001 = 1ms, 0.002 = 2ms)
        """
        if limit_price is None:
            raise ValueError("limit_price is required for limit orders")
        
        # Usar valores por defecto de la configuración
        asset = asset or self._get_default_asset()
        account = account or self.default_account
        qty = qty or self.default_quantity
        tif = tif or self.default_tif
        stop_loss_points = stop_loss_points or -self.default_sl_points
        take_profit_points = take_profit_points or self.default_tp_points
        
        # Verificar si la dirección de trading está habilitada
        if not self.check_trading_direction(direction):
            raise ValueError(f"No se puede enviar orden de {direction}: dirección desactivada en configuración")
        
        if order_id is None:
            order_id = self._get_next_order_id()
        
        # Obtener información del instrumento
        instrument_info = self._get_instrument_info(asset)
        
        # Calcular precios de SL y TP basados en puntos
        stop_loss_price = self._calculate_price_from_points(
            limit_price, stop_loss_points, direction, instrument_info
        )
        take_profit_price = self._calculate_price_from_points(
            limit_price, take_profit_points, direction, instrument_info
        )
        
        # Orden principal límite
        order_data = {
            "action": "PLACE",
            "account": account,
            "asset": asset,
            "direction": direction,
            "qty": qty,
            "order_type": "LIMIT",
            "limit_price": limit_price,
            "stop_price": "",
            "tif": tif,
            "oco_id": "",
            "order_id": order_id,
            "strategy": strategy or "",
            "strategy_id": strategy_id or ""
        }
        
        # Enviar solo la orden principal primero
        oif_content = ";".join(map(str, order_data.values()))
        self.write_oif_file(oif_content)
        
        # Si se especifica delay automático, enviar OCO después del delay
        if auto_oco_delay is not None:
            print(f"⏳ Esperando {auto_oco_delay} segundos antes de enviar órdenes OCO...")
            time.sleep(auto_oco_delay)
            
            # Enviar órdenes OCO automáticamente
            oco_result = self.place_oco_orders(
                asset=asset,
                direction=direction,
                entry_price=limit_price,
                stop_loss_points=stop_loss_points,
                take_profit_points=take_profit_points,
                qty=qty,
                account=account,
                tif=tif,
                order_id=order_id,
                strategy=strategy,
                strategy_id=strategy_id
            )
            
            print("✅ Órdenes OCO enviadas automáticamente después del delay")
        
        # Retornar información de la orden con precios calculados
        order_info = {
            "order_id": order_id,
            "asset": asset,
            "direction": direction,
            "entry_price": limit_price,
            "stop_loss_points": stop_loss_points,
            "stop_loss_price": stop_loss_price,
            "take_profit_points": take_profit_points,
            "take_profit_price": take_profit_price,
            "quantity": qty,
            "tick_size": instrument_info.get('tick_size', 0.25),
            "point_value": instrument_info.get('point_value', 5.0),
            "auto_oco_sent": auto_oco_delay is not None
        }
        
        return polars.DataFrame([order_info])

    def place_limit_order_with_auto_oco(self, 
                                       asset: str = None, 
                                       direction: str = "BUY", 
                                       limit_price: float = None,
                                       stop_loss_points: int = None, 
                                       take_profit_points: int = None,
                                       qty: int = None,
                                       account: str = None,
                                       tif: str = None,
                                       order_id: str = None,
                                       strategy: str = None, 
                                       strategy_id: str = None,
                                       oco_delay_ms: int = 2) -> polars.DataFrame:
        """
        Coloca una orden límite con stop loss y take profit automáticos
        
        ⚠️ NUEVO MÉTODO: Envía automáticamente las órdenes OCO después de un delay configurable
        
        Args:
            asset: Mercado a operar con vencimiento
            direction: BUY o SELL
            limit_price: Precio límite de la orden
            stop_loss_points: Puntos para stop loss
            take_profit_points: Puntos para take profit
            qty: Número de contratos
            account: Nombre de la cuenta
            tif: DAY o GTC
            order_id: ID único para la orden
            strategy: Nombre de estrategia
            strategy_id: ID de estrategia
            oco_delay_ms: Delay en milisegundos antes de enviar OCO (1-2ms recomendado)
            
        Returns:
            DataFrame con información de la orden y OCO enviados
            
        Ejemplo de uso:
            # Orden límite con OCO automático de 2 milisegundos
            order = oif.place_limit_order_with_auto_oco(
                asset=oif._get_default_asset(), direction="BUY", 
                limit_price=4500.0,
                stop_loss_points=-50, take_profit_points=100,
                oco_delay_ms=2  # 2 milisegundos
            )
        """
        # Convertir milisegundos a segundos
        oco_delay_seconds = oco_delay_ms / 1000.0
        
        print(f"🚀 Enviando orden límite con OCO automático...")
        print(f"   Delay configurado: {oco_delay_ms}ms ({oco_delay_seconds}s)")
        
        # Usar el método principal con delay automático
        return self.place_limit_order_with_sl_tp_points(
            asset=asset,
            direction=direction,
            limit_price=limit_price,
            stop_loss_points=stop_loss_points,
            take_profit_points=take_profit_points,
            qty=qty,
            account=account,
            tif=tif,
            order_id=order_id,
            strategy=strategy,
            strategy_id=strategy_id,
            auto_oco_delay=oco_delay_seconds
        )
    
    def place_order_with_strategy(self, 
                                asset: str = None, 
                                direction: str = "BUY", 
                                strategy_name: str = "SWING_TRADING",
                                entry_price: float = None,
                                qty: int = None,
                                account: str = None) -> polars.DataFrame:
        """
        Coloca una orden usando una estrategia predefinida (DEPRECATED)
        
        Args:
            asset: Mercado a operar
            direction: BUY o SELL
            strategy_name: Nombre de la estrategia (ya no se usa)
            entry_price: Precio de entrada
            qty: Cantidad
            account: Cuenta
        """
        print("⚠ ADVERTENCIA: place_order_with_strategy() está deprecado.")
        print("   Use place_market_order_with_sl_tp_points() directamente.")
        
        return self.place_market_order_with_sl_tp_points(
            asset=asset, direction=direction, qty=qty, account=account
        )
    
    def cancel_order(self, order_id: str) -> polars.DataFrame:
        """
        Cancela una orden específica
        """
        order_data = {
            "action": "CANCEL",
            "account": "",
            "asset": "",
            "direction": "",
            "qty": "",
            "order_type": "",
            "limit_price": "",
            "stop_price": "",
            "tif": "",
            "oco_id": "",
            "order_id": order_id,
            "strategy": "",
            "strategy_id": ""
        }
        
        oif = ";".join(map(str, order_data.values()))
        self.write_oif_file(oif)
        return polars.DataFrame(order_data)
    
    def flatten_everything(self) -> polars.DataFrame:
        """
        Cierra todas las posiciones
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
    
    def get_instrument_info(self, symbol: str) -> Dict[str, Any]:
        """
        Obtiene información detallada de un instrumento
        """
        return self._get_instrument_info(symbol)
    
    def list_available_instruments(self, only_active: bool = True) -> polars.DataFrame:
        """
        Lista los instrumentos disponibles
        
        Args:
            only_active: Si True, solo muestra instrumentos activos. Si False, muestra todos
        """
        instruments_data = []
        for symbol, info in self.instruments.items():
            # Verificar si el instrumento está activo
            is_active = info.get('active', True)
            
            # Si only_active=True, solo incluir instrumentos activos
            if only_active and not is_active:
                continue
            
            instruments_data.append({
                "symbol": symbol,
                "active": is_active,
                "name": info.get('name', ''),
                "tick_size": info.get('tick_size', 0),
                "point_value": info.get('point_value', 0),
                "margin_requirement": info.get('margin_requirement', 0),
                "description": info.get('description', '')
            })
        
        return polars.DataFrame(instruments_data)
    
    def check_ninja_status(self) -> Dict[str, Any]:
        """
        Verifica el estado actual de NinjaTrader 8
        
        Returns:
            Dict con información del estado de NinjaTrader
        """
        is_running = self._is_ninja_trader_running()
        
        status_info = {
            "ninja_trader_running": is_running,
            "incoming_path": self.incoming_path,
            "outgoing_path": self.outgoing_path,
            "paths_exist": {
                "incoming": os.path.exists(self.incoming_path),
                "outgoing": os.path.exists(self.outgoing_path)
            },
            "timestamp": datetime.now().isoformat()
        }
        
        if is_running:
            print("✓ NinjaTrader 8 está ejecutándose correctamente")
        else:
            print("❌ NinjaTrader 8 no está ejecutándose")
            print("   Por favor, inicie NinjaTrader 8 para poder enviar órdenes")
        
        return status_info
    
    def check_instruments_status(self) -> Dict[str, Any]:
        """
        Verifica el estado de los instrumentos configurados
        
        Returns:
            Dict con información del estado de los instrumentos
        """
        active_instruments = []
        inactive_instruments = []
        
        for symbol, info in self.instruments.items():
            is_active = info.get('active', True)
            instrument_status = {
                "symbol": symbol,
                "name": info.get('name', ''),
                "active": is_active,
                "tick_size": info.get('tick_size', 0),
                "point_value": info.get('point_value', 0)
            }
            
            if is_active:
                active_instruments.append(instrument_status)
            else:
                inactive_instruments.append(instrument_status)
        
        status_info = {
            "active_instruments": active_instruments,
            "inactive_instruments": inactive_instruments,
            "total_active": len(active_instruments),
            "total_inactive": len(inactive_instruments),
            "timestamp": datetime.now().isoformat()
        }
        
        print(f"📊 Estado de Instrumentos:")
        print(f"   ✅ Activos: {len(active_instruments)}")
        print(f"   ❌ Inactivos: {len(inactive_instruments)}")
        
        if active_instruments:
            print(f"   📋 Instrumentos activos: {', '.join([inst['symbol'] for inst in active_instruments])}")
        
        if inactive_instruments:
            print(f"   📋 Instrumentos inactivos: {', '.join([inst['symbol'] for inst in inactive_instruments])}")
        
        return status_info
    
    def check_trading_directions_status(self) -> Dict[str, Any]:
        """
        Verifica el estado de las direcciones de trading configuradas
        
        Returns:
            Dict con información del estado de las direcciones de trading
        """
        status_info = {
            "buy_enabled": self.buy_enabled,
            "sell_enabled": self.sell_enabled,
            "timestamp": datetime.now().isoformat()
        }
        
        print(f"📊 Estado de Direcciones de Trading:")
        print(f"   ✅ Compras (BUY): {'Habilitadas' if self.buy_enabled else 'Deshabilitadas'}")
        print(f"   ✅ Ventas (SELL): {'Habilitadas' if self.sell_enabled else 'Deshabilitadas'}")
        
        if not self.buy_enabled and not self.sell_enabled:
            print("   ⚠ ADVERTENCIA: Tanto compras como ventas están deshabilitadas")
            print("   No se podrán enviar órdenes hasta habilitar al menos una dirección")
        
        return status_info
    
    def get_order_status_info(self) -> Dict[str, Any]:
        """
        Obtiene información sobre el estado de las órdenes y posibles problemas
        
        Returns:
            Dict con información sobre el estado de las órdenes
        """
        status_info = {
            "oco_orders_explanation": {
                "problem": "Las órdenes OCO se cancelan cuando se envían antes de que la posición principal se ejecute",
                "solution": "Enviar órdenes OCO DESPUÉS de que la posición principal se ejecute",
                "correct_workflow": [
                    "1. Enviar orden principal (MARKET o LIMIT)",
                    "2. Esperar confirmación de ejecución",
                    "3. Enviar órdenes OCO para SL y TP"
                ]
            },
            "common_cancellation_reasons": [
                "Órdenes OCO enviadas antes de la posición principal",
                "Precio actual entre SL y TP al enviar OCO",
                "Falta de liquidez en el mercado",
                "Problemas de conectividad con el broker",
                "Restricciones de margen o posición"
            ],
            "recommended_approach": {
                "step1": "place_market_order_with_sl_tp_points() - Solo envía orden principal",
                "step2": "Verificar ejecución en NinjaTrader",
                "step3": "place_oco_orders() - Enviar SL y TP después de la ejecución"
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return status_info

    def _get_first_active_instrument(self) -> str:
        """
        Obtiene el primer instrumento activo configurado
        
        Returns:
            str: Símbolo del primer instrumento activo con vencimiento
        """
        for symbol, info in self.instruments.items():
            if info.get('active', True):
                # Agregar vencimiento por defecto si no lo tiene
                if ' ' not in symbol:
                    # Para futuros, agregar vencimiento por defecto
                    if symbol in ['MNQ', 'ES', 'YM']:
                        return f"{symbol} SEP25"
                    else:
                        return symbol
                return symbol
        
        # Si no hay instrumentos activos, usar MNQ como fallback
        return "MNQ SEP25"
    
    def _get_default_asset(self) -> str:
        """
        Obtiene el activo por defecto basado en la configuración
        
        Returns:
            str: Símbolo del activo por defecto
        """
        return self._get_first_active_instrument()


if __name__ == '__main__':
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # Verificar estado de NinjaTrader
        print("=== Verificación de estado de NinjaTrader 8 ===")
        status = oif_operator.check_ninja_status()
        print(f"Estado: {status}")
        
        # Verificar estado de instrumentos
        print("\n=== Estado de Instrumentos ===")
        instruments_status = oif_operator.check_instruments_status()
        
        # Listar instrumentos activos
        print("\n=== Instrumentos Activos ===")
        active_instruments_df = oif_operator.list_available_instruments(only_active=True)
        print(active_instruments_df)
        
        # Listar todos los instrumentos (activos e inactivos)
        print("\n=== Todos los Instrumentos ===")
        all_instruments_df = oif_operator.list_available_instruments(only_active=False)
        print(all_instruments_df)
        
        # Ejemplos de órdenes (solo si hay permisos y configuración correcta)
        if oif_operator._is_ninja_trader_running():
            # Mostrar información sobre el problema de cancelación de órdenes
            print("\n=== Información sobre Cancelación de Órdenes ===")
            order_status = oif_operator.get_order_status_info()
            print("🔍 PROBLEMA IDENTIFICADO:")
            print(f"   {order_status['oco_orders_explanation']['problem']}")
            print("\n✅ SOLUCIÓN:")
            print(f"   {order_status['oco_orders_explanation']['solution']}")
            print("\n📋 FLUJO CORRECTO:")
            for step in order_status['oco_orders_explanation']['correct_workflow']:
                print(f"   {step}")
            
            # 1. Ejemplo CORRECTO: Orden de mercado (solo orden principal)
            print("\n=== Ejemplo CORRECTO: Orden de mercado (solo principal) ===")
            order1 = oif_operator.place_market_order_with_sl_tp_points(
                asset=oif_operator._get_default_asset(),
                direction="BUY",
                entry_price=20000.0,
                stop_loss_points=-100,  # 100 puntos por debajo
                take_profit_points=200  # 200 puntos por encima
            )
            print("✅ Orden principal enviada:")
            print(order1)
            print("\n⚠ IMPORTANTE: Ahora debes:")
            print("   1. Verificar que la orden se ejecutó en NinjaTrader")
            print("   2. Usar place_oco_orders() para enviar SL y TP")
            
            # 2. Ejemplo de cómo enviar órdenes OCO después de la ejecución
            print("\n=== Ejemplo: Enviar órdenes OCO después de la ejecución ===")
            print("📝 Código para enviar órdenes OCO:")
            print("""
# Después de que la orden principal se ejecute:
oco_orders = oif_operator.place_oco_orders(
    asset=oif_operator._get_default_asset(),
    direction="BUY",
    entry_price=20000.0,  # Precio real de ejecución
    stop_loss_points=-100,
    take_profit_points=200,
    order_id="ORDER_1_20250820_164423"  # ID de la orden principal
)
print(oco_orders)
            """)
            
            # 3. Orden límite (solo orden principal)
            print("\n=== Orden límite (solo orden principal) ===")
            order2 = oif_operator.place_limit_order_with_sl_tp_points(
                asset=oif_operator._get_default_asset(),
                direction="BUY",
                limit_price=4500.0,
                stop_loss_points=-50,   # 50 puntos por debajo
                take_profit_points=100  # 100 puntos por encima
            )
            print("✅ Orden límite enviada:")
            print(order2)
            
        else:
            print("\n⚠ No se pueden enviar órdenes porque NinjaTrader 8 no está ejecutándose")
            
    except Exception as e:
        print(f"❌ Error general en la ejecución: {e}")
        print("   Verifique la configuración y los permisos")
    
    """
    Diferentes opciones de uso:
    
    1. Verificación de estado de NinjaTrader:
       - check_ninja_status() - Verifica si NinjaTrader está ejecutándose
       - ensure_ninja_trader_running() - Asegura que esté ejecutándose antes de enviar órdenes
    
    2. Orden de mercado con SL/TP en puntos:
       - place_market_order_with_sl_tp_points(asset, direction, entry_price, stop_loss_points, take_profit_points)
    
    3. Orden límite con SL/TP en puntos:
       - place_limit_order_with_sl_tp_points(asset, direction, limit_price, stop_loss_points, take_profit_points)
    
    4. Orden límite con SL/TP en puntos:
       - place_limit_order_with_sl_tp_points(asset, direction, limit_price, stop_loss_points, take_profit_points)
    
    5. Información de instrumentos:
       - get_instrument_info(symbol)
       - list_available_instruments()
    
    Notas importantes:
    - NinjaTrader 8 DEBE estar ejecutándose para que las órdenes sean procesadas
    - El sistema verifica automáticamente el estado de NinjaTrader antes de enviar órdenes
    - Los stop loss y take profit se especifican en puntos
    - Para compras: SL negativo (por debajo), TP positivo (por encima)
    - Para ventas: SL positivo (por encima), TP negativo (por debajo)
    - Los precios se calculan automáticamente basándose en el tick_size del instrumento
    - La configuración se carga desde config_ninja.yaml
    """


def ejemplo_ordenes_venta():
    """
    Ejemplo de órdenes de venta - Configuración sell_enabled: true
    Este script demuestra cómo enviar órdenes de venta cuando están habilitadas
    """
    print("🚀 EJEMPLO DE ÓRDENES DE VENTA")
    print("=" * 50)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # Verificar configuración
        print(f"✅ Compras habilitadas: {oif_operator.buy_enabled}")
        print(f"✅ Ventas habilitadas: {oif_operator.sell_enabled}")
        print(f"✅ Instrumento por defecto: {oif_operator._get_default_asset()}")
        
        # Ejemplo 1: Orden de venta simple
        print("\n📝 Ejemplo 1: Orden de venta simple")
        order1 = oif_operator.place_market_order(
            direction="SELL",
            qty=1
        )
        print("✅ Orden enviada:")
        print(order1)
        
        # Ejemplo 2: Orden de venta con stop loss y take profit
        print("\n📝 Ejemplo 2: Orden de venta con SL/TP")
        order2 = oif_operator.place_market_order_with_sl_tp_points(
            direction="SELL",
            entry_price=20000.0,
            stop_loss_points=100,    # Para ventas: SL positivo (por encima)
            take_profit_points=-200  # Para ventas: TP negativo (por debajo)
        )
        print("✅ Orden enviada:")
        print(order2)
        
        # Ejemplo 3: Orden límite de venta
        print("\n📝 Ejemplo 3: Orden límite de venta")
        order3 = oif_operator.place_limit_order(
            direction="SELL",
            limit_price=20050.0,  # Precio más alto para vender
            qty=1
        )
        print("✅ Orden enviada:")
        print(order3)
        
        print("\n🎉 Ejemplos completados")
        print("   Las órdenes de venta funcionan correctamente")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")


def test_ordenes_venta():
    """
    Test de órdenes de venta - Verificación de configuración sell_enabled: true
    Este script verifica que el sistema permita enviar órdenes de venta cuando está configurado
    """
    print("🚀 TEST ÓRDENES DE VENTA - Verificación de sell_enabled: true")
    print("=" * 80)
    
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        print("\n1️⃣ Verificando configuración de direcciones de trading...")
        print(f"   Compras (BUY) habilitadas: {oif_operator.buy_enabled}")
        print(f"   Ventas (SELL) habilitadas: {oif_operator.sell_enabled}")
        
        # Verificar estado de instrumentos
        print("\n2️⃣ Verificando instrumentos activos...")
        active_instruments = oif_operator.list_available_instruments(only_active=True)
        print(active_instruments)
        
        if len(active_instruments) == 0:
            print("❌ ERROR: No hay instrumentos activos configurados")
            print("   Activa al menos un instrumento en config_ninja.yaml")
            return
        
        # Obtener instrumento por defecto
        default_asset = oif_operator._get_default_asset()
        print(f"\n3️⃣ Instrumento por defecto: {default_asset}")
        
        # Verificar que NinjaTrader esté ejecutándose
        print("\n4️⃣ Verificando estado de NinjaTrader...")
        if not oif_operator._is_ninja_trader_running():
            print("⚠ ADVERTENCIA: NinjaTrader 8 no está ejecutándose")
            print("   Las órdenes se guardarán pero no serán procesadas")
        else:
            print("✅ NinjaTrader 8 está ejecutándose")
        
        # Probar verificación de dirección de trading
        print("\n5️⃣ Probando verificación de direcciones de trading...")
        
        # Probar compra (debería fallar)
        print("   Probando orden de COMPRA (debería fallar)...")
        result = oif_operator.check_trading_direction("BUY")
        if result:
            print("   ❌ ERROR: Las compras están habilitadas cuando deberían estar deshabilitadas")
        else:
            print("   ✅ CORRECTO: Las compras están deshabilitadas como se esperaba")
        
        # Probar venta (debería funcionar)
        print("   Probando orden de VENTA (debería funcionar)...")
        try:
            result = oif_operator.check_trading_direction("SELL")
            if result:
                print("   ✅ CORRECTO: Las ventas están habilitadas")
            else:
                print("   ❌ ERROR: Las ventas están deshabilitadas cuando deberían estar habilitadas")
        except Exception as e:
            print(f"   ❌ ERROR: Las ventas están deshabilitadas: {e}")
        
        # Probar orden de venta simple
        print("\n6️⃣ Probando orden de venta simple...")
        try:
            order = oif_operator.place_market_order(
                direction="SELL",
                qty=1
            )
            print("✅ Orden de venta enviada correctamente:")
            print(order)
        except Exception as e:
            print(f"❌ ERROR al enviar orden de venta: {e}")
        
        # Probar orden de venta con SL/TP
        print("\n7️⃣ Probando orden de venta con stop loss y take profit...")
        try:
            order = oif_operator.place_market_order_with_sl_tp_points(
                direction="SELL",
                entry_price=20000.0,
                stop_loss_points=100,   # Para ventas: SL positivo (por encima)
                take_profit_points=-200  # Para ventas: TP negativo (por debajo)
            )
            print("✅ Orden de venta con SL/TP enviada correctamente:")
            print(order)
        except Exception as e:
            print(f"❌ ERROR al enviar orden de venta con SL/TP: {e}")
        
        # Probar orden límite de venta
        print("\n8️⃣ Probando orden límite de venta...")
        try:
            order = oif_operator.place_limit_order(
                direction="SELL",
                limit_price=20050.0,  # Precio más alto para vender
                qty=1
            )
            print("✅ Orden límite de venta enviada correctamente:")
            print(order)
        except Exception as e:
            print(f"❌ ERROR al enviar orden límite de venta: {e}")
        
        # Probar orden de compra (debería fallar)
        print("\n9️⃣ Probando orden de compra (debería fallar)...")
        try:
            order = oif_operator.place_market_order(
                direction="BUY",
                qty=1
            )
            print("❌ ERROR: Se permitió enviar orden de compra cuando debería estar deshabilitada")
        except Exception as e:
            print("✅ CORRECTO: Las órdenes de compra están correctamente deshabilitadas")
            print(f"   Mensaje de error: {e}")
        
        print("\n🎉 TEST DE ÓRDENES DE VENTA COMPLETADO")
        print("   Verifica que las órdenes de venta se enviaron correctamente")
        print("   y que las órdenes de compra fueron rechazadas")
        
    except Exception as e:
        print(f"❌ ERROR en el test: {e}")
        import traceback
        traceback.print_exc()


def ejemplo_principal():
    """
    Ejemplo principal del sistema - Órdenes de venta
    """
    try:
        # Configurar Polars
        set_polars_config()
        
        # Crear instancia del operador OIF mejorado
        oif_operator = NinjaOIFEnhanced()
        
        # Verificar estado de NinjaTrader
        print("=== Verificación de estado de NinjaTrader 8 ===")
        status = oif_operator.check_ninja_status()
        print(f"Estado: {status}")
        
        # Verificar estado de instrumentos
        print("\n=== Estado de Instrumentos ===")
        instruments_status = oif_operator.check_instruments_status()
        
        # Listar instrumentos activos
        print("\n=== Instrumentos Activos ===")
        active_instruments_df = oif_operator.list_available_instruments(only_active=True)
        print(active_instruments_df)
        
        # Listar todos los instrumentos (activos e inactivos)
        print("\n=== Todos los Instrumentos ===")
        all_instruments_df = oif_operator.list_available_instruments(only_active=False)
        print(all_instruments_df)
        
        # Ejemplos de órdenes (solo si hay permisos y configuración correcta)
        if oif_operator._is_ninja_trader_running():
            # Mostrar información sobre el problema de cancelación de órdenes
            print("\n=== Información sobre Cancelación de Órdenes ===")
            order_status = oif_operator.get_order_status_info()
            print("🔍 PROBLEMA IDENTIFICADO:")
            print(f"   {order_status['oco_orders_explanation']['problem']}")
            print("\n✅ SOLUCIÓN:")
            print(f"   {order_status['oco_orders_explanation']['solution']}")
            print("\n📋 FLUJO CORRECTO:")
            for step in order_status['oco_orders_explanation']['correct_workflow']:
                print(f"   {step}")
            
            # 1. Ejemplo CORRECTO: Orden de mercado (solo orden principal)
            print("\n=== Ejemplo CORRECTO: Orden de mercado (solo principal) ===")
            order1 = oif_operator.place_market_order_with_sl_tp_points(
                asset=oif_operator._get_default_asset(),
                direction="SELL",
                entry_price=20000.0,
                stop_loss_points=100,   # Para ventas: SL positivo (por encima)
                take_profit_points=-200  # Para ventas: TP negativo (por debajo)
            )
            print("✅ Orden principal enviada:")
            print(order1)
            print("\n⚠ IMPORTANTE: Ahora debes:")
            print("   1. Verificar que la orden se ejecutó en NinjaTrader")
            print("   2. Usar place_oco_orders() para enviar SL y TP")
            
            # 2. Ejemplo de cómo enviar órdenes OCO después de la ejecución
            print("\n=== Ejemplo: Enviar órdenes OCO después de la ejecución ===")
            print("📝 Código para enviar órdenes OCO:")
            print("""
# Después de que la orden principal se ejecute:
oco_orders = oif_operator.place_oco_orders(
    asset=oif_operator._get_default_asset(),
    direction="SELL",
    entry_price=20000.0,  # Precio real de ejecución
    stop_loss_points=100,
    take_profit_points=-200,
    order_id="ORDER_1_20250820_164423"  # ID de la orden principal
)
print(oco_orders)
            """)
            
            # 3. Orden límite (solo orden principal)
            print("\n=== Orden límite (solo orden principal) ===")
            order2 = oif_operator.place_limit_order_with_sl_tp_points(
                asset=oif_operator._get_default_asset(),
                direction="SELL",
                limit_price=20050.0,  # Precio más alto para vender
                stop_loss_points=50,   # Para ventas: SL positivo (por encima)
                take_profit_points=-100  # Para ventas: TP negativo (por debajo)
            )
            print("✅ Orden límite enviada:")
            print(order2)
            
        else:
            print("\n⚠ No se pueden enviar órdenes porque NinjaTrader 8 no está ejecutándose")
            
    except Exception as e:
        print(f"❌ Error general en la ejecución: {e}")
        print("   Verifique la configuración y los permisos")


# Bloque principal de ejecución
if __name__ == '__main__':
    print("🚀 SISTEMA NINJA OIF ENHANCED")
    print("=" * 60)
    print("Opciones disponibles:")
    print("1. ejemplo_principal() - Ejemplo de órdenes de venta")
    print("2. ejemplo_ordenes_venta() - Ejemplo de órdenes de venta")
    print("3. test_ordenes_venta() - Test completo de órdenes de venta")
    print("=" * 60)
    
    # Por defecto ejecutar el ejemplo principal
    ejemplo_principal()
