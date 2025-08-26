@echo off
echo Instalando dependencias para NT8 RabbitMQ Indicator...
echo.

REM Verificar si .NET 6.0 está instalado
dotnet --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: .NET 6.0 no está instalado. Por favor instala .NET 6.0 SDK.
    pause
    exit /b 1
)

echo .NET encontrado. Instalando paquetes NuGet...
dotnet restore

echo.
echo Compilando proyecto...
dotnet build --configuration Release

echo.
echo Verificando que NinjaTrader 8 esté instalado...
if not exist "C:\Program Files\NinjaTrader 8\bin\NinjaTrader.Core.dll" (
    echo ADVERTENCIA: NinjaTrader 8 no encontrado en la ubicación predeterminada.
    echo Por favor asegúrate de que NinjaTrader 8 esté instalado.
    echo.
)

echo.
echo Proceso completado. Revisa la carpeta bin\Release para el archivo .dll generado.
echo.
pause
