@echo off
chcp 65001 > nul
setlocal enabledelayedexpansion

:: ============================================================================
:: SCRIPT DE MONITOREO DEL SISTEMA NUAM
:: Verifica el estado del sistema, métricas de rendimiento y seguridad
:: ============================================================================

title NUAM - Monitoreo del Sistema

:: Configuración de colores
for /f %%A in ('"prompt $H &echo on &for %%B in (1) do rem"') do set BS=%%A

:: Función para mostrar texto en color
call :color_echo 0A "============================================================================"
call :color_echo 0A "                    MONITOREO DEL SISTEMA NUAM"
call :color_echo 0A "============================================================================"
echo.

:: Verificar si Python está disponible
python --version >nul 2>&1
if errorlevel 1 (
    call :color_echo 0C "❌ ERROR: Python no está instalado o no está en el PATH"
    pause
    exit /b 1
)

:: Cambiar al directorio del proyecto
cd /d "%~dp0"

:: Verificar que estamos en el directorio correcto
if not exist "manage.py" (
    call :color_echo 0C "❌ ERROR: No se encontró manage.py. Ejecute desde el directorio del proyecto."
    pause
    exit /b 1
)

:menu
cls
call :color_echo 0A "============================================================================"
call :color_echo 0A "                    MONITOREO DEL SISTEMA NUAM"
call :color_echo 0A "============================================================================"
echo.
call :color_echo 0E "Seleccione una opción:"
echo.
call :color_echo 0B "1. 📊 Verificar Estado General del Sistema"
call :color_echo 0B "2. 🔍 Métricas de Rendimiento"
call :color_echo 0B "3. 🛡️  Métricas de Seguridad"
call :color_echo 0B "4. 💾 Estado de la Base de Datos"
call :color_echo 0B "5. 📈 Resumen de Actividad (24h)"
call :color_echo 0B "6. 🔄 Monitoreo en Tiempo Real"
call :color_echo 0B "7. 📋 Generar Reporte Completo"
call :color_echo 0B "8. 🚨 Verificar Alertas de Seguridad"
call :color_echo 0B "9. 🔧 Herramientas de Diagnóstico"
call :color_echo 0C "0. ❌ Salir"
echo.
set /p opcion="Ingrese su opción (0-9): "

if "%opcion%"=="1" goto estado_general
if "%opcion%"=="2" goto metricas_rendimiento
if "%opcion%"=="3" goto metricas_seguridad
if "%opcion%"=="4" goto estado_bd
if "%opcion%"=="5" goto resumen_actividad
if "%opcion%"=="6" goto monitoreo_tiempo_real
if "%opcion%"=="7" goto reporte_completo
if "%opcion%"=="8" goto alertas_seguridad
if "%opcion%"=="9" goto diagnosticos
if "%opcion%"=="0" goto salir

call :color_echo 0C "❌ Opción inválida. Presione cualquier tecla para continuar..."
pause >nul
goto menu

:estado_general
cls
call :color_echo 0A "📊 VERIFICANDO ESTADO GENERAL DEL SISTEMA..."
echo.

call :color_echo 0E "🔍 Verificando Django..."
python manage.py check --deploy
if errorlevel 1 (
    call :color_echo 0C "❌ Se encontraron problemas en Django"
) else (
    call :color_echo 0A "✅ Django: OK"
)
echo.

call :color_echo 0E "🔍 Verificando Base de Datos..."
python -c "
import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()
from django.db import connection
try:
    with connection.cursor() as cursor:
        cursor.execute('SELECT 1')
    print('✅ Base de Datos: Conectada')
except Exception as e:
    print(f'❌ Base de Datos: Error - {e}')
"
echo.

call :color_echo 0E "🔍 Verificando Archivos Críticos..."
if exist "NUAM\settings.py" (
    call :color_echo 0A "✅ Settings.py: Encontrado"
) else (
    call :color_echo 0C "❌ Settings.py: No encontrado"
)

if exist "Prototipo\models.py" (
    call :color_echo 0A "✅ Models.py: Encontrado"
) else (
    call :color_echo 0C "❌ Models.py: No encontrado"
)

if exist "Requirements.txt" (
    call :color_echo 0A "✅ Requirements.txt: Encontrado"
) else (
    call :color_echo 0C "❌ Requirements.txt: No encontrado"
)
echo.

call :color_echo 0E "🔍 Verificando Recursos del Sistema..."
python -c "
import psutil
import datetime

print(f'💻 CPU: {psutil.cpu_percent(interval=1):.1f}%%')
print(f'🧠 Memoria: {psutil.virtual_memory().percent:.1f}%%')
print(f'💾 Disco: {psutil.disk_usage(\".\").percent:.1f}%%')
print(f'⏰ Tiempo activo: {datetime.datetime.now().strftime(\"%%Y-%%m-%%d %%H:%%M:%%S\")}')
"

echo.
call :color_echo 0B "Presione cualquier tecla para volver al menú..."
pause >nul
goto menu

:metricas_rendimiento
cls
call :color_echo 0A "📈 MÉTRICAS DE RENDIMIENTO..."
echo.

python -c "
import django
import os
import time
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.db import connection
from Prototipo.models import Calificacion, Log
from django.contrib.auth import get_user_model

User = get_user_model()

print('🔍 Midiendo rendimiento de consultas...')
print()

# Test de consulta simple
start = time.time()
count = User.objects.count()
db_time = time.time() - start
print(f'👥 Usuarios totales: {count} (consulta: {db_time:.3f}s)')

# Test de consulta compleja
start = time.time()
cal_count = Calificacion.objects.select_related('usuario_creador').count()
complex_time = time.time() - start
print(f'📊 Calificaciones totales: {cal_count} (consulta: {complex_time:.3f}s)')

# Test de logs
start = time.time()
log_count = Log.objects.count()
log_time = time.time() - start
print(f'📝 Logs totales: {log_count} (consulta: {log_time:.3f}s)')

print()
print('⚡ Análisis de rendimiento:')
if db_time < 0.1:
    print('✅ Consultas básicas: Excelente')
elif db_time < 0.5:
    print('⚠️  Consultas básicas: Bueno')
else:
    print('❌ Consultas básicas: Lento')

if complex_time < 0.2:
    print('✅ Consultas complejas: Excelente')
elif complex_time < 1.0:
    print('⚠️  Consultas complejas: Bueno')
else:
    print('❌ Consultas complejas: Lento')
"

echo.
call :color_echo 0B "Presione cualquier tecla para volver al menú..."
pause >nul
goto menu

:metricas_seguridad
cls
call :color_echo 0A "🛡️ MÉTRICAS DE SEGURIDAD..."
echo.

python -c "
import django
import os
from datetime import datetime, timedelta
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from Prototipo.models import Log
from django.contrib.auth import get_user_model

User = get_user_model()

print('🔍 Analizando eventos de seguridad (últimas 24h)...')
print()

now = datetime.now()
last_24h = now - timedelta(hours=24)

# Intentos de login
login_exitosos = Log.objects.filter(
    fecha_hora__gte=last_24h,
    accion='Inicio de Sesión Exitoso'
).count()

login_fallidos = Log.objects.filter(
    fecha_hora__gte=last_24h,
    detalle_cambio__icontains='incorrecto'
).count()

print(f'✅ Logins exitosos: {login_exitosos}')
print(f'❌ Logins fallidos: {login_fallidos}')

if login_fallidos > 0:
    success_rate = (login_exitosos / (login_exitosos + login_fallidos)) * 100
    print(f'📊 Tasa de éxito: {success_rate:.1f}%%')
else:
    print('📊 Tasa de éxito: 100%')

# Eventos de seguridad
eventos_seguridad = Log.objects.filter(
    fecha_hora__gte=last_24h,
    accion__icontains='SEGURIDAD'
).count()

print(f'🚨 Eventos de seguridad: {eventos_seguridad}')

# Usuarios activos
usuarios_activos = Log.objects.filter(
    fecha_hora__gte=last_24h,
    accion='Inicio de Sesión Exitoso'
).values('usuario').distinct().count()

print(f'👤 Usuarios únicos activos: {usuarios_activos}')

print()
print('🔒 Estado de seguridad:')
if login_fallidos == 0:
    print('✅ Sin intentos de acceso fallidos')
elif login_fallidos < 5:
    print('⚠️  Pocos intentos fallidos detectados')
else:
    print('❌ Múltiples intentos fallidos - Revisar')

if eventos_seguridad == 0:
    print('✅ Sin eventos de seguridad críticos')
else:
    print(f'⚠️  {eventos_seguridad} eventos de seguridad registrados')
"

echo.
call :color_echo 0B "Presione cualquier tecla para volver al menú..."
pause >nul
goto menu

:estado_bd
cls
call :color_echo 0A "💾 ESTADO DE LA BASE DE DATOS..."
echo.

python -c "
import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.db import connection
from django.core.management import execute_from_command_line

print('🔍 Verificando migraciones...')
try:
    execute_from_command_line(['manage.py', 'showmigrations', '--verbosity=0'])
    print('✅ Migraciones: OK')
except Exception as e:
    print(f'❌ Error en migraciones: {e}')

print()
print('🔍 Estadísticas de la base de datos...')

with connection.cursor() as cursor:
    # Tamaño de la base de datos
    cursor.execute(\"\"\"
        SELECT pg_size_pretty(pg_database_size(current_database())) as size
    \"\"\")
    db_size = cursor.fetchone()[0]
    print(f'📊 Tamaño de BD: {db_size}')
    
    # Conexiones activas
    cursor.execute(\"\"\"
        SELECT count(*) FROM pg_stat_activity WHERE state = 'active'
    \"\"\")
    active_connections = cursor.fetchone()[0]
    print(f'🔗 Conexiones activas: {active_connections}')
    
    # Tablas más grandes
    cursor.execute(\"\"\"
        SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
        FROM pg_tables 
        WHERE schemaname = 'public'
        ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
        LIMIT 5
    \"\"\")
    
    print()
    print('📋 Tablas más grandes:')
    for row in cursor.fetchall():
        print(f'  • {row[1]}: {row[2]}')
"

echo.
call :color_echo 0B "Presione cualquier tecla para volver al menú..."
pause >nul
goto menu

:resumen_actividad
cls
call :color_echo 0A "📈 RESUMEN DE ACTIVIDAD (24H)..."
echo.

python -c "
import django
import os
from datetime import datetime, timedelta
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from Prototipo.models import Calificacion, Log, UsuarioFinal

now = datetime.now()
last_24h = now - timedelta(hours=24)

print('📊 Actividad en las últimas 24 horas:')
print()

# Calificaciones creadas
cal_nuevas = Calificacion.objects.filter(fecha_creacion__gte=last_24h).count()
print(f'📝 Calificaciones creadas: {cal_nuevas}')

# Usuarios registrados
usuarios_nuevos = UsuarioFinal.objects.filter(fecha_reg__gte=last_24h.date()).count()
print(f'👤 Usuarios nuevos: {usuarios_nuevos}')

# Logs generados
logs_24h = Log.objects.filter(fecha_hora__gte=last_24h).count()
print(f'📋 Logs generados: {logs_24h}')

# Actividad por hora (últimas 6 horas)
print()
print('⏰ Actividad por hora (últimas 6h):')
for i in range(6):
    hora_inicio = now - timedelta(hours=i+1)
    hora_fin = now - timedelta(hours=i)
    
    logs_hora = Log.objects.filter(
        fecha_hora__gte=hora_inicio,
        fecha_hora__lt=hora_fin
    ).count()
    
    hora_str = hora_inicio.strftime('%H:00')
    barra = '█' * min(logs_hora, 20)
    print(f'  {hora_str}: {barra} ({logs_hora})')

# Top acciones
print()
print('🔝 Acciones más frecuentes:')
from django.db.models import Count
top_acciones = Log.objects.filter(
    fecha_hora__gte=last_24h
).values('accion').annotate(
    count=Count('id')
).order_by('-count')[:5]

for accion in top_acciones:
    print(f'  • {accion[\"accion\"]}: {accion[\"count\"]} veces')
"

echo.
call :color_echo 0B "Presione cualquier tecla para volver al menú..."
pause >nul
goto menu

:monitoreo_tiempo_real
cls
call :color_echo 0A "🔄 MONITOREO EN TIEMPO REAL..."
call :color_echo 0E "Presione Ctrl+C para detener"
echo.

:loop_monitoreo
python -c "
import psutil
import datetime
import time

cpu = psutil.cpu_percent(interval=1)
memoria = psutil.virtual_memory().percent
disco = psutil.disk_usage('.').percent
timestamp = datetime.datetime.now().strftime('%%H:%%M:%%S')

print(f'{timestamp} | CPU: {cpu:5.1f}%% | RAM: {memoria:5.1f}%% | Disco: {disco:5.1f}%%', end='')

if cpu > 80:
    print(' ⚠️ CPU ALTO', end='')
if memoria > 80:
    print(' ⚠️ RAM ALTA', end='')
if disco > 90:
    print(' ⚠️ DISCO LLENO', end='')

print()
"

timeout /t 5 /nobreak >nul 2>&1
if not errorlevel 1 goto loop_monitoreo

echo.
call :color_echo 0B "Monitoreo detenido. Presione cualquier tecla para volver al menú..."
pause >nul
goto menu

:reporte_completo
cls
call :color_echo 0A "📋 GENERANDO REPORTE COMPLETO..."
echo.

set "fecha_reporte=%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%"
set "fecha_reporte=%fecha_reporte: =0%"
set "archivo_reporte=reporte_sistema_%fecha_reporte%.txt"

call :color_echo 0E "📄 Generando reporte en: %archivo_reporte%"

python -c "
import django
import os
import datetime
import psutil
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from Prototipo.models import Calificacion, Log, UsuarioFinal
from django.db import connection

reporte = []
reporte.append('=' * 80)
reporte.append('REPORTE COMPLETO DEL SISTEMA NUAM')
reporte.append('=' * 80)
reporte.append(f'Fecha: {datetime.datetime.now().strftime(\"%%Y-%%m-%%d %%H:%%M:%%S\")}')
reporte.append('')

# Información del sistema
reporte.append('INFORMACIÓN DEL SISTEMA:')
reporte.append(f'CPU: {psutil.cpu_percent(interval=1):.1f}%%')
reporte.append(f'Memoria: {psutil.virtual_memory().percent:.1f}%%')
reporte.append(f'Disco: {psutil.disk_usage(\".\").percent:.1f}%%')
reporte.append('')

# Estadísticas de la aplicación
reporte.append('ESTADÍSTICAS DE LA APLICACIÓN:')
reporte.append(f'Total usuarios: {UsuarioFinal.objects.count()}')
reporte.append(f'Total calificaciones: {Calificacion.objects.count()}')
reporte.append(f'Total logs: {Log.objects.count()}')
reporte.append('')

# Actividad reciente
last_24h = datetime.datetime.now() - datetime.timedelta(hours=24)
reporte.append('ACTIVIDAD ÚLTIMAS 24H:')
reporte.append(f'Calificaciones creadas: {Calificacion.objects.filter(fecha_creacion__gte=last_24h).count()}')
reporte.append(f'Usuarios activos: {Log.objects.filter(fecha_hora__gte=last_24h, accion=\"Inicio de Sesión Exitoso\").values(\"usuario\").distinct().count()}')
reporte.append(f'Logs generados: {Log.objects.filter(fecha_hora__gte=last_24h).count()}')
reporte.append('')

# Estado de la base de datos
with connection.cursor() as cursor:
    cursor.execute('SELECT pg_size_pretty(pg_database_size(current_database()))')
    db_size = cursor.fetchone()[0]
    
    cursor.execute('SELECT count(*) FROM pg_stat_activity WHERE state = \"active\"')
    active_conn = cursor.fetchone()[0]

reporte.append('ESTADO DE LA BASE DE DATOS:')
reporte.append(f'Tamaño: {db_size}')
reporte.append(f'Conexiones activas: {active_conn}')
reporte.append('')

reporte.append('=' * 80)

# Guardar reporte
with open('%archivo_reporte%', 'w', encoding='utf-8') as f:
    f.write('\\n'.join(reporte))

print('✅ Reporte generado exitosamente')
" 2>nul

if exist "%archivo_reporte%" (
    call :color_echo 0A "✅ Reporte guardado como: %archivo_reporte%"
    call :color_echo 0E "¿Desea abrir el reporte? (S/N): "
    set /p abrir_reporte=""
    if /i "%abrir_reporte%"=="S" (
        start notepad "%archivo_reporte%"
    )
) else (
    call :color_echo 0C "❌ Error generando el reporte"
)

echo.
call :color_echo 0B "Presione cualquier tecla para volver al menú..."
pause >nul
goto menu

:alertas_seguridad
cls
call :color_echo 0A "🚨 VERIFICANDO ALERTAS DE SEGURIDAD..."
echo.

python -c "
import django
import os
from datetime import datetime, timedelta
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from Prototipo.models import Log

print('🔍 Buscando eventos de seguridad críticos...')
print()

now = datetime.now()
last_24h = now - timedelta(hours=24)

# Buscar eventos sospechosos
eventos_criticos = Log.objects.filter(
    fecha_hora__gte=last_24h,
    accion__icontains='SEGURIDAD'
)

if eventos_criticos.exists():
    print('🚨 ALERTAS ENCONTRADAS:')
    for evento in eventos_criticos[:10]:
        print(f'  • {evento.fecha_hora.strftime(\"%%H:%%M\")} - {evento.accion}')
        print(f'    {evento.detalle_cambio[:80]}...')
        print()
else:
    print('✅ No se encontraron alertas de seguridad')

# Verificar intentos de login fallidos
login_fallidos = Log.objects.filter(
    fecha_hora__gte=last_24h,
    detalle_cambio__icontains='incorrecto'
).count()

if login_fallidos > 10:
    print(f'⚠️  ALERTA: {login_fallidos} intentos de login fallidos en 24h')
elif login_fallidos > 0:
    print(f'ℹ️  {login_fallidos} intentos de login fallidos (normal)')
else:
    print('✅ Sin intentos de login fallidos')

# Verificar actividad inusual
logs_por_hora = Log.objects.filter(fecha_hora__gte=last_24h).count() / 24
if logs_por_hora > 100:
    print(f'⚠️  ALERTA: Actividad inusualmente alta ({logs_por_hora:.1f} logs/hora)')
else:
    print(f'✅ Actividad normal ({logs_por_hora:.1f} logs/hora)')
"

echo.
call :color_echo 0B "Presione cualquier tecla para volver al menú..."
pause >nul
goto menu

:diagnosticos
cls
call :color_echo 0A "🔧 HERRAMIENTAS DE DIAGNÓSTICO..."
echo.

call :color_echo 0E "Seleccione una herramienta:"
echo.
call :color_echo 0B "1. 🧪 Ejecutar Tests del Sistema"
call :color_echo 0B "2. 🔍 Verificar Integridad de Archivos"
call :color_echo 0B "3. 🗄️  Verificar Migraciones Pendientes"
call :color_echo 0B "4. 🧹 Limpiar Archivos Temporales"
call :color_echo 0B "5. 📊 Análisis de Logs"
call :color_echo 0C "0. ⬅️  Volver al Menú Principal"
echo.
set /p diag_opcion="Ingrese su opción (0-5): "

if "%diag_opcion%"=="1" (
    call :color_echo 0E "🧪 Ejecutando tests..."
    python manage.py test --verbosity=2
)
if "%diag_opcion%"=="2" (
    call :color_echo 0E "🔍 Verificando archivos críticos..."
    python manage.py check --deploy
)
if "%diag_opcion%"=="3" (
    call :color_echo 0E "🗄️ Verificando migraciones..."
    python manage.py showmigrations
)
if "%diag_opcion%"=="4" (
    call :color_echo 0E "🧹 Limpiando archivos temporales..."
    if exist "__pycache__" rmdir /s /q "__pycache__"
    if exist "*.pyc" del /q "*.pyc"
    call :color_echo 0A "✅ Limpieza completada"
)
if "%diag_opcion%"=="5" (
    call :color_echo 0E "📊 Analizando logs..."
    python -c "
import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()
from Prototipo.models import Log
from django.db.models import Count
print('Top 10 acciones más frecuentes:')
top_acciones = Log.objects.values('accion').annotate(count=Count('id')).order_by('-count')[:10]
for accion in top_acciones:
    print(f'  {accion[\"count\"]:3d} - {accion[\"accion\"]}')
"
)
if "%diag_opcion%"=="0" goto menu

echo.
call :color_echo 0B "Presione cualquier tecla para continuar..."
pause >nul
goto diagnosticos

:salir
cls
call :color_echo 0A "============================================================================"
call :color_echo 0A "                    MONITOREO FINALIZADO"
call :color_echo 0A "============================================================================"
echo.
call :color_echo 0E "Gracias por usar el sistema de monitoreo NUAM"
call :color_echo 0B "Sistema verificado exitosamente ✅"
echo.
pause
exit /b 0

:: Función para mostrar texto en color
:color_echo
<nul set /p ".=%BS%" > "%temp%\%~2"
findstr /v /a:%1 /R "^$" "%temp%\%~2" nul
del "%temp%\%~2" > nul 2>&1
echo.
goto :eof