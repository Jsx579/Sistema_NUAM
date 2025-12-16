@echo off
chcp 65001 >nul 2>&1
title Inicializacion - Proyecto NUAM
color 0B

echo ========================================
echo   INICIALIZACION DEL PROYECTO NUAM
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
echo Verificando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python no esta instalado o no esta en el PATH
    echo Por favor instale Python 3.10 o superior
    pause
    exit /b 1
)
echo Python encontrado: 
python --version
echo.

REM Verificar pip
echo Verificando pip...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: pip no esta disponible
    pause
    exit /b 1
)
echo.

echo [1/7] Actualizando pip...
python -m pip install --upgrade pip
echo.

echo [2/7] Instalando dependencias...
if not exist "Requirements.txt" (
    echo ERROR: No se encuentra Requirements.txt
    pause
    exit /b 1
)
pip install -r Requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)
echo.

echo [3/7] Creando directorios necesarios...
if not exist "logs" mkdir logs
if not exist "media" mkdir media
if not exist "staticfiles" mkdir staticfiles
echo Directorios creados
echo.

echo [4/7] Creando migraciones...
python manage.py makemigrations
if %errorlevel% neq 0 (
    echo ADVERTENCIA: No se pudieron crear nuevas migraciones
    echo Esto es normal si no hay cambios en los modelos
)
echo.

echo [5/7] Aplicando migraciones...
python manage.py migrate
if %errorlevel% neq 0 (
    echo ERROR: No se pudieron aplicar las migraciones
    pause
    exit /b 1
)
echo.

echo [6/7] Recolectando archivos estaticos...
python manage.py collectstatic --noinput
if %errorlevel% neq 0 (
    echo ADVERTENCIA: No se pudieron recolectar archivos estaticos
)
echo.

echo [7/7] Creando superusuario (opcional)...
set /p crear_super="Desea crear un superusuario? (S/N): "
if /i "%crear_super%"=="S" (
    echo.
    echo Por favor ingrese los datos del superusuario:
    python manage.py createsuperuser
)
echo.

echo ========================================
echo   INICIALIZACION COMPLETADA
echo ========================================
echo.
echo El proyecto esta listo para usar
echo.
echo Para iniciar el servidor ejecute:
echo   iniciar_servidor.bat
echo.
echo O manualmente:
echo   python manage.py runserver
echo.
pause
exit /b 0
