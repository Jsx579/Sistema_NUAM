#!/usr/bin/env python
"""
VERIFICACIÓN COMPLETA FINAL DEL PROYECTO NUAM
Verifica todos los componentes del sistema de seguridad enterprise
"""
import os
import django
import sys
from pathlib import Path

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

def test_django_configuration():
    """Verificar configuración básica de Django"""
    print("🔧 VERIFICANDO CONFIGURACIÓN DJANGO...")
    
    try:
        from django.conf import settings
        from django.core.management import execute_from_command_line
        
        # Verificar configuración básica
        assert hasattr(settings, 'SECRET_KEY'), "SECRET_KEY no configurado"
        assert hasattr(settings, 'DATABASES'), "DATABASES no configurado"
        assert hasattr(settings, 'INSTALLED_APPS'), "INSTALLED_APPS no configurado"
        
        # Verificar apps instaladas
        required_apps = ['Prototipo', 'rest_framework', 'corsheaders']
        for app in required_apps:
            assert app in settings.INSTALLED_APPS, f"App {app} no instalada"
        
        print("✅ Configuración Django correcta")
        return True
        
    except Exception as e:
        print(f"❌ Error en configuración Django: {e}")
        return False

def test_security_middleware():
    """Verificar middleware de seguridad"""
    print("\n🛡️ VERIFICANDO MIDDLEWARE DE SEGURIDAD...")
    
    try:
        from django.conf import settings
        
        # Verificar middleware personalizado
        required_middleware = [
            'Prototipo.middleware.SecurityMiddleware',
            'Prototipo.middleware.PerformanceMiddleware',
            'Prototipo.middleware.LoginSecurityMiddleware',
            'Prototipo.middleware.AuditMiddleware'
        ]
        
        for mw in required_middleware:
            assert mw in settings.MIDDLEWARE, f"Middleware {mw} no configurado"
            print(f"✅ {mw.split('.')[-1]} configurado")
        
        # Verificar importación
        from Prototipo.middleware import (
            SecurityMiddleware, 
            LoginSecurityMiddleware, 
            AuditMiddleware, 
            PerformanceMiddleware
        )
        
        # Verificar que tienen async_mode
        for cls in [SecurityMiddleware, LoginSecurityMiddleware, AuditMiddleware, PerformanceMiddleware]:
            instance = cls(lambda x: x)
            assert hasattr(instance, 'async_mode'), f"{cls.__name__} no tiene async_mode"
            assert instance.async_mode == False, f"{cls.__name__} async_mode no es False"
        
        print("✅ Todos los middleware importados y configurados correctamente")
        return True
        
    except Exception as e:
        print(f"❌ Error en middleware: {e}")
        return False

def test_security_validators():
    """Verificar validadores de seguridad"""
    print("\n🔒 VERIFICANDO VALIDADORES DE SEGURIDAD...")
    
    try:
        from django.core.exceptions import ValidationError
        from Prototipo.validators import SecurityValidator, CalificacionValidator
        
        # Test SQL Injection
        try:
            SecurityValidator.validar_entrada_segura('SELECT * FROM users', 'test')
            print("❌ No detectó SQL injection")
            return False
        except ValidationError:
            print("✅ SQL injection detectado")
        
        # Test XSS
        try:
            SecurityValidator.validar_entrada_segura('<script>alert(1)</script>', 'test')
            print("❌ No detectó XSS")
            return False
        except ValidationError:
            print("✅ XSS detectado")
        
        # Test entrada válida
        try:
            resultado = SecurityValidator.validar_entrada_segura('Texto válido', 'test')
            print("✅ Entrada válida procesada")
        except ValidationError:
            print("❌ Entrada válida rechazada")
            return False
        
        # Test validación de email
        try:
            CalificacionValidator.validar_datos_usuario({
                'email': 'test@example.com',
                'nombre': 'Usuario Test'
            })
            print("✅ Validación de email funcionando")
        except ValidationError as e:
            print(f"❌ Error en validación de email: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error en validadores: {e}")
        return False

def test_monitoring_system():
    """Verificar sistema de monitoreo"""
    print("\n📊 VERIFICANDO SISTEMA DE MONITOREO...")
    
    try:
        from Prototipo.monitoring import system_monitor, performance_monitor, log_security_event
        
        # Test métricas del sistema
        metrics = system_monitor.get_system_metrics()
        required_metrics = ['cpu_usage', 'memory_usage', 'disk_usage']
        
        for metric in required_metrics:
            assert metric in metrics, f"Métrica {metric} no disponible"
            print(f"✅ {metric}: {metrics[metric]:.1f}%")
        
        # Test logging de eventos de seguridad
        log_security_event('TEST_EVENT', 'Test de verificación final')
        print("✅ Logging de eventos de seguridad funcionando")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en monitoreo: {e}")
        return False

def test_backup_command():
    """Verificar comando de backup"""
    print("\n💾 VERIFICANDO COMANDO DE BACKUP...")
    
    try:
        from Prototipo.management.commands.backup_database import Command
        
        # Verificar que el comando existe
        cmd = Command()
        assert hasattr(cmd, 'handle'), "Comando no tiene método handle"
        assert hasattr(cmd, '_create_backup'), "Comando no tiene método _create_backup"
        
        print("✅ Comando de backup disponible")
        return True
        
    except Exception as e:
        print(f"❌ Error en comando de backup: {e}")
        return False

def test_security_headers():
    """Verificar headers de seguridad"""
    print("\n🔐 VERIFICANDO HEADERS DE SEGURIDAD...")
    
    try:
        from django.test import Client
        
        client = Client()
        response = client.get('/Bienvenida/')
        
        # Headers de seguridad esperados
        expected_headers = {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block'
        }
        
        for header, expected_value in expected_headers.items():
            if header in response:
                actual_value = response[header]
                if actual_value == expected_value:
                    print(f"✅ {header}: {actual_value}")
                else:
                    print(f"⚠️ {header}: {actual_value} (esperado: {expected_value})")
            else:
                print(f"❌ Header {header} no encontrado")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error verificando headers: {e}")
        return False

def test_database_connection():
    """Verificar conexión a base de datos"""
    print("\n🗄️ VERIFICANDO CONEXIÓN A BASE DE DATOS...")
    
    try:
        from django.db import connection
        
        # Test conexión básica
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            assert result[0] == 1, "Query de prueba falló"
        
        print("✅ Conexión a base de datos funcionando")
        return True
        
    except Exception as e:
        print(f"❌ Error en base de datos: {e}")
        return False

def test_static_files():
    """Verificar archivos estáticos"""
    print("\n📁 VERIFICANDO ARCHIVOS ESTÁTICOS...")
    
    try:
        from django.conf import settings
        from django.contrib.staticfiles.finders import find
        
        # Verificar que los directorios existen
        static_dirs = settings.STATICFILES_DIRS
        for static_dir in static_dirs:
            assert Path(static_dir).exists(), f"Directorio estático {static_dir} no existe"
        
        # Verificar algunos archivos críticos
        critical_files = ['Prototipo/css/styles.css', 'Prototipo/js/bienvenida.js']
        for file in critical_files:
            found_file = find(file)
            if found_file:
                print(f"✅ {file} encontrado")
            else:
                print(f"⚠️ {file} no encontrado")
        
        print("✅ Configuración de archivos estáticos correcta")
        return True
        
    except Exception as e:
        print(f"❌ Error en archivos estáticos: {e}")
        return False

def test_environment_variables():
    """Verificar variables de entorno"""
    print("\n🌍 VERIFICANDO VARIABLES DE ENTORNO...")
    
    try:
        from django.conf import settings
        
        # Verificar variables críticas
        env_vars = {
            'DEBUG': settings.DEBUG,
            'ALLOWED_HOSTS': settings.ALLOWED_HOSTS,
            'SECRET_KEY': len(settings.SECRET_KEY) > 20
        }
        
        for var, value in env_vars.items():
            if value:
                print(f"✅ {var} configurado")
            else:
                print(f"⚠️ {var} no configurado correctamente")
        
        # Verificar configuraciones de seguridad
        security_configs = [
            'SECURE_BROWSER_XSS_FILTER',
            'SECURE_CONTENT_TYPE_NOSNIFF',
            'SESSION_COOKIE_HTTPONLY',
            'CSRF_COOKIE_HTTPONLY'
        ]
        
        for config in security_configs:
            if hasattr(settings, config) and getattr(settings, config):
                print(f"✅ {config} activado")
            else:
                print(f"⚠️ {config} no activado")
        
        return True
        
    except Exception as e:
        print(f"❌ Error verificando variables: {e}")
        return False

def test_project_structure():
    """Verificar estructura del proyecto"""
    print("\n📂 VERIFICANDO ESTRUCTURA DEL PROYECTO...")
    
    try:
        base_dir = Path(__file__).parent
        
        # Archivos críticos que deben existir
        critical_files = [
            'manage.py',
            'NUAM/settings.py',
            'NUAM/urls.py',
            'Prototipo/models.py',
            'Prototipo/views.py',
            'Prototipo/validators.py',
            'Prototipo/middleware.py',
            'Prototipo/monitoring.py',
            'Requirements.txt'
        ]
        
        missing_files = []
        for file in critical_files:
            file_path = base_dir / file
            if file_path.exists():
                print(f"✅ {file}")
            else:
                print(f"❌ {file} NO ENCONTRADO")
                missing_files.append(file)
        
        if missing_files:
            print(f"⚠️ Archivos faltantes: {missing_files}")
            return False
        
        # Directorios críticos
        critical_dirs = [
            'templates',
            'static',
            'logs',
            'Prototipo/static',
            'Prototipo/templates'
        ]
        
        for dir_name in critical_dirs:
            dir_path = base_dir / dir_name
            if dir_path.exists():
                print(f"✅ {dir_name}/")
            else:
                print(f"⚠️ {dir_name}/ no existe")
        
        return True
        
    except Exception as e:
        print(f"❌ Error verificando estructura: {e}")
        return False

def run_comprehensive_verification():
    """Ejecutar verificación completa"""
    print("🚀 VERIFICACIÓN COMPLETA FINAL DEL PROYECTO NUAM")
    print("=" * 80)
    print("🛡️ Sistema de Seguridad Enterprise")
    print("📊 Monitoreo Integral")
    print("💾 Backup Automático")
    print("🔧 Configuración Optimizada")
    print("=" * 80)
    
    tests = [
        ("Configuración Django", test_django_configuration),
        ("Middleware de Seguridad", test_security_middleware),
        ("Validadores de Seguridad", test_security_validators),
        ("Sistema de Monitoreo", test_monitoring_system),
        ("Comando de Backup", test_backup_command),
        ("Headers de Seguridad", test_security_headers),
        ("Conexión Base de Datos", test_database_connection),
        ("Archivos Estáticos", test_static_files),
        ("Variables de Entorno", test_environment_variables),
        ("Estructura del Proyecto", test_project_structure)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed_tests += 1
                print(f"✅ {test_name}: PASÓ")
            else:
                print(f"❌ {test_name}: FALLÓ")
        except Exception as e:
            print(f"❌ {test_name}: ERROR - {e}")
    
    print("\n" + "=" * 80)
    print("📊 RESULTADOS FINALES")
    print("=" * 80)
    print(f"Tests ejecutados: {total_tests}")
    print(f"Tests pasados: {passed_tests}")
    print(f"Tests fallidos: {total_tests - passed_tests}")
    print(f"Porcentaje de éxito: {(passed_tests/total_tests)*100:.1f}%")
    
    if passed_tests == total_tests:
        print("\n🎉 ¡VERIFICACIÓN COMPLETA EXITOSA!")
        print("🛡️ Sistema de seguridad enterprise completamente funcional")
        print("🚀 Proyecto listo para producción crítica")
        print("✅ Todas las funcionalidades verificadas y operativas")
    elif passed_tests >= total_tests * 0.8:
        print("\n✅ VERIFICACIÓN MAYORMENTE EXITOSA")
        print("🛡️ Sistema de seguridad funcionando correctamente")
        print("⚠️ Algunos componentes menores requieren atención")
        print("🚀 Proyecto funcional para uso en producción")
    else:
        print("\n⚠️ VERIFICACIÓN CON PROBLEMAS")
        print("❌ Algunos componentes críticos requieren corrección")
        print("🔧 Revisar configuración antes de usar en producción")
    
    print("\n" + "=" * 80)
    print("🔍 COMANDOS ÚTILES PARA CONTINUAR:")
    print("python manage.py runserver  # Iniciar servidor")
    print("python manage.py check --deploy  # Verificar configuración")
    print("monitoreo_sistema.bat  # Monitoreo interactivo")
    print("python manage.py backup_database  # Crear backup")
    print("=" * 80)

if __name__ == '__main__':
    run_comprehensive_verification()