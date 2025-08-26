# NinjaTrader 8 Data Publisher

Este indicador para NinjaTrader 8 publica datos de precios en tiempo real a un archivo local, que luego puede ser procesado por un script de Python para enviarlo a RabbitMQ.

## ✅ Solución Simplificada

**Problema**: NinjaTrader 8 tiene limitaciones con referencias externas (RabbitMQ.Client, System.Text.Json, etc.)

**Solución**: 
1. **NT8** → Escribe datos a archivo local
2. **Python Script** → Lee archivo y envía a RabbitMQ

## Requisitos Previos

1. **NinjaTrader 8** instalado
2. **Python 3.7+** instalado
3. **RabbitMQ Server** ejecutándose en localhost (puerto 5672)

## Instalación

### Paso 1: Instalar Indicador en NT8

1. Copia el archivo `NT8_RabbitMQ_Indicator.cs` a la carpeta de indicadores de NinjaTrader 8:
   ```
   C:\Users\[TuUsuario]\Documents\NinjaTrader 8\bin\Custom\Indicators\
   ```

2. Reinicia NinjaTrader 8

3. El indicador aparecerá como "RabbitMQPublisher"

### Paso 2: Instalar Dependencias de Python

1. Ejecuta el script de instalación:
   ```cmd
   install_python_deps.bat
   ```

   O manualmente:
   ```cmd
   pip install pika watchdog
   ```

## Uso

### Paso 1: Activar Indicador en NT8

1. Abre un gráfico en NinjaTrader 8
2. Agrega el indicador "RabbitMQPublisher"
3. El indicador comenzará a escribir datos en `C:\temp\nt8_data.txt`

### Paso 2: Ejecutar Procesador de Datos

1. Abre una terminal
2. Ejecuta el procesador:
   ```cmd
   python nt8_data_processor.py
   ```

3. El script leerá los datos del archivo y los enviará a RabbitMQ

## Formato de Datos

Los datos se escriben en formato JSON con la siguiente estructura:

```json
{
  "Symbol": "ES 12-24",
  "Time": "2024-01-15 10:30:00",
  "Open": 4850.25,
  "High": 4852.50,
  "Low": 4848.75,
  "Close": 4851.00,
  "Volume": 1234
}
```

## Consumo de Datos

Para consumir los datos desde otro sistema, conecta a RabbitMQ y suscríbete al exchange `nt8_prices`:

```python
import pika
import json

connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
channel = connection.channel()

def callback(ch, method, properties, body):
    data = json.loads(body.decode())
    print(f"Recibido: {data}")

channel.basic_consume(queue='', on_message_callback=callback, auto_ack=True)
channel.start_consuming()
```

## Configuración Avanzada

### Cambiar Ubicación del Archivo

En `NT8_RabbitMQ_Indicator.cs`, línea 89:
```csharp
string fileName = "C:\\temp\\nt8_data.txt";
```

### Cambiar Configuración de RabbitMQ

En `nt8_data_processor.py`, modifica:
```python
rabbitmq_host = "localhost"  # Cambiar host
rabbitmq_port = 5672         # Cambiar puerto
```

## Solución de Problemas

### Error de Compilación en NT8
- ✅ **SOLUCIONADO**: El indicador usa solo clases .NET nativas
- No requiere referencias externas

### Error de Conexión RabbitMQ
- Verifica que RabbitMQ Server esté ejecutándose
- Comprueba que el puerto 5672 esté disponible
- Revisa los logs del script de Python

### Indicador no aparece
- Verifica que el archivo .cs esté en la carpeta correcta
- Reinicia NinjaTrader 8 completamente
- Comprueba que no haya errores de compilación

### No se crea el archivo de datos
- Verifica que NT8 tenga permisos de escritura en `C:\temp\`
- Crea manualmente la carpeta `C:\temp\` si no existe
- Revisa los logs de NinjaTrader 8

## Ventajas de esta Solución

✅ **Sin dependencias externas** en NT8
✅ **Compilación directa** sin errores
✅ **Fácil de mantener** y modificar
✅ **Separación de responsabilidades**
✅ **Escalable** - múltiples consumidores pueden leer de RabbitMQ

## Notas Importantes

- El indicador escribe datos en cada cierre de barra (OnBarClose)
- Los datos se guardan en `C:\temp\nt8_data.txt`
- El script de Python monitorea el archivo cada 100ms
- Los errores se registran en los logs correspondientes
- El archivo se puede limpiar periódicamente para evitar que crezca demasiado

## Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.
