@echo off
echo Generando MANUAL_DE_USUARIO.pdf usando Microsoft Edge en modo silencioso...
"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless --disable-gpu --print-to-pdf="%~dp0MANUAL_DE_USUARIO.pdf" "%~dp0MANUAL_DE_USUARIO.html"
if exist "%~dp0MANUAL_DE_USUARIO.pdf" (
    echo [OK] El PDF se genero exitosamente en: %~dp0MANUAL_DE_USUARIO.pdf
) else (
    echo [ERROR] Hubo un problema al generar el PDF. Verifica que Edge este instalado en la ruta por defecto.
)
pause
