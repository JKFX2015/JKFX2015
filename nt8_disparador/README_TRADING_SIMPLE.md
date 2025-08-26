# 🚀 NT8 DISPARADOR - Sistema de Trading Automatizado para NinjaTrader 8

## 📋 Descripción

Este sistema permite ejecutar órdenes de trading automatizadas en NinjaTrader 8 con Stop Loss y Take Profit automáticos. El sistema incluye archivos de configuración hardcodeada para máxima simplicidad y archivos de configuración externa para mayor flexibilidad.

## 📁 Archivos Disponibles

### 🎯 Archivos de Trading Principal (Configuración Hardcodeada)

#### 1. `trading_ventas_simple_final.py` - Trading de VENTAS
- **Función**: Ejecuta órdenes de venta (SELL) con SL/TP automático
- **Lógica**: SL por encima del precio de entrada, TP por debajo
- **Uso**: Para estrategias bajistas
- **Configuración**: Hardcodeada en la parte superior del archivo

#### 2. `trading_compras_simple_final.py` - Trading de COMPRAS  
- **Función**: Ejecuta órdenes de compra (BUY) con SL/TP automático
- **Lógica**: SL por debajo del precio de entrada, TP por encima
- **Uso**: Para estrategias alcistas
- **Configuración**: Hardcodeada en la parte superior del archivo

### 🔧 Archivos de Soporte

#### 3. `NINJA_OIF_Enhanced.py` - Motor Principal
- **Función**: Clase principal para comunicación con NinjaTrader 8
- **Características**: Manejo de órdenes, precios en tiempo real, gestión de archivos OIF
- **Uso**: Importado por los scripts de trading

#### 4. `config_ninja.yaml` - Configuración Global
- **Función**: Configuración centralizada para todo el sistema
- **Contenido**: Rutas, cuentas, instrumentos, configuraciones por defecto
- **Uso**: Referenciado por el motor principal

#### 5. `nt8_realtime_reader.py` - Lector de Datos en Tiempo Real
- **Función**: Lee datos de precios en tiempo real desde NinjaTrader 8
- **Uso**: Para monitoreo y análisis de precios

#### 6. `nt8_realtime_reader_continuous.py` - Lector Continuo
- **Función**: Versión mejorada del lector con funcionalidad continua
- **Uso**: Para monitoreo continuo de precios

## ⚙️ Configuración

### 🔧 Configuración Hardcodeada (Recomendada para Uso Rápido)

Modifica directamente en la parte superior de cada archivo de trading:

```python
# ============================================================================
# CONFIGURACIÓN HARDCODEADA - MODIFICAR AQUÍ
# ============================================================================

# Configuración del instrumento
SYMBOL = "MNQ SEP25"  # Símbolo a operar
QUANTITY = 1          # Cantidad de contratos - SOLO 1

# Configuración de Stop Loss y Take Profit (en puntos)
# Para COMPRAS:
TAKE_PROFIT_POINTS = 50   # TP por encima del precio de entrada (POSITIVO)
STOP_LOSS_POINTS = -25    # SL por debajo del precio de entrada (NEGATIVO)

# Para VENTAS:
STOP_LOSS_POINTS = 50    # SL por encima del precio de entrada
TAKE_PROFIT_POINTS = -25 # TP por debajo del precio de entrada (NEGATIVO)

# Configuración de la cuenta
ACCOUNT = "Sim101"        # Cuenta de NinjaTrader
TIF = "GTC"              # Time in Force (DAY o GTC)

# Configuración de delays
WAIT_FOR_PRICE_TIMEOUT = 10  # Segundos para esperar precio
EXECUTION_WAIT_TIME = 0.5    # Segundos para esperar ejecución
MAX_EXECUTION_WAIT = 5       # Máximo tiempo para esperar ejecución

# Configuración de confirmación
AUTO_EXECUTE = True      # True = ejecutar automáticamente, False = pedir confirmación
```

### 📄 Configuración Global (`config_ninja.yaml`)

```yaml
# Rutas de carpetas de NinjaTrader 8
paths:
  incoming: "C:/Users/flako/OneDrive/Documentos/NinjaTrader 8/incoming"
  outgoing: "C:/Users/flako/OneDrive/Documentos/NinjaTrader 8/outgoing"

# Configuración de cuenta
account:
  default: "Sim101"  # Cuenta por defecto

# Configuración de órdenes
orders:
  default_tif: "GTC"  # Time in Force por defecto
  default_quantity: 1  # Cantidad por defecto
  auto_oco_delay_ms: 20  # Delay para órdenes OCO
  auto_oco_enabled: true  # Habilitar OCO automático
```

## 🎯 Diferencias entre VENTAS y COMPRAS

### Para VENTAS (`trading_ventas_simple_final.py`):
```python
# SL por encima del precio de entrada (POSITIVO)
sl_price = current_price + (STOP_LOSS_POINTS * tick_size)

# TP por debajo del precio de entrada (NEGATIVO)
tp_price = current_price + (TAKE_PROFIT_POINTS * tick_size)
```

### Para COMPRAS (`trading_compras_simple_final.py`):
```python
# SL por debajo del precio de entrada (NEGATIVO)
sl_price = current_price + (STOP_LOSS_POINTS * tick_size)

# TP por encima del precio de entrada (POSITIVO)
tp_price = current_price + (TAKE_PROFIT_POINTS * tick_size)
```

## 🚀 Cómo Usar

### 1. Preparación
- Asegúrate de que NinjaTrader 8 esté ejecutándose
- Verifica que el indicador de NT8 esté activo y enviando datos
- Comprueba que las rutas en `config_ninja.yaml` sean correctas para tu sistema

### 2. Configuración Rápida
```bash
# Edita la configuración en el archivo que quieras usar
# trading_ventas_simple_final.py o trading_compras_simple_final.py
```

### 3. Ejecución
```bash
# Para ventas
python trading_ventas_simple_final.py

# Para compras
python trading_compras_simple_final.py
```

### 4. Flujo del Sistema
1. **Inicialización**: Verifica NinjaTrader y permisos
2. **Obtención de precio**: Obtiene precio actual del mercado
3. **Cálculo de SL/TP**: Calcula precios basados en puntos configurados
4. **Confirmación**: Muestra orden y pide confirmación (si AUTO_EXECUTE = False)
5. **Ejecución**: Envía orden de mercado y luego SL/TP como OCO
6. **Monitoreo**: Muestra precios en tiempo real

## 📊 Configuraciones Recomendadas

### Para MNQ (Micro NASDAQ) - Compra:
```python
SYMBOL = "MNQ SEP25"
QUANTITY = 1
STOP_LOSS_POINTS = -25     # $100 riesgo
TAKE_PROFIT_POINTS = 50    # $200 objetivo
```

### Para MNQ (Micro NASDAQ) - Venta:
```python
SYMBOL = "MNQ SEP25"
QUANTITY = 1
STOP_LOSS_POINTS = 500     # $2000 riesgo
TAKE_PROFIT_POINTS = -1000 # $4000 objetivo
```

### Para ES (E-mini S&P 500):
```python
SYMBOL = "ES SEP25"
QUANTITY = 1
STOP_LOSS_POINTS = -20     # $250 riesgo
TAKE_PROFIT_POINTS = 40    # $500 objetivo
```

### Para YM (E-mini Dow):
```python
SYMBOL = "YM SEP25"
QUANTITY = 1
STOP_LOSS_POINTS = -100    # $500 riesgo
TAKE_PROFIT_POINTS = 200   # $1000 objetivo
```

## ⚠️ Consideraciones Importantes

### 1. Tick Size por Instrumento:
- **MNQ**: 0.25 puntos = $5 por punto
- **ES**: 0.25 puntos = $12.50 por punto  
- **YM**: 1.0 punto = $5 por punto

### 2. Gestión de Riesgo:
- Calcula el riesgo en dólares antes de ejecutar
- Ajusta los puntos según tu tolerancia al riesgo
- Considera el spread y slippage

### 3. Confirmación Manual:
- Si `AUTO_EXECUTE = False`, el sistema pedirá confirmación
- Revisa los precios calculados antes de confirmar
- Verifica que NinjaTrader esté listo

### 4. Restricción de Cantidad:
- **IMPORTANTE**: QUANTITY debe ser siempre 1
- El sistema verifica esta restricción antes de ejecutar

## 🔧 Solución de Problemas

### Error: "No se pudo obtener precio actual"
- Verifica que el indicador de NT8 esté activo
- Comprueba que el archivo de datos existe en `C:\temp\nt8_data.txt`
- Reinicia el indicador si es necesario

### Error: "NinjaTrader no está ejecutándose"
- Inicia NinjaTrader 8
- Verifica que esté conectado al broker
- Comprueba que la cuenta esté activa

### Error: "No hay permisos de escritura"
- Ejecuta como Administrador
- Verifica que la carpeta incoming exista
- Comprueba permisos de Windows

### Error: "QUANTITY debe ser 1"
- Cambia QUANTITY = 1 en la configuración
- Esta es una restricción de seguridad del sistema

## 📈 Ventajas del Sistema

1. **Simplicidad**: Configuración hardcodeada para uso rápido
2. **Flexibilidad**: Configuración externa disponible
3. **Seguridad**: Restricción de cantidad y validaciones
4. **Automatización**: SL/TP automático con OCO
5. **Monitoreo**: Precios en tiempo real
6. **Robustez**: Manejo de errores y timeouts

## 🎯 Ejemplo de Uso Rápido

1. Abre `trading_ventas_simple_final.py`
2. Modifica los puntos de SL/TP en la parte superior:
   ```python
   STOP_LOSS_POINTS = 500      # SL por encima
   TAKE_PROFIT_POINTS = -1000  # TP por debajo
   ```
3. Ejecuta: `python trading_ventas_simple_final.py`
4. Confirma la orden si es necesario
5. ¡Listo! El sistema ejecutará la orden con SL/TP automático

## 📁 Estructura de Archivos

```
nt8_disparador/
├── trading_ventas_simple_final.py      # Trading de ventas
├── trading_compras_simple_final.py     # Trading de compras
├── NINJA_OIF_Enhanced.py              # Motor principal
├── config_ninja.yaml                  # Configuración global
├── nt8_realtime_reader.py             # Lector de datos
├── nt8_realtime_reader_continuous.py  # Lector continuo
├── nt8_ohlcv_data.csv                 # Datos de ejemplo
└── README_TRADING_SIMPLE.md           # Este archivo
```

---

**¡Sistema completo y listo para usar! 🚀**
