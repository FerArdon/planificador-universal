@echo off
echo.
echo ========================================
echo  Planificador Universal - Build .exe
echo ========================================
echo.

python -c "import flet" 2>nul
if errorlevel 1 (
    echo [ERROR] flet no encontrado. Ejecuta: pip install flet
    pause
    exit /b 1
)

if exist dist\PlanificadorUniversal rmdir /s /q dist\PlanificadorUniversal
if exist build rmdir /s /q build

echo [1/2] Empaquetando con flet pack...
echo.

flet pack main.py ^
  --name "PlanificadorUniversal" ^
  --icon assets\icon.ico ^
  --add-data "assets:assets" ^
  --hidden-import "sqlalchemy.dialects.sqlite" ^
  --hidden-import "openpyxl" ^
  --hidden-import "matplotlib" ^
  --hidden-import "google.generativeai" ^
  --hidden-import "bcrypt" ^
  --hidden-import "icalendar" ^
  --product-name "Planificador Universal" ^
  --company-name "Desarrollo Software 2026" ^
  --product-version "1.1.0" ^
  --file-version "1.1.0.0" ^
  -y

if errorlevel 1 (
    echo.
    echo [ERROR] flet pack fallo. Revisa los mensajes arriba.
    pause
    exit /b 1
)

echo.
echo [2/2] Verificando resultado...
if exist "dist\PlanificadorUniversal.exe" (
    echo.
    echo [OK] Build exitoso!
    echo      Archivo: dist\PlanificadorUniversal.exe
    echo.
    for %%A in ("dist\PlanificadorUniversal.exe") do echo      Tamano: %%~zA bytes
) else (
    echo [ERROR] No se encontro el .exe en dist\
)

echo.
pause
