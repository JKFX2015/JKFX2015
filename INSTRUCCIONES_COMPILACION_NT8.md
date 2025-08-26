# Instrucciones de Compilación para NinjaTrader 8

## 🚨 Problemas Comunes de Compilación

### 1. **Error: "The type or namespace name 'RabbitMQ' could not be found"**
**Causa:** NinjaTrader 8 no permite referencias externas como RabbitMQ.Client

**Solución:** ✅ **USAR RabbitMQPublisher_UltraMinimal.cs**
- Este archivo NO tiene dependencias externas
- Solo usa clases nativas de .NET
- Compila directamente en NT8

### 2. **Error: "The type or namespace name 'Newtonsoft' could not be found"**
**Causa:** Json.NET no está disponible en NT8

**Solución:** ✅ **USAR string.Format() en lugar de JsonConvert**
- El archivo UltraMinimal ya está corregido
- Genera JSON manualmente con string.Format()

### 3. **Error: "Missing required properties"**
**Causa:** NT8 requiere ciertas propiedades en OnStateChange()

**Solución:** ✅ **Ya agregadas en la versión corregida**
- DisplayInDataBox = true
- DrawOnPricePanel = true
- ScaleJustification = NinjaTrader.Gui.Chart.ScaleJustification.Right

## 📁 Pasos para Compilar

### Paso 1: Copiar el Archivo Correcto
```
1. Usar SOLO: RabbitMQPublisher_UltraMinimal.cs
2. NO usar: RabbitMQPublisher2.cs (tiene dependencias externas)
```

### Paso 2: Ubicación del Archivo
```
C:\Users\[TuUsuario]\Documents\NinjaTrader 8\bin\Custom\Indicators\
```

### Paso 3: Reiniciar NinjaTrader 8
```
1. Cerrar NT8 completamente
2. Abrir NT8 nuevamente
3. Ir a Tools > Import > NinjaScript Add-On
4. Seleccionar el archivo .cs
```

### Paso 4: Verificar Compilación
```
1. Ir a New > NinjaScript Editor
2. Buscar "RabbitMQPublisher" en la lista
3. Si aparece, la compilación fue exitosa
```

## 🔧 Archivos Disponibles

### ✅ **COMPILABLE EN NT8:**
- `RabbitMQPublisher_UltraMinimal.cs` ← **USAR ESTE**

### ❌ **NO COMPILA EN NT8:**
- `RabbitMQPublisher2.cs` ← Tiene dependencias externas
- `NT8_Indicator_Project/RabbitMQPublisher2.cs` ← Mismo problema

## 📋 Verificación de Compilación

### ✅ **Indicadores de Éxito:**
1. No hay errores en la ventana de compilación
2. El indicador aparece en la lista de indicadores
3. Se puede agregar a un gráfico
4. Escribe datos en `C:\temp\nt8_data.txt`

### ❌ **Indicadores de Error:**
1. Mensajes de error en la compilación
2. El indicador no aparece en la lista
3. Error al agregar al gráfico

## 🛠️ Solución de Problemas

### Error: "Access denied to C:\temp\"
```
1. Crear manualmente la carpeta C:\temp\
2. Dar permisos de escritura a NT8
3. Ejecutar NT8 como administrador
```

### Error: "Indicator not found"
```
1. Verificar que el archivo esté en la carpeta correcta
2. Reiniciar NT8 completamente
3. Verificar que no haya errores de sintaxis
```

### Error: "Compilation failed"
```
1. Usar SOLO el archivo UltraMinimal
2. Verificar que no haya caracteres especiales
3. Copiar y pegar el código completo
```

## 📊 Datos Generados

El indicador genera datos en formato JSON:
```json
{
  "symbol": "ES 12-24",
  "timeframe": "1 Minute",
  "datetime": "2024-01-15 10:30:00",
  "open": 4850.25,
  "high": 4852.50,
  "low": 4848.75,
  "close": 4851.00,
  "volume": 1234
}
```

## 🎯 Resumen

**Para compilar exitosamente en NT8:**
1. ✅ Usar `RabbitMQPublisher_UltraMinimal.cs`
2. ✅ Copiar a la carpeta de indicadores
3. ✅ Reiniciar NT8
4. ✅ Verificar que aparezca en la lista

**NO usar archivos con dependencias externas.**
