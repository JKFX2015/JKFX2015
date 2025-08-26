# TradingAlgo Framework

Framework de trading algorítmico que implementa reglas generadas por rule induction y facilita operaciones automatizadas en plataformas de trading.

![Trading Algorithm](https://img.shields.io/badge/Trading-Algorithm-blue)
![MetaTrader 5](https://img.shields.io/badge/Platform-MT5-orange)
![Python](https://img.shields.io/badge/Python-3.7+-green)

## 📊 Descripción

TradingAlgo es un framework modular diseñado para implementar y ejecutar estrategias de trading algorítmico basadas en reglas generadas mediante técnicas de rule induction. El sistema proporciona toda la infraestructura necesaria para conectar estas reglas con distintas plataformas de trading, ejecutando operaciones de manera automática.

Actualmente, el framework está optimizado para trabajar con MetaTrader 5, pero su arquitectura modular permite la futura integración con otras plataformas.

## 🚀 Características principales

- **Implementación de reglas por inducción**: Convierte fácilmente reglas generadas por algoritmos de rule induction en estrategias ejecutables
- **Integración con MetaTrader 5**: Conexión completa con la API de MT5 para operaciones en tiempo real
- **Integración con NinjaTrader 8**: Sistema OIF mejorado con verificación automática de estado
- **Arquitectura modular**: Diseño extensible para agregar nuevas plataformas de trading
- **Gestión de órdenes automatizada**: Ejecución, modificación y cierre automático de posiciones
- **Backtesting integrado**: Capacidad para probar estrategias con datos históricos
- **Gestión de riesgo**: Implementación de parámetros de control de riesgo configurables
- **Generación de informes**: Análisis detallado del rendimiento de las estrategias
- **Verificación de estado de plataformas**: Control automático del estado de NinjaTrader 8

## 🔧 Instalación

```bash
# Clonar el repositorio
git clone https://github.com/tuusuario/tradingalgo.git
cd tradingalgo
```
## Instalación **Python**

### Descargamos python

- **Descargar la version 3.12.10 de python**  :
		* Download de : [python 3.12.10](https://www.python.org/downloads/release/python-31210/)

- ** Instalarla en el directorio** :
		* C:\Python312_10


## Crear entorno virtual (recomendado)
	Una vez realizados los pasos anteriores procedemos con la instalacion.
	* Abre una ventana de comandos (cmd) o anaconda powershell.
	* Navegar hasta la carpeta donde esta el extractor.
	* Pega uno a uno los siguientes comandos.
```bash
C:\Python312_10\python.exe -m venv venv
```
```bash
venv\Scripts\activate
```
## Instalar dependencias
```bash
pip install -r requirements.txt
```

## Para activar el bot en un terminal
```
python .\trading_app.py --config .\config\Bot_JK_REGLA_1.yaml
python .\trading_app.py --config .\config\Bot_JK_REGLA_%W_R_1.yaml
```

## 📋 Requisitos previos

- MetaTrader 5 instalado (para operaciones en vivo)
- Cuenta de trading (demo o real) en un broker compatible con MT5
- NinjaTrader 8 instalado (para operaciones OIF)
- RabbitMQ Server (para integración con NinjaTrader 8)

## 🛠️ Configuración

### Configuración para MetaTrader 5

1. Copia el archivo `_metadata.json` al folder `DMRI_files` que fue obtenido al final de todo el proceso de **DMRI**

2. Configura el archivo YAML de tu estrategia (ej: `config/Bot_JK_REGLA_%W_R_1.yaml`):

```yaml
platform:
    # ... configuración de la plataforma ...
    order_comment: "FWK Market Order"  # Comentario personalizado para las órdenes
```

**Personalización del comentario de órdenes:**
- El campo `order_comment` en la sección `platform` permite personalizar el comentario que aparece en las órdenes de MetaTrader 5
- Ejemplos de comentarios útiles:
  - `"FWK Market Order"` - Comentario por defecto
  - `"JK Strategy - REGLA %W R1"` - Identificador específico de estrategia
  - `"Bot JK REGLA"` - Identificador del bot
  - `"DMRI Strategy"` - Identificador del tipo de estrategia

3. Crea un archivo .env y agrega la siguiente configuracion 
```
MT5_TIMEOUT = 60000
MT5_PORTABLE = False
CHAT_ID = CHAT_ID
TELEGRAM_TOKEN = TELEGRAM_TOKEN

MT5_LOGIN = MT5_LOGIN
MT5_PASSWORD = MT5_PASSWORD
MT5_SERVER = MT5_SERVER
MT5_PATH  = C:\Program Files\MetaTrader 5\terminal64.exe

```
4. Ejecuta el script `trading_app.py`

```bash
python trading_app.py --config config/Bot_JK_REGLA_%W_R_1.yaml
```

## 🔄 Integración con NinjaTrader 8 (RabbitMQ)

El sistema soporta la integración con NinjaTrader 8 a través de RabbitMQ para recibir datos de precios en tiempo real.

### Configuración de RabbitMQ

1. **Instalar RabbitMQ Server:**
   - Descarga e instala RabbitMQ desde [rabbitmq.com](https://www.rabbitmq.com/download.html)
   - Asegúrate de que el servicio esté ejecutándose en `localhost:5672`

2. **Configurar el indicador en NinjaTrader 8:**
   - Copia el archivo `NT8_RabbitMQ_Indicator.cs` a la carpeta de indicadores de NT8
   - Compila el indicador en NT8
   - Añade el indicador a tu gráfico

3. **Configurar el data provider RabbitMQ:**
   - Usa el archivo de configuración `config/Bot_RabbitMQ_NT8.yaml`
   - Ajusta los parámetros de conexión según tu configuración

```yaml
platform_data:
  type: "rabbitmq"
  host: "localhost"
  port: 5672
  username: "guest"
  password: "guest"
  exchange: "nt8_prices"
  queue_name: "nt8_price_queue"
  symbols:
    - name: "ETHUSD"
      timeframe: "1min"
```

4. **Probar la conexión:**
```bash
# Probar recepción de mensajes
python test_rabbitmq.py

# Enviar mensaje de prueba
python test_rabbitmq.py send
```

5. **Ejecutar con datos de NT8:**
```bash
python trading_app.py --config config/Bot_RabbitMQ_NT8.yaml
```

### Configuración para NinjaTrader 8

El sistema incluye un módulo mejorado para NinjaTrader 8 con verificación automática de estado:

#### 1. Instalación de dependencias
```bash
# Ejecutar el script de instalación automática
install_dependencies.bat

# O manualmente
pip install psutil>=5.9.0
```

#### 2. Configuración
Edita el archivo `config_ninja.yaml` para configurar:
- Rutas de carpetas incoming/outgoing
- Instrumentos disponibles
- Estrategias predefinidas
- Configuración por defecto

#### 3. Uso básico
```python
from NINJA_OIF_Enhanced import NinjaOIFEnhanced

# Crear instancia (verificación automática de estado)
oif_operator = NinjaOIFEnhanced()

# Verificar estado de NinjaTrader
status = oif_operator.check_ninja_status()

# Enviar orden con stop loss y take profit en puntos
order = oif_operator.place_market_order_with_sl_tp_points(
    asset="MNQ SEP25",
    direction="BUY",
    stop_loss_points=-100,
    take_profit_points=200
)
```

#### 4. Verificación de estado
El sistema verifica automáticamente que NinjaTrader esté ejecutándose:

- **Al inicializar**: Verifica el estado y muestra advertencias si es necesario
- **Antes de enviar órdenes**: Confirma que NinjaTrader esté activo
- **Verificación manual**: Puedes verificar el estado en cualquier momento

#### 5. Ejemplos de uso
```bash
# Ejemplo básico de verificación
python ejemplo_verificacion_ninja.py

# Prueba de comportamiento cuando NinjaTrader está cerrado
python test_ninja_offline.py
```

#### 6. Características principales
- ✅ **Verificación automática de estado**: Detecta si NinjaTrader está ejecutándose
- ✅ **Stop loss y take profit en puntos**: Calcula precios automáticamente usando la fórmula: `precio_entrada + (puntos × tick_size)`
- ✅ **Estrategias predefinidas**: Configuración de SL/TP por estrategia
- ✅ **Manejo de errores**: Advertencias claras cuando NinjaTrader no está activo
- ✅ **Monitoreo continuo**: Verificación en tiempo real del estado

#### 7. Cálculo de Stop Loss y Take Profit
- **Para órdenes BUY**: SL negativo (por debajo), TP positivo (por encima)
- **Para órdenes SELL**: SL positivo (por encima), TP negativo (por debajo)
- **Fórmula**: `precio_calculado = precio_entrada + (puntos × tick_size)`

#### 8. Mensajes del sistema
- `✓ NinjaTrader 8 está ejecutándose correctamente`
- `⚠ ADVERTENCIA: No se puede enviar la orden porque NinjaTrader 8 no está ejecutándose`
- `❌ ERROR: NinjaTrader 8 no está ejecutándose`

Para más detalles, consulta el archivo [README_VERIFICACION_NINJA.md](README_VERIFICACION_NINJA.md).

## 📁 Estructura del proyecto

```
013_trading_engine/
├── data_provider/
├── DMRI_files/
├── events/
├── notifications/
│   ├── channels/
│   ├── interfaces/
│   └── properties/
├── order_executor/
├── platform_connector/
├── portfolio/
├── position_sizer/
│   ├── interfaces/
│   ├── position_sizers/
│   └── properties/
├── risk_manager/
│   ├── interfaces/
│   ├── properties/
│   └── risk_managers/
├── signal_generator/
│   ├── interfaces/
│   ├── properties/
│   └── signals/
├── trading_director/
├── utils/
├── NINJA_OIF_Enhanced.py          # Sistema OIF mejorado para NinjaTrader 8
├── config_ninja.yaml              # Configuración para NinjaTrader 8
├── ejemplo_verificacion_ninja.py  # Ejemplo de verificación de estado
├── test_ninja_offline.py          # Prueba de comportamiento offline
└── install_dependencies.bat       # Script de instalación de dependencias
```


## 🔍 Logging y monitoreo

El framework incluye un sistema de logging para monitorear la ejecución de las operaciones:


## 🛠️ Próximas funcionalidades

- Soporte para plataformas adicionales (Interactive Brokers, Binance, etc.)
- Interfaz gráfica para configuración y monitoreo
- Optimización de parámetros mediante algoritmos genéticos
- Integración con herramientas de análisis técnico externas

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Para contribuir:

1. Haz fork del proyecto
2. Crea una rama para tu función (`git checkout -b feature/amazing-feature`)
3. Realiza tus cambios y haz commit (`git commit -m 'Añadir nueva función'`)
4. Sube tus cambios (`git push origin feature/amazing-feature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está licenciado bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## 📧 Contacto

Nombre - [flodev.tech](mailto:flodev.tech@gmail.com)

Link del proyecto: [https://github.com/FloDevTech//DMRI_Trading_engine](https://github.com/FloDevTech/DMRI_Trading_engine)
