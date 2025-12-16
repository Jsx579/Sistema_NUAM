@echo off
chcp 65001 >nul 2>&1
title Menu Principal - Proyecto NUAM
color 0A

REM Verificar que estamos en el directorio correcto
if not exist "manage.py" (
    echo ERROR: No se encuentra manage.py
    echo Por favor ejecute este script desde el directorio raiz del proyecto
    pause
    exit /b 1
)

:menu
cls
echo ========================================
echo   MENU PRINCIPAL - PROYECTO NUAM
echo ========================================
echo.
echo [1] Inicializar Proyecto
echo [2] Iniciar Servidor
echo [3] Ejecutar Tests
echo [4] Crear Backup
echo [5] Limpiar Proyecto
echo [6] Ver Documentacion
echo [7] Verificar Sistema
echo [8] Salir
echo.
echo ========================================
set /p opcion="Seleccione una opcion (1-8): "

if "%opcion%"=="1" goto inicializar
if "%opcion%"=="2" goto servidor
if "%opcion%"=="3" goto tests
if "%opcion%"=="4" goto backup
if "%opcion%"=="5" goto limpiar
if "%opcion%"=="6" goto documentacion
if "%opcion%"=="7" goto verificar
if "%opcion%"=="8" goto salir

echo.
echo Opcion invalida. Presione cualquier tecla para continuar...
pause >nul
goto menu

:inicializar
cls
call "%~dp0inicializar.bat"
if %errorlevel% neq 0 (
    echo.
    echo Presione cualquier tecla para volver al menu...
    pause >nul
)
goto menu

:servidor
cls
call "%~dp0iniciar_servidor.bat"
goto menu

:tests
cls
call "%~dp0ejecutar_tests.bat"
goto menu

:backup
cls
call "%~dp0crear_backup.bat"
goto menu

:limpiar
cls
call "%~dp0limpiar_proyecto.bat"
goto menu

:documentacion
cls
echo ========================================
echo   DOCUMENTACION DISPONIBLE
echo ========================================
echo.
echo Archivos de documentacion:
echo.
echo - README.md
echo - HISTORIAL_DESARROLLO.md
echo.
if exist "README.md" (
    echo Abriendo README.md...
    start "" "README.md"
) else (
    echo ERROR: No se encuentra README.md
)
echo.
pause
goto menu

:verificar
cls
echo ========================================
echo   VERIFICACION DEL SISTEMA
echo ========================================
echo.
echo Verificando Python...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python no esta instalado o no esta en el PATH
    pause
    goto menu
)
echo.
echo Verificando Django...
python -c "import django; print('Django version:', django.get_version())"
if %errorlevel% neq 0 (
    echo ERROR: Django no esta instalado
    pause
    goto menu
)
echo.
echo Verificando proyecto...
python manage.py check
echo.
pause
goto menu

:salir
cls
echo.
echo Gracias por usar el Menu Principal de NUAM
echo.
timeout /t 2 >nul
exit /b 0
