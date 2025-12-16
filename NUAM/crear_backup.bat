@echo off
chcp 65001 >nul 2>&1
title Crear Backup - NUAM
color 0C

echo ========================================
echo   CREAR BACKUP - PROYECTO NUAM
echo ========================================
echo.

REM Verificar que estamos en el directorio correcto
if not exist "manage.py" (
    echo ERROR: No se encuentra manage.py
    echo Por favor ejecute este script desde el directorio raiz del proyecto
    pause
    exit /b 1
)

REM Obtener fecha y hora actual
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value 2^>nul') do set datetime=%%I
if "%datetime%"=="" (
    REM Metodo alternativo si wmic falla
    for /f "tokens=1-3 delims=/ " %%a in ('date /t') do set fecha=%%c%%b%%a
    for /f "tokens=1-2 delims=: " %%a in ('time /t') do set hora=%%a%%b
    set timestamp=%fecha%_%hora%
) else (
    set fecha=%datetime:~0,8%
    set hora=%datetime:~8,6%
    set timestamp=%fecha%_%hora%
)

REM Crear carpeta de backups si no existe
if not exist "backups" (
    mkdir backups
    echo Carpeta 'backups' creada
)

REM Nombre del archivo de backup
set backup_file=backups\backup_nuam_%timestamp%.zip

echo Creando backup en: %backup_file%
echo Timestamp: %timestamp%
echo.

REM Verificar si existe PowerShell
where powershell >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: PowerShell no esta disponible
    echo No se puede crear el backup comprimido
    echo.
    echo Alternativa: Copie manualmente estos archivos:
    echo - db.sqlite3
    echo - Carpeta Prototipo
    echo - Carpeta NUAM
    echo - Carpeta templates
    echo - Carpeta static
    echo - Carpeta media
    echo - Requirements.txt
    echo - manage.py
    pause
    exit /b 1
)

echo Comprimiendo archivos...
echo - Base de datos (db.sqlite3)
echo - Archivos de configuracion
echo - Migraciones
echo - Archivos estaticos
echo - Templates
echo - Media
echo.

REM Crear lista de archivos a respaldar
set items_to_backup=
if exist "db.sqlite3" set items_to_backup=%items_to_backup%'db.sqlite3',
if exist "Prototipo" set items_to_backup=%items_to_backup%'Prototipo',
if exist "NUAM" set items_to_backup=%items_to_backup%'NUAM',
if exist "templates" set items_to_backup=%items_to_backup%'templates',
if exist "static" set items_to_backup=%items_to_backup%'static',
if exist "media" set items_to_backup=%items_to_backup%'media',
if exist "Requirements.txt" set items_to_backup=%items_to_backup%'Requirements.txt',
if exist "manage.py" set items_to_backup=%items_to_backup%'manage.py',
if exist "README.md" set items_to_backup=%items_to_backup%'README.md',
if exist "HISTORIAL_DESARROLLO.md" set items_to_backup=%items_to_backup%'HISTORIAL_DESARROLLO.md',

REM Remover la ultima coma
set items_to_backup=%items_to_backup:~0,-1%

REM Crear backup usando PowerShell
powershell -Command "try { Compress-Archive -Path %items_to_backup% -DestinationPath '%backup_file%' -Force -ErrorAction Stop; exit 0 } catch { Write-Host 'Error:' $_.Exception.Message; exit 1 }"

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo   BACKUP CREADO EXITOSAMENTE
    echo ========================================
    echo.
    echo Archivo: %backup_file%
    echo.
    
    REM Mostrar tamaño del archivo
    for %%A in ("%backup_file%") do (
        set /a size_kb=%%~zA/1024
        echo Tamaño: %%~zA bytes ^(!size_kb! KB^)
    )
    echo.
    echo El backup se encuentra en la carpeta 'backups'
    echo.
) else (
    echo.
    echo ERROR: No se pudo crear el backup
    echo Verifique que tiene permisos de escritura
    echo.
)

pause
exit /b %errorlevel%
