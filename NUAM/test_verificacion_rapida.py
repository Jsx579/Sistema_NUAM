#!/usr/bin/env python
"""
Test rápido de verificación del sistema de seguridad
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

def test_imports():
    """Test de importaciones básicas"""
    print("🔍 VERIFICANDO IMPORTACIONES...")
    
    try:
        from Prototipo.validators import SecurityValidator, CalificacionValidator
        print("✅ Validadores importados correctamente")
    except ImportError as e:
        print(f"❌ Error importando validadores: {e}")
        return False
    
    try:
        from Prototipo.middleware import SecurityMiddleware, LoginSecurityMiddleware
        print("✅ Middleware importado correctamente")
    except ImportError as e:
        print(f"❌ Error importando middleware: {e}")
        return False
    
    try:
        from Prototipo.monitoring import system_monitor
        print("✅ Monitoreo importado correctamente")
    except ImportError as e:
        print(f"❌ Error importando monitoreo: {e}")
        return False
    
    return True

def test_security_validations():
    """Test básico de validaciones"""
    print("\n🛡️ PROBANDO VALIDACIONES DE SEGURIDAD...")
    
    from django.core.exceptions import ValidationError
    from Prototipo.validators import SecurityValidator
    
    # Test SQL Injection
    try:
        SecurityValidator.validar_entrada_segura('SELECT * FROM users', 'test')
        print("❌ No detectó SQL injection")
        return False
    except ValidationError:
        print("✅ SQL injection detectado correctamente")
    
    # Test XSS
    try:
        SecurityValidator.validar_entrada_segura('<script>alert(1)</script>', 'test')
        print("❌ No detectó XSS")
        return False
    except ValidationError:
        print("✅ XSS detectado correctamente")
    
    # Test entrada válida
    try:
        resultado = SecurityValidator.validar_entrada_segura('Texto válido', 'test')
        print("✅ Entrada válida procesada correctamente")
    except ValidationError:
        print("❌ Entrada válida rechazada incorrectamente")
        return False
    
    return True

def test_monitoring():
    """Test básico de monitoreo"""
    print("\n📊 PROBANDO MONITOREO...")
    
    try:
        from Prototipo.monitoring import system_monitor
        metrics = system_monitor.get_system_metrics()
        
        if 'cpu_usage' in metrics:
            print(f"✅ Métricas funcionando - CPU: {metrics['cpu_usage']:.1f}%")
            return True
        else:
            print("❌ Métricas no contienen CPU usage")
            return False
    except Exception as e:
        print(f"❌ Error en monitoreo: {e}")
        return False

def test_django_settings():
    """Test de configuración Django"""
    print("\n⚙️ VERIFICANDO CONFIGURACIÓN DJANGO...")
    
    from django.conf import settings
    
    # Verificar middleware personalizado
    middleware_custom = [
        'Prototipo.middleware.SecurityMiddleware',
        'Prototipo.middleware.PerformanceMiddleware',
        'Prototipo.middleware.LoginSecurityMiddleware',
        'Prototipo.middleware.AuditMiddleware'
    ]
    
    all_configured = True
    for mw in middleware_custom:
        if mw in settings.MIDDLEWARE:
            print(f"✅ {mw.split('.')[-1]} configurado")
        else:
            print(f"❌ {mw.split('.')[-1]} NO configurado")
            all_configured = False
    
    return all_configured

def main():
    """Ejecutar todos los tests"""
    print("🚀 VERIFICACIÓN RÁPIDA DEL SISTEMA DE SEGURIDAD")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 4
    
    if test_imports():
        tests_passed += 1
    
    if test_security_validations():
        tests_passed += 1
    
    if test_monitoring():
        tests_passed += 1
    
    if test_django_settings():
        tests_passed += 1
    
    print("\n" + "=" * 60)
    print(f"📊 RESULTADOS: {tests_passed}/{total_tests} tests pasaron")
    
    if tests_passed == total_tests:
        print("🎉 ¡TODOS LOS TESTS PASARON!")
        print("🛡️ Sistema de seguridad funcionando correctamente")
    else:
        print("⚠️ Algunos tests fallaron, revisar configuración")
    
    print("=" * 60)

if __name__ == '__main__':
    main()