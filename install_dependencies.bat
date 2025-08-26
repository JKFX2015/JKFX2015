@echo off
echo ========================================
echo Instalacion de dependencias para NinjaTrader OIF Enhanced
echo ========================================
echo.

REM Verificar si existe el entorno virtual
if not exist "venv" (
    echo Creando entorno virtual...
    python -m venv venv
    if errorlevel 1 (
        echo Error: No se pudo crear el entorno virtual
        echo Asegurese de que Python este instalado y en el PATH
        pause
        exit /b 1
    )
)

echo Activando entorno virtual...
call venv\Scripts\activate.bat

echo.
echo Instalando dependencias...
pip install -r requirements.txt

if errorlevel 1 (
    echo Error: No se pudieron instalar las dependencias
    pause
    exit /b 1
)

echo.
echo ========================================
echo Instalacion completada exitosamente!
echo ========================================
echo.
echo Para usar el sistema:
echo 1. Activar el entorno virtual: venv\Scripts\activate
echo 2. Ejecutar el script principal: python NINJA_OIF_Enhanced.py
echo 3. O ejecutar el ejemplo: python ejemplo_verificacion_ninja.py
echo.
echo Nota: Asegurese de que NinjaTrader 8 este ejecutandose
echo para que las ordenes sean procesadas correctamente.
echo.
pause
