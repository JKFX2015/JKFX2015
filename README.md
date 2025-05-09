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

# Crear entorno virtual (recomendado)
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

## 📋 Requisitos previos

- Python 3.7 o superior
- MetaTrader 5 instalado (para operaciones en vivo)
- Cuenta de trading (demo o real) en un broker compatible con MT5

## 🛠️ Configuración

1. Copia el archivo `config_example.py` a `config.py`
2. Edita `config.py` con tu información de cuenta y parámetros de trading:

```python
# Ejemplo de configuración
MT5_CONFIG = {
    "path": "C:/Program Files/MetaTrader 5/terminal64.exe",
    "login": 12345678,
    "password": "tu_contraseña", 
    "server": "NombreDeTuBroker-Live",  # o "-Demo" para cuentas demo
    "timeout": 60000
}

RISK_SETTINGS = {
    "max_risk_per_trade": 0.02,  # 2% del capital
    "max_open_positions": 5,
    "stop_loss_pips": 50,
    "take_profit_ratio": 2.0  # Ratio riesgo:beneficio
}
```

## 🔄 Uso básico

### Importando reglas desde un archivo

```python
from tradingalgo import RuleEngine, MT5Connector
from tradingalgo.utils import load_rules_from_csv

# Cargar reglas desde archivo CSV exportado por tu herramienta de rule induction
rules = load_rules_from_csv("path/to/generated_rules.csv")

# Inicializar el motor de reglas y la conexión con MT5
engine = RuleEngine(rules)
connector = MT5Connector(config_file="config.py")

# Iniciar el sistema de trading
trading_system = TradingSystem(rule_engine=engine, connector=connector)
trading_system.start()
```

### Definiendo reglas manualmente

```python
from tradingalgo import Rule, Condition, Action, RuleEngine, MT5Connector

# Definir condiciones
condition1 = Condition("SMA20 > SMA50", lambda data: data["SMA20"][-1] > data["SMA50"][-1])
condition2 = Condition("RSI < 30", lambda data: data["RSI"][-1] < 30)

# Definir acciones
buy_action = Action("BUY", lambda ctx: ctx.open_position("BUY"))

# Crear regla
buy_rule = Rule(
    name="Simple SMA Crossover with RSI",
    conditions=[condition1, condition2],
    actions=[buy_action],
    timeframe="H1",
    symbols=["EURUSD", "GBPUSD"]
)

# Inicializar motor de reglas con una lista de reglas
engine = RuleEngine([buy_rule])
```

## 📁 Estructura del proyecto

```
tradingalgo/
├── tradingalgo/
│   ├── __init__.py
│   ├── connectors/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── mt5_connector.py
│   │   └── ...
│   ├── rules/
│   │   ├── __init__.py
│   │   ├── engine.py
│   │   ├── condition.py
│   │   └── action.py
│   ├── indicators/
│   │   ├── __init__.py
│   │   ├── trend.py
│   │   ├── momentum.py
│   │   └── volatility.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── data_loader.py
│   │   └── reporting.py
│   └── risk/
│       ├── __init__.py
│       └── manager.py
├── examples/
│   ├── simple_ma_crossover.py
│   └── rsi_strategy.py
├── tests/
│   ├── __init__.py
│   ├── test_rules.py
│   └── test_mt5_connector.py
├── config_example.py
├── requirements.txt
├── setup.py
└── README.md
```

## 📊 Ejemplos incluidos

El directorio `examples/` contiene varios ejemplos de estrategias implementadas:

- `simple_ma_crossover.py`: Estrategia básica de cruce de medias móviles
- `rsi_strategy.py`: Estrategia basada en el índice de fuerza relativa (RSI)

## 📈 Backtesting

Para realizar backtesting de una estrategia:

```python
from tradingalgo import Backtester
from tradingalgo.utils import load_historical_data

# Cargar datos históricos
historical_data = load_historical_data("EURUSD", "H1", "2023-01-01", "2023-06-30")

# Configurar backtester con tu motor de reglas
backtester = Backtester(rule_engine=engine, historical_data=historical_data)

# Ejecutar backtesting
results = backtester.run()

# Generar informe
backtester.generate_report("backtest_results.html")
```

## 🔍 Logging y monitoreo

El framework incluye un sistema de logging para monitorear la ejecución de las operaciones:

```python
from tradingalgo import setup_logging

# Configurar logging
setup_logging(level="DEBUG", log_file="trading.log")
```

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

Nombre - [tu-email@ejemplo.com](mailto:tu-email@ejemplo.com)

Link del proyecto: [https://github.com/tuusuario/tradingalgo](https://github.com/tuusuario/tradingalgo)
