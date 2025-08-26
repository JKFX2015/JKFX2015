@echo off
echo ========================================
echo LIMPIEZA COMPLETA NT8 - VERSION ULTRA MINIMAL
echo ========================================

echo.
echo 1. Deteniendo NinjaTrader 8 si esta ejecutandose...
taskkill /f /im "NinjaTrader.exe" 2>nul
timeout /t 3 /nobreak >nul

echo.
echo 2. Limpiando archivos de indicadores...
if exist "C:\Users\%USERNAME%\Documents\NinjaTrader 8\bin\Custom\Indicators\*.cs" (
    del /q "C:\Users\%USERNAME%\Documents\NinjaTrader 8\bin\Custom\Indicators\*.cs"
    echo   - Archivos .cs eliminados
)

echo.
echo 3. Limpiando cache de NinjaScript...
if exist "C:\Users\%USERNAME%\Documents\NinjaTrader 8\db\*.db" (
    del /q "C:\Users\%USERNAME%\Documents\NinjaTrader 8\db\*.db"
    echo   - Archivos .db eliminados
)
if exist "C:\Users\%USERNAME%\Documents\NinjaTrader 8\db\*.tmp" (
    del /q "C:\Users\%USERNAME%\Documents\NinjaTrader 8\db\*.tmp"
    echo   - Archivos .tmp eliminados
)

echo.
echo 4. Creando directorio temp...
if not exist "C:\temp" mkdir "C:\temp"

echo.
echo 5. Copiando indicador ultra minimal...
copy "RabbitMQPublisher_UltraMinimal.cs" "C:\Users\%USERNAME%\Documents\NinjaTrader 8\bin\Custom\Indicators\NT8_RabbitMQ_Indicator.cs"

echo.
echo 6. Verificando archivos...
dir "C:\Users\%USERNAME%\Documents\NinjaTrader 8\bin\Custom\Indicators\"

echo.
echo ========================================
echo LIMPIEZA COMPLETADA
echo ========================================
echo.
echo AHORA:
echo 1. Abre NinjaTrader 8
echo 2. Ve a NinjaScript Editor
echo 3. Busca "RabbitMQPublisher" en la lista
echo 4. Si no aparece, haz clic en "Compile" o "Refresh"
echo.
echo El indicador es ULTRA MINIMAL y NO depende de conexiones de datos
echo.
pause
