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
- **Arquitectura modular**: Diseño extensible para agregar nuevas plataformas de trading
- **Gestión de órdenes automatizada**: Ejecución, modificación y cierre automático de posiciones
- **Backtesting integrado**: Capacidad para probar estrategias con datos históricos
- **Gestión de riesgo**: Implementación de parámetros de control de riesgo configurables
- **Generación de informes**: Análisis detallado del rendimiento de las estrategias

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

## 📋 Requisitos previos

- MetaTrader 5 instalado (para operaciones en vivo)
- Cuenta de trading (demo o real) en un broker compatible con MT5

## 🛠️ Configuración

1. Copia el archivo `_metadata.json` al folder `DMRI_files` que fue obtenido al final de todo el proceso de **DMRI**

2. Edita `trading_app.py` agregando la información de la estrategia:

```python
pasantias_props = PasantiasProps(timeframe=timeframe,
            rule=[
                #   "(ratio_HL <= 1.0003614) & (rsi_64 <= 53.51) & (rsi_64 >= 43.48) & (ratio_HO <= 1.000331)",
                "(ratio_HL <= 1.00053) & (rsi_64 <= 60.51) & (rsi_64 >= 43.48) & (ratio_HO <= 1.00053)"],
            output_metadata_path="DMRI_files/_metadata.json",
            direction="down",  #up or down
            period_ahead=2,  #3 
            sl_points=200,
            tp_points=400)
    
```
4. Crea un archivo .env y agrega la siguiente configuracion 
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
python trading_app.py
```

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
