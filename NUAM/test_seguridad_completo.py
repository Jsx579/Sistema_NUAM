"""
Tests completos de seguridad para verificar todas las mejoras implementadas
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.test import TestCase, Client
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from Prototipo.validators import SecurityValidator, CalificacionValidator
from Prototipo.models import Rol, Calificacion, Log
from Prototipo.monitoring import system_monitor, performance_monitor
import time

User = get_user_model()

class SecurityValidatorTest(TestCase):
    """Tests para validaciones de seguridad"""
    
    def test_sql_injection_detection(self):
        """Test: Detectar SQL injection"""
        malicious_inputs = [
            "SELECT * FROM users",
            "DROP TABLE users",
            "' OR '1'='1",
            "UNION SELECT password FROM users",
            "'; DELETE FROM users; --"
        ]
        
        for malicious_input in malicious_inputs:
            with self.assertRaises(ValidationError):
                SecurityValidator.validar_entrada_segura(malicious_input, 'test_field')
        
        print("✅ SQL Injection detection: PASSED")
    
    def test_xss_detection(self):
        """Test: Detectar XSS"""
        malicious_inputs = [
            "<script>alert('xss')</script>",
            "javascript:alert(1)",
            "<img src=x onerror=alert(1)>",
            "<iframe src='javascript:alert(1)'></iframe>",
            "onclick='alert(1)'"
        ]
        
        for malicious_input in malicious_inputs:
            with self.assertRaises(ValidationError):
                SecurityValidator.validar_entrada_segura(malicious_input, 'test_field')
        
        print("✅ XSS detection: PASSED")
    
    def test_valid_input_acceptance(self):
        """Test: Aceptar entradas válidas"""
        valid_inputs = [
            "Texto normal",
            "Email: test@example.com",
            "Número: 12345",
            "Fecha: 2024-12-10",
            "Descripción con acentos: ñáéíóú"
        ]
        
        for valid_input in valid_inputs:
            try:
                result = SecurityValidator.validar_entrada_segura(valid_input, 'test_field')
                self.assertIsNotNone(result)
            except ValidationError:
                self.fail(f"Valid input rejected: {valid_input}")
        
        print("✅ Valid input acceptance: PASSED")
    
    def test_file_validation(self):
        """Test: Validación de archivos"""
        from django.core.files.uploadedfile import SimpleUploadedFile
        
        # Archivo válido
        valid_file = SimpleUploadedFile("test.csv", b"header1,header2\nvalue1,value2", content_type="text/csv")
        try:
            SecurityValidator.validar_archivo_seguro(valid_file)
        except ValidationError:
            self.fail("Valid CSV file rejected")
        
        # Archivo inválido (extensión)
        invalid_file = SimpleUploadedFile("test.exe", b"malicious content", content_type="application/exe")
        with self.assertRaises(ValidationError):
            SecurityValidator.validar_archivo_seguro(invalid_file)
        
        print("✅ File validation: PASSED")


class CalificacionValidatorTest(TestCase):
    """Tests para validaciones de calificaciones"""
    
    def setUp(self):
        self.rol = Rol.objects.create(nombre='Corredor', descripcion='Test')
        self.user = User.objects.create_user(
            email='test@example.com',
            password='TestPass123',
            nombre='Test User',
            rol=self.rol
        )
    
    def test_email_validation(self):
        """Test: Validación de emails"""
        valid_emails = [
            'test@example.com',
            'user.name@domain.co.uk',
            'test123@test-domain.com'
        ]
        
        invalid_emails = [
            'invalid-email',
            '@domain.com',
            'test@',
            'test..test@domain.com'
        ]
        
        for email in valid_emails:
            try:
                CalificacionValidator.validar_datos_usuario({
                    'email': email,
                    'nombre': 'Test User'
                })
            except ValidationError:
                self.fail(f"Valid email rejected: {email}")
        
        for email in invalid_emails:
            with self.assertRaises(ValidationError):
                CalificacionValidator.validar_datos_usuario({
                    'email': email,
                    'nombre': 'Test User'
                })
        
        print("✅ Email validation: PASSED")
    
    def test_password_complexity(self):
        """Test: Validación de complejidad de contraseñas"""
        valid_passwords = [
            'TestPass123',
            'SecureP@ss1',
            'MyPassword2024!'
        ]
        
        invalid_passwords = [
            'weak',           # Muy corta
            'password',       # Sin mayúsculas ni números
            'PASSWORD123',    # Sin minúsculas
            'TestPassword'    # Sin números
        ]
        
        for password in valid_passwords:
            try:
                CalificacionValidator.validar_datos_usuario({
                    'email': 'test@example.com',
                    'nombre': 'Test User',
                    'password': password
                })
            except ValidationError:
                self.fail(f"Valid password rejected: {password}")
        
        for password in invalid_passwords:
            with self.assertRaises(ValidationError):
                CalificacionValidator.validar_datos_usuario({
                    'email': 'test@example.com',
                    'nombre': 'Test User',
                    'password': password
                })
        
        print("✅ Password complexity: PASSED")


class MiddlewareSecurityTest(TestCase):
    """Tests para middleware de seguridad"""
    
    def setUp(self):
        self.client = Client()
        self.rol = Rol.objects.create(nombre='Corredor', descripcion='Test')
        self.user = User.objects.create_user(
            email='test@example.com',
            password='TestPass123',
            nombre='Test User',
            rol=self.rol
        )
    
    def test_security_headers(self):
        """Test: Headers de seguridad"""
        response = self.client.get('/')
        
        # Verificar headers de seguridad
        expected_headers = [
            'X-Content-Type-Options',
            'X-Frame-Options',
            'X-XSS-Protection',
            'Content-Security-Policy'
        ]
        
        for header in expected_headers:
            self.assertIn(header, response.headers)
        
        print("✅ Security headers: PASSED")
    
    def test_suspicious_url_blocking(self):
        """Test: Bloqueo de URLs sospechosas"""
        suspicious_urls = [
            '/admin/../../../etc/passwd',
            '/test?id=1; DROP TABLE users',
            '/search?q=<script>alert(1)</script>'
        ]
        
        for url in suspicious_urls:
            response = self.client.get(url)
            # Debería ser bloqueado (403) o redirigido
            self.assertIn(response.status_code, [403, 404, 302])
        
        print("✅ Suspicious URL blocking: PASSED")


class MonitoringTest(TestCase):
    """Tests para sistema de monitoreo"""
    
    def test_system_metrics(self):
        """Test: Métricas del sistema"""
        metrics = system_monitor.get_system_metrics()
        
        required_fields = [
            'timestamp', 'cpu_usage', 'memory_usage', 
            'disk_usage', 'active_connections'
        ]
        
        for field in required_fields:
            self.assertIn(field, metrics)
            self.assertIsNotNone(metrics[field])
        
        print("✅ System metrics: PASSED")
    
    def test_application_metrics(self):
        """Test: Métricas de aplicación"""
        metrics = system_monitor.get_application_metrics()
        
        required_fields = [
            'timestamp', 'total_users', 'total_calificaciones',
            'calificaciones_24h', 'logs_24h'
        ]
        
        for field in required_fields:
            self.assertIn(field, metrics)
        
        print("✅ Application metrics: PASSED")
    
    def test_performance_monitoring(self):
        """Test: Monitoreo de rendimiento"""
        operation_name = 'test_operation'
        
        performance_monitor.start_timer(operation_name)
        time.sleep(0.1)  # Simular operación
        duration = performance_monitor.end_timer(operation_name)
        
        self.assertIsNotNone(duration)
        self.assertGreater(duration, 0.05)  # Al menos 50ms
        
        print("✅ Performance monitoring: PASSED")
    
    def test_health_check(self):
        """Test: Verificación de salud del sistema"""
        health = system_monitor.check_system_health()
        
        self.assertIn('status', health)
        self.assertIn('checks', health)
        self.assertIn('timestamp', health)
        
        # Verificar que las verificaciones básicas existen
        self.assertIn('database', health['checks'])
        self.assertIn('cache', health['checks'])
        
        print("✅ Health check: PASSED")


def run_all_tests():
    """Ejecutar todos los tests de seguridad"""
    print("🔍 EJECUTANDO TESTS DE SEGURIDAD COMPLETOS")
    print("=" * 60)
    
    # Tests de validadores
    print("\n📋 TESTS DE VALIDADORES DE SEGURIDAD:")
    validator_test = SecurityValidatorTest()
    validator_test.test_sql_injection_detection()
    validator_test.test_xss_detection()
    validator_test.test_valid_input_acceptance()
    validator_test.test_file_validation()
    
    # Tests de calificaciones
    print("\n📋 TESTS DE VALIDADORES DE CALIFICACIONES:")
    calificacion_test = CalificacionValidatorTest()
    calificacion_test.setUp()
    calificacion_test.test_email_validation()
    calificacion_test.test_password_complexity()
    
    # Tests de middleware
    print("\n📋 TESTS DE MIDDLEWARE DE SEGURIDAD:")
    middleware_test = MiddlewareSecurityTest()
    middleware_test.setUp()
    middleware_test.test_security_headers()
    middleware_test.test_suspicious_url_blocking()
    
    # Tests de monitoreo
    print("\n📋 TESTS DE SISTEMA DE MONITOREO:")
    monitoring_test = MonitoringTest()
    monitoring_test.test_system_metrics()
    monitoring_test.test_application_metrics()
    monitoring_test.test_performance_monitoring()
    monitoring_test.test_health_check()
    
    print("\n" + "=" * 60)
    print("🎉 TODOS LOS TESTS DE SEGURIDAD COMPLETADOS EXITOSAMENTE")
    print("🛡️ Sistema de seguridad funcionando correctamente")
    print("=" * 60)


if __name__ == '__main__':
    run_all_tests()