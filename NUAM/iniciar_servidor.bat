@echo off
chcp 65001 >nul 2>&1
title Servidor Django - NUAM
color 0E

echo ========================================
echo   INICIANDO SERVIDOR DJANGO - NUAM
echo ========================================
echo.

REM Verificar que estamos en el directorio correcto
if not exist "manage.py" (
    echo ERROR: No se encuentra manage.py
    echo Por favor ejecute este script desde el directorio raiz del proyecto
    pause
    exit /b 1
)

REM Verificar Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python no esta instalado o no esta en el PATH
    pause
    exit /b 1
)

REM Verificar que las migraciones estan aplicadas
echo Verificando migraciones...
python manage.py showmigrations --plan >nul 2>&1
if %errorlevel% neq 0 (
    echo ADVERTENCIA: Puede que falten migraciones
    echo Ejecute inicializar.bat primero
    echo.
    set /p continuar="Desea continuar de todas formas? (S/N): "
    if /i not "%continuar%"=="S" exit /b 1
)

echo.
echo Servidor iniciando en: http://127.0.0.1:8000/
echo.
echo Accesos disponibles:
echo   - Pagina principal: http://127.0.0.1:8000/
echo   - Panel admin:      http://127.0.0.1:8000/admin/
echo   - API:              http://127.0.0.1:8000/api/
echo.
echo Presione Ctrl+C para detener el servidor
echo.
echo ========================================
echo.

python manage.py runserver

echo.
echo Servidor detenido
pause
exit /b 0
