@echo off
echo ========================================
echo    INSTALADOR DE INDICADOR NT8
echo ========================================
echo.

echo [1/4] Verificando NinjaTrader 8...
if not exist "%USERPROFILE%\Documents\NinjaTrader 8\bin\Custom\Indicators" (
    echo ERROR: No se encontró la carpeta de indicadores de NinjaTrader 8
    echo Asegúrate de que NinjaTrader 8 esté instalado
    pause
    exit /b 1
)

echo [2/4] Copiando archivo del indicador...
copy "RabbitMQPublisher_UltraMinimal.cs" "%USERPROFILE%\Documents\NinjaTrader 8\bin\Custom\Indicators\" >nul 2>&1
if errorlevel 1 (
    echo ERROR: No se pudo copiar el archivo
    pause
    exit /b 1
)

echo [3/4] Creando carpeta temporal...
if not exist "C:\temp" mkdir "C:\temp"

echo [4/4] Instalación completada!
echo.
echo ========================================
echo    PRÓXIMOS PASOS:
echo ========================================
echo 1. Cerrar NinjaTrader 8 completamente
echo 2. Abrir NinjaTrader 8
echo 3. Ir a New > NinjaScript Editor
echo 4. Buscar "RabbitMQPublisher" en la lista
echo 5. Si aparece, la instalación fue exitosa
echo.
echo El indicador escribirá datos en: C:\temp\nt8_data.txt
echo.
pause
