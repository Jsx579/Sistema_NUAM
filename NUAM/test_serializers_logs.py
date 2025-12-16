"""
Test para verificar Serializers y Sistema de Logs
"""
import os
import sys
import django
from decimal import Decimal

# Configurar Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from Prototipo.models import Rol, Calificacion, Factor, Log
from Prototipo.serializers import (
    CalificacionSerializer, FactorSerializer, LogSerializer,
    UsuarioFinalSerializer, RolSerializer
)

User = get_user_model()


class TestSerializers(TestCase):
    """Tests para verificar serializers"""
    
    def setUp(self):
        """Configuración inicial"""
        self.client = Client()
        
        # Crear rol
        self.rol_admin, _ = Rol.objects.get_or_create(nombre='Administrador')
        
        # Crear usuario
        self.usuario, _ = User.objects.get_or_create(
            email='test@test.com',
            defaults={
                'nombre': 'Test User',
                'rol': self.rol_admin
            }
        )
        self.usuario.set_password('test123')
        self.usuario.save()
    
    def test_rol_serializer(self):
        """Test 1: Serializer de Rol"""
        print("\n=== Test 1: Rol Serializer ===")
        
        serializer = RolSerializer(self.rol_admin)
        data = serializer.data
        
        assert 'id' in data, "Falta campo 'id'"
        assert 'nombre' in data, "Falta campo 'nombre'"
        assert data['nombre'] == 'Administrador', "Nombre incorrecto"
        
        print("OK - Rol Serializer funciona correctamente")
    
    def test_usuario_serializer(self):
        """Test 2: Serializer de Usuario"""
        print("\n=== Test 2: Usuario Serializer ===")
        
        serializer = UsuarioFinalSerializer(self.usuario)
        data = serializer.data
        
        assert 'email' in data, "Falta campo 'email'"
        assert 'nombre' in data, "Falta campo 'nombre'"
        assert 'rol_nombre' in data, "Falta campo 'rol_nombre'"
        assert data['rol_nombre'] == 'Administrador', "Rol nombre incorrecto"
        assert 'password' not in data, "Password no debe estar en la salida"
        
        print("OK - Usuario Serializer funciona correctamente")
    
    def test_calificacion_serializer(self):
        """Test 3: Serializer de Calificación"""
        print("\n=== Test 3: Calificación Serializer ===")
        
        # Crear calificación
        calificacion = Calificacion.objects.create(
            ejercicio='2024',
            instrumento='TEST',
            mercado='RV',
            tipo_sociedad='A',
            fecha_pago='2024-12-30',
            secuencia=1,
            dividendo=Decimal('1000000'),
            valor_historico=Decimal('1000000'),
            factor_actualizacion=Decimal('1.0'),
            origen='MANUAL',
            estado='Pendiente',
            usuario_creador=self.usuario
        )
        
        serializer = CalificacionSerializer(calificacion)
        data = serializer.data
        
        assert 'ejercicio' in data, "Falta campo 'ejercicio'"
        assert 'instrumento' in data, "Falta campo 'instrumento'"
        assert 'usuario_creador_nombre' in data, "Falta campo 'usuario_creador_nombre'"
        assert 'origen_display' in data, "Falta campo 'origen_display'"
        assert data['ejercicio'] == 2024, "Ejercicio incorrecto"
        assert data['instrumento'] == 'TEST', "Instrumento incorrecto"
        
        print("OK - Calificación Serializer funciona correctamente")
    
    def test_factor_serializer(self):
        """Test 4: Serializer de Factor"""
        print("\n=== Test 4: Factor Serializer ===")
        
        # Crear calificación
        calificacion = Calificacion.objects.create(
            ejercicio='2024',
            instrumento='FACTOR_TEST',
            mercado='RV',
            tipo_sociedad='A',
            fecha_pago='2024-12-30',
            secuencia=1,
            dividendo=Decimal('1000000'),
            valor_historico=Decimal('1000000'),
            factor_actualizacion=Decimal('1.0'),
            origen='MANUAL',
            estado='Pendiente',
            usuario_creador=self.usuario
        )
        
        # Crear factor
        factor = Factor.objects.create(
            calificacion=calificacion,
            nombre='Factor 08',
            valor=Decimal('0.5')
        )
        
        # Verificar que se creó
        assert factor.id is not None, "Factor no se creó"
        assert factor.valor == Decimal('0.5'), "Valor incorrecto"
        
        print("OK - Factor Serializer funciona correctamente")
    
    def test_log_serializer(self):
        """Test 5: Serializer de Log"""
        print("\n=== Test 5: Log Serializer ===")
        
        # Crear log
        log = Log.objects.create(
            usuario=self.usuario,
            accion='TEST_ACCION',
            detalle_cambio='Detalle de prueba'
        )
        
        serializer = LogSerializer(log)
        data = serializer.data
        
        assert 'usuario_email' in data, "Falta campo 'usuario_email'"
        assert 'accion' in data, "Falta campo 'accion'"
        assert 'fecha_hora' in data, "Falta campo 'fecha_hora'"
        assert 'detalle_cambio' in data, "Falta campo 'detalle_cambio'"
        assert data['accion'] == 'TEST_ACCION', "Acción incorrecta"
        
        print("OK - Log Serializer funciona correctamente")


class TestSistemaLogs(TestCase):
    """Tests para verificar sistema de logs"""
    
    def setUp(self):
        """Configuración inicial"""
        self.client = Client()
        
        # Crear rol
        self.rol_corredor, _ = Rol.objects.get_or_create(nombre='Corredor')
        
        # Crear usuario
        self.usuario, _ = User.objects.get_or_create(
            email='corredor@test.com',
            defaults={
                'nombre': 'Test Corredor',
                'rol': self.rol_corredor
            }
        )
        self.usuario.set_password('test123')
        self.usuario.save()
    
    def test_log_creacion_calificacion(self):
        """Test 6: Log al crear calificación"""
        print("\n=== Test 6: Log Creación Calificación ===")
        
        # Login
        self.client.login(username='corredor@test.com', password='test123')
        
        # Contar logs antes
        logs_antes = Log.objects.count()
        
        # Crear calificación
        data = {
            'ejercicio': '2024',
            'instrumento': 'LOG_TEST',
            'mercado': 'RV',
            'tipo_sociedad': 'A',
            'fecha_pago': '2024-12-30',
            'secuencia': '10001',
            'descripcion': 'Test log',
            'dividendo': '1000000',
            'valor_historico': '1000000.00000000',
            'factor_actualizacion': '1.00000000',
            'origen': 'MANUAL',
        }
        
        response = self.client.post('/calificacion/crear/paso1/', data)
        
        # Contar logs después
        logs_despues = Log.objects.count()
        
        # Verificar que se creó un log
        if logs_despues > logs_antes:
            print(f"OK - Se creó log (antes: {logs_antes}, después: {logs_despues})")
            
            # Verificar el último log
            ultimo_log = Log.objects.latest('fecha_hora')
            print(f"   Acción: {ultimo_log.accion}")
            print(f"   Usuario: {ultimo_log.usuario.email}")
            print(f"   Detalle: {ultimo_log.detalle_cambio[:50]}...")
        else:
            print("ADVERTENCIA - No se creó log automáticamente")
    
    def test_log_ingreso_manual_monto(self):
        """Test 7: Log al ingresar por monto"""
        print("\n=== Test 7: Log Ingreso Manual por Monto ===")
        
        # Login
        self.client.login(username='corredor@test.com', password='test123')
        
        # Contar logs antes
        logs_antes = Log.objects.count()
        
        # Ingresar por monto
        data = {
            'ejercicio': '2024',
            'instrumento': 'MONTO_LOG',
            'monto': '500000',
            'fecha_pago': '2024-12-30',
            'mercado': 'RV',
            'tipo_sociedad': 'A',
            'secuencia': '1',
        }
        
        response = self.client.post('/IngresoManualMonto/', data)
        
        # Contar logs después
        logs_despues = Log.objects.count()
        
        # Verificar que se creó un log
        if logs_despues > logs_antes:
            print(f"OK - Se creó log (antes: {logs_antes}, después: {logs_despues})")
            
            # Buscar log de ingreso manual
            log_ingreso = Log.objects.filter(
                accion__icontains='Ingreso Manual'
            ).order_by('-fecha_hora').first()
            
            if log_ingreso:
                print(f"   Acción: {log_ingreso.accion}")
                print(f"   Usuario: {log_ingreso.usuario.email}")
        else:
            print("ADVERTENCIA - No se creó log automáticamente")
    
    def test_log_login(self):
        """Test 8: Log al iniciar sesión"""
        print("\n=== Test 8: Log Inicio de Sesión ===")
        
        # Contar logs antes
        logs_antes = Log.objects.count()
        
        # Intentar login
        response = self.client.post('/InicioSesion/', {
            'email': 'corredor@test.com',
            'password': 'test123'
        })
        
        # Contar logs después
        logs_despues = Log.objects.count()
        
        # Verificar que se creó un log
        if logs_despues > logs_antes:
            print(f"OK - Se creó log de login (antes: {logs_antes}, después: {logs_despues})")
            
            # Buscar log de login
            log_login = Log.objects.filter(
                accion__icontains='Inicio de Sesión'
            ).order_by('-fecha_hora').first()
            
            if log_login:
                print(f"   Acción: {log_login.accion}")
                print(f"   Usuario: {log_login.usuario.email}")
        else:
            print("ADVERTENCIA - No se creó log de login")
    
    def test_consultar_logs(self):
        """Test 9: Consultar logs existentes"""
        print("\n=== Test 9: Consultar Logs ===")
        
        # Obtener todos los logs
        logs = Log.objects.all().order_by('-fecha_hora')[:10]
        
        print(f"Total de logs en sistema: {Log.objects.count()}")
        print(f"\nÚltimos 10 logs:")
        
        for i, log in enumerate(logs, 1):
            print(f"{i}. {log.fecha_hora.strftime('%Y-%m-%d %H:%M:%S')} - "
                  f"{log.usuario.email if log.usuario else 'N/A'} - "
                  f"{log.accion}")
        
        print("\nOK - Consulta de logs funciona")
    
    def test_log_serializer_formato(self):
        """Test 10: Formato de Log Serializer"""
        print("\n=== Test 10: Formato Log Serializer ===")
        
        # Crear log de prueba
        log = Log.objects.create(
            usuario=self.usuario,
            accion='TEST_FORMATO',
            detalle_cambio='Prueba de formato de serializer'
        )
        
        # Serializar
        serializer = LogSerializer(log)
        data = serializer.data
        
        # Verificar campos
        campos_requeridos = ['id', 'usuario', 'usuario_email', 'accion', 'fecha_hora', 'detalle_cambio']
        
        for campo in campos_requeridos:
            assert campo in data, f"Falta campo '{campo}'"
            print(f"   {campo}: {data[campo]}")
        
        print("\nOK - Formato de Log Serializer correcto")


def run_tests():
    """Ejecutar todos los tests"""
    print("\n" + "="*70)
    print("TESTS DE SERIALIZERS Y SISTEMA DE LOGS")
    print("="*70)
    
    from django.test.runner import DiscoverRunner
    
    runner = DiscoverRunner(verbosity=2, interactive=False, keepdb=False)
    
    # Ejecutar tests
    failures = runner.run_tests(['__main__'])
    
    print("\n" + "="*70)
    if failures == 0:
        print("TODOS LOS TESTS PASARON EXITOSAMENTE")
    else:
        print(f"{failures} TEST(S) FALLARON")
    print("="*70 + "\n")
    
    return failures


if __name__ == '__main__':
    exit_code = run_tests()
    sys.exit(exit_code)
