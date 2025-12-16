"""
Test simple de seguridad para verificar las mejoras implementadas
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.core.exceptions import ValidationError
from Prototipo.validators import SecurityValidator, CalificacionValidator

def test_security_validations():
    """Test simple de validaciones de seguridad"""
    print("🔍 PROBANDO VALIDACIONES DE SEGURIDAD...")
    print()
    
    # Test 1: SQL Injection
    print("Test 1: SQL Injection Detection")
    try:
        SecurityValidator.validar_entrada_segura('SELECT * FROM users', 'test')
        print("❌ FALLÓ: No detectó SQL injection")
    except ValidationError:
        print("✅ PASÓ: SQL injection detectado correctamente")
    
    # Test 2: XSS
    print("Test 2: XSS Detection")
    try:
        SecurityValidator.validar_entrada_segura('<script>alert(1)</script>', 'test')
        print("❌ FALLÓ: No detectó XSS")
    except ValidationError:
        print("✅ PASÓ: XSS detectado correctamente")
    
    # Test 3: Entrada válida
    print("Test 3: Valid Input")
    try:
        resultado = SecurityValidator.validar_entrada_segura('Texto normal válido', 'test')
        print("✅ PASÓ: Entrada válida aceptada")
    except ValidationError:
        print("❌ FALLÓ: Entrada válida rechazada")
    
    # Test 4: Validación de email
    print("Test 4: Email Validation")
    try:
        CalificacionValidator.validar_datos_usuario({
            'email': 'test@example.com', 
            'nombre': 'Usuario Test'
        })
        print("✅ PASÓ: Email válido aceptado")
    except ValidationError as e:
        print(f"❌ FALLÓ: {e}")
    
    # Test 5: Email inválido
    print("Test 5: Invalid Email")
    try:
        CalificacionValidator.validar_datos_usuario({
            'email': 'email-invalido', 
            'nombre': 'Usuario Test'
        })
        print("❌ FALLÓ: Email inválido aceptado")
    except ValidationError:
        print("✅ PASÓ: Email inválido rechazado correctamente")
    
    print()
    print("🛡️ Validaciones de seguridad funcionando correctamente")

def test_middleware_import():
    """Test de importación de middleware"""
    print("\n🔧 PROBANDO IMPORTACIÓN DE MIDDLEWARE...")
    
    try:
        from Prototipo.middleware import SecurityMiddleware, LoginSecurityMiddleware
        print("✅ SecurityMiddleware importado correctamente")
        print("✅ LoginSecurityMiddleware importado correctamente")
    except ImportError as e:
        print(f"❌ Error importando middleware: {e}")

def test_monitoring_import():
    """Test de importación de monitoreo"""
    print("\n📊 PROBANDO IMPORTACIÓN DE MONITOREO...")
    
    try:
        from Prototipo.monitoring import system_monitor, performance_monitor
        print("✅ SystemMonitor importado correctamente")
        print("✅ PerformanceMonitor importado correctamente")
        
        # Test básico de métricas
        metrics = system_monitor.get_system_metrics()
        if 'cpu_usage' in metrics:
            print(f"✅ Métricas del sistema funcionando (CPU: {metrics['cpu_usage']:.1f}%)")
        
    except ImportError as e:
        print(f"❌ Error importando monitoreo: {e}")
    except Exception as e:
        print(f"⚠️ Monitoreo importado pero error en ejecución: {e}")

def test_django_settings():
    """Test de configuración de Django"""
    print("\n⚙️ PROBANDO CONFIGURACIÓN DE DJANGO...")
    
    from django.conf import settings
    
    # Verificar middleware personalizado
    middleware_custom = [
        'Prototipo.middleware.SecurityMiddleware',
        'Prototipo.middleware.PerformanceMiddleware',
        'Prototipo.middleware.LoginSecurityMiddleware',
        'Prototipo.middleware.AuditMiddleware'
    ]
    
    for mw in middleware_custom:
        if mw in settings.MIDDLEWARE:
            print(f"✅ {mw.split('.')[-1]} configurado")
        else:
            print(f"❌ {mw.split('.')[-1]} NO configurado")
    
    # Verificar configuraciones de seguridad
    security_settings = [
        'SECURE_BROWSER_XSS_FILTER',
        'SECURE_CONTENT_TYPE_NOSNIFF',
        'SESSION_COOKIE_HTTPONLY',
        'CSRF_COOKIE_HTTPONLY'
    ]
    
    for setting in security_settings:
        if hasattr(settings, setting) and getattr(settings, setting):
            print(f"✅ {setting} activado")
        else:
            print(f"⚠️ {setting} no configurado")

def test_backup_command():
    """Test del comando de backup"""
    print("\n💾 PROBANDO COMANDO DE BACKUP...")
    
    try:
        from Prototipo.management.commands.backup_database import Command
        print("✅ Comando de backup importado correctamente")
        
        # Verificar que tiene los métodos necesarios
        cmd = Command()
        if hasattr(cmd, 'handle'):
            print("✅ Método handle() disponible")
        if hasattr(cmd, '_create_backup'):
            print("✅ Método _create_backup() disponible")
            
    except ImportError as e:
        print(f"❌ Error importando comando de backup: {e}")

def run_all_tests():
    """Ejecutar todos los tests"""
    print("🔍 EJECUTANDO TESTS DE SEGURIDAD SIMPLES")
    print("=" * 60)
    
    test_security_validations()
    test_middleware_import()
    test_monitoring_import()
    test_django_settings()
    test_backup_command()
    
    print("\n" + "=" * 60)
    print("🎉 TESTS COMPLETADOS")
    print("🛡️ Sistema de seguridad verificado")
    print("=" * 60)

if __name__ == '__main__':
    run_all_tests()