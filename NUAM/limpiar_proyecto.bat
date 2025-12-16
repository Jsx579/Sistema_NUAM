@echo off
chcp 65001 >nul 2>&1
title Limpiar Proyecto - NUAM
color 0C

echo ========================================
echo   LIMPIAR PROYECTO NUAM
echo ========================================
echo.

REM Verificar que estamos en el directorio correcto
if not exist "manage.py" (
    echo ERROR: No se encuentra manage.py
    echo Por favor ejecute este script desde el directorio raiz del proyecto
    pause
    exit /b 1
)

echo ADVERTENCIA: Esta operacion eliminara:
echo.
echo [X] Archivos .pyc
echo [X] Carpetas __pycache__
echo [X] Archivos .pytest_cache
echo [X] Base de datos SQLite (db.sqlite3)
echo [X] Archivos de logs
echo [X] Archivos de coverage
echo [X] Archivos temporales
echo.
echo NOTA: Las migraciones NO seran eliminadas
echo.
set /p confirmar="Desea continuar? (S/N): "

if /i not "%confirmar%"=="S" (
    echo.
    echo Operacion cancelada
    pause
    exit /b 0
)

echo.
echo ========================================
echo   INICIANDO LIMPIEZA
echo ========================================
echo.

REM Contador de archivos eliminados
set /a archivos_eliminados=0

REM Eliminar archivos .pyc
echo [1/7] Eliminando archivos .pyc...
for /r %%f in (*.pyc) do (
    if exist "%%f" (
        del /q "%%f" 2>nul
        set /a archivos_eliminados+=1
    )
)
echo Archivos .pyc eliminados
echo.

REM Eliminar carpetas __pycache__
echo [2/7] Eliminando carpetas __pycache__...
for /d /r . %%d in (__pycache__) do (
    if exist "%%d" (
        rd /s /q "%%d" 2>nul
        echo   - %%d
    )
)
echo Carpetas __pycache__ eliminadas
echo.

REM Eliminar carpetas .pytest_cache
echo [3/7] Eliminando carpetas .pytest_cache...
for /d /r . %%d in (.pytest_cache) do (
    if exist "%%d" (
        rd /s /q "%%d" 2>nul
        echo   - %%d
    )
)
echo Carpetas .pytest_cache eliminadas
echo.

REM Eliminar base de datos SQLite
echo [4/7] Eliminando base de datos SQLite...
if exist "db.sqlite3" (
    del /q "db.sqlite3" 2>nul
    echo   - db.sqlite3 eliminado
) else (
    echo   - No se encontro db.sqlite3
)
echo.

REM Eliminar archivos de logs
echo [5/7] Eliminando archivos de logs...
if exist "logs" (
    for %%f in (logs\*.log) do (
        del /q "%%f" 2>nul
        echo   - %%f
    )
    echo Archivos de logs eliminados
) else (
    echo   - No se encontro carpeta logs
)
echo.

REM Eliminar archivos de coverage
echo [6/7] Eliminando archivos de coverage...
if exist ".coverage" (
    del /q ".coverage" 2>nul
    echo   - .coverage eliminado
)
if exist "htmlcov" (
    rd /s /q "htmlcov" 2>nul
    echo   - htmlcov eliminado
)
if exist ".pytest_cache" (
    rd /s /q ".pytest_cache" 2>nul
    echo   - .pytest_cache eliminado
)
echo Archivos de coverage eliminados
echo.

REM Eliminar archivos temporales
echo [7/7] Eliminando archivos temporales...
if exist "test_output.txt" del /q "test_output.txt" 2>nul
for %%f in (*.tmp) do del /q "%%f" 2>nul
echo Archivos temporales eliminados
echo.

echo ========================================
echo   LIMPIEZA COMPLETADA
echo ========================================
echo.
echo El proyecto ha sido limpiado exitosamente
echo.
echo IMPORTANTE:
echo - Las migraciones se mantuvieron intactas
echo - Ejecute inicializar.bat para reconfigurar
echo - O ejecute: python manage.py migrate
echo.
pause
exit /b 0
