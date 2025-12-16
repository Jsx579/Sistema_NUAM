@echo off
chcp 65001 >nul 2>&1
title Ejecutar Tests - NUAM
color 0D

echo ========================================
echo   EJECUTAR TESTS - PROYECTO NUAM
echo ========================================
echo.

REM Verificar que estamos en el directorio correcto
if not exist "manage.py" (
    echo ERROR: No se encuentra manage.py
    echo Por favor ejecute este script desde el directorio raiz del proyecto
    pause
    exit /b 1
)

echo Seleccione que tests desea ejecutar:
echo.
echo [1] Tests de Serializers y Logs
echo [2] Tests de Carga e Ingreso por Monto
echo [3] Tests de Verificacion del Sistema
echo [4] Tests de Corredor
echo [5] Todos los tests
echo [6] Salir
echo.
set /p opcion="Ingrese su opcion (1-6): "

if "%opcion%"=="1" (
    echo.
    echo ========================================
    echo   Tests de Serializers y Logs
    echo ========================================
    if exist "test_serializers_logs.py" (
        python test_serializers_logs.py
    ) else (
        echo ERROR: No se encuentra test_serializers_logs.py
    )
    echo.
    pause
    exit /b 0
)

if "%opcion%"=="2" (
    echo.
    echo ========================================
    echo   Tests de Carga e Ingreso por Monto
    echo ========================================
    if exist "test_carga_ingreso_monto.py" (
        python test_carga_ingreso_monto.py
    ) else (
        echo ERROR: No se encuentra test_carga_ingreso_monto.py
    )
    echo.
    pause
    exit /b 0
)

if "%opcion%"=="3" (
    echo.
    echo ========================================
    echo   Tests de Verificacion del Sistema
    echo ========================================
    if exist "test_verificacion_sistema.py" (
        python test_verificacion_sistema.py
    ) else (
        echo ERROR: No se encuentra test_verificacion_sistema.py
    )
    echo.
    pause
    exit /b 0
)

if "%opcion%"=="4" (
    echo.
    echo ========================================
    echo   Tests de Corredor
    echo ========================================
    if exist "test_corredor_simple.py" (
        python test_corredor_simple.py
    ) else (
        echo ERROR: No se encuentra test_corredor_simple.py
    )
    echo.
    pause
    exit /b 0
)

if "%opcion%"=="5" (
    echo.
    echo ========================================
    echo   EJECUTANDO TODOS LOS TESTS
    echo ========================================
    echo.
    
    set total_tests=0
    set tests_exitosos=0
    
    if exist "test_serializers_logs.py" (
        echo [1/4] Tests de Serializers y Logs
        echo ----------------------------------------
        python test_serializers_logs.py
        if %errorlevel% equ 0 set /a tests_exitosos+=1
        set /a total_tests+=1
        echo.
    )
    
    if exist "test_carga_ingreso_monto.py" (
        echo [2/4] Tests de Carga e Ingreso por Monto
        echo ----------------------------------------
        python test_carga_ingreso_monto.py
        if %errorlevel% equ 0 set /a tests_exitosos+=1
        set /a total_tests+=1
        echo.
    )
    
    if exist "test_verificacion_sistema.py" (
        echo [3/4] Tests de Verificacion del Sistema
        echo ----------------------------------------
        python test_verificacion_sistema.py
        if %errorlevel% equ 0 set /a tests_exitosos+=1
        set /a total_tests+=1
        echo.
    )
    
    if exist "test_corredor_simple.py" (
        echo [4/4] Tests de Corredor
        echo ----------------------------------------
        python test_corredor_simple.py
        if %errorlevel% equ 0 set /a tests_exitosos+=1
        set /a total_tests+=1
        echo.
    )
    
    echo ========================================
    echo   RESUMEN DE TESTS
    echo ========================================
    echo Tests ejecutados: %total_tests%
    echo Tests exitosos:   %tests_exitosos%
    echo.
    pause
    exit /b 0
)

if "%opcion%"=="6" (
    exit /b 0
)

echo.
echo Opcion invalida
pause
exit /b 1
