"""
Script simple para verificar Serializers y Logs
"""
import os
import sys
import django

# Configurar Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from Prototipo.models import Log, Calificacion, Rol
from Prototipo.serializers import LogSerializer, CalificacionSerializer, RolSerializer
from django.contrib.auth import get_user_model

User = get_user_model()

print("\n" + "="*70)
print("VERIFICACIÓN DE SERIALIZERS Y SISTEMA DE LOGS")
print("="*70)

# Test 1: Verificar Rol Serializer
print("\n1. Verificando Rol Serializer...")
try:
    rol = Rol.objects.first()
    if rol:
        serializer = RolSerializer(rol)
        print(f"   OK - Rol: {serializer.data}")
    else:
        print("   ADVERTENCIA - No hay roles en la BD")
except Exception as e:
    print(f"   ERROR - {e}")

# Test 2: Verificar Log Serializer
print("\n2. Verificando Log Serializer...")
try:
    log = Log.objects.first()
    if log:
        serializer = LogSerializer(log)
        data = serializer.data
        print(f"   OK - Log ID: {data['id']}")
        print(f"   Usuario: {data.get('usuario_email', 'N/A')}")
        print(f"   Acción: {data['accion']}")
        print(f"   Fecha: {data['fecha_hora']}")
    else:
        print("   ADVERTENCIA - No hay logs en la BD")
except Exception as e:
    print(f"   ERROR - {e}")

# Test 3: Verificar Calificación Serializer
print("\n3. Verificando Calificación Serializer...")
try:
    calificacion = Calificacion.objects.first()
    if calificacion:
        serializer = CalificacionSerializer(calificacion)
        data = serializer.data
        print(f"   OK - Calificación ID: {data['id']}")
        print(f"   Ejercicio: {data['ejercicio']}")
        print(f"   Instrumento: {data['instrumento']}")
        print(f"   Estado: {data['estado']}")
    else:
        print("   ADVERTENCIA - No hay calificaciones en la BD")
except Exception as e:
    print(f"   ERROR - {e}")

# Test 4: Contar logs en el sistema
print("\n4. Estadísticas de Logs...")
try:
    total_logs = Log.objects.count()
    print(f"   Total de logs: {total_logs}")
    
    if total_logs > 0:
        # Logs por acción
        from django.db.models import Count
        logs_por_accion = Log.objects.values('accion').annotate(
            total=Count('accion')
        ).order_by('-total')[:5]
        
        print("\n   Top 5 acciones más registradas:")
        for item in logs_por_accion:
            print(f"   - {item['accion']}: {item['total']} veces")
        
        # Últimos 5 logs
        print("\n   Últimos 5 logs:")
        ultimos_logs = Log.objects.all().order_by('-fecha_hora')[:5]
        for log in ultimos_logs:
            usuario_email = log.usuario.email if log.usuario else 'N/A'
            fecha = log.fecha_hora.strftime('%Y-%m-%d %H:%M:%S')
            print(f"   - {fecha} | {usuario_email} | {log.accion}")
except Exception as e:
    print(f"   ERROR - {e}")

# Test 5: Verificar que los serializers tienen los campos correctos
print("\n5. Verificando campos de serializers...")
try:
    # LogSerializer
    log_fields = LogSerializer.Meta.fields
    print(f"   LogSerializer campos: {log_fields}")
    
    # CalificacionSerializer
    cal_fields = CalificacionSerializer.Meta.fields
    print(f"   CalificacionSerializer tiene {len(cal_fields)} campos")
    
    # RolSerializer
    rol_fields = RolSerializer.Meta.fields
    print(f"   RolSerializer campos: {rol_fields}")
    
    print("   OK - Todos los serializers tienen campos definidos")
except Exception as e:
    print(f"   ERROR - {e}")

# Test 6: Crear un log de prueba
print("\n6. Creando log de prueba...")
try:
    usuario = User.objects.first()
    if usuario:
        log_prueba = Log.objects.create(
            usuario=usuario,
            accion='VERIFICACION_SISTEMA',
            detalle_cambio='Test de verificación de serializers y logs'
        )
        print(f"   OK - Log creado con ID: {log_prueba.id}")
        
        # Serializar el log creado
        serializer = LogSerializer(log_prueba)
        print(f"   Serializado correctamente: {serializer.data['accion']}")
    else:
        print("   ADVERTENCIA - No hay usuarios para crear log")
except Exception as e:
    print(f"   ERROR - {e}")

print("\n" + "="*70)
print("VERIFICACIÓN COMPLETADA")
print("="*70 + "\n")
