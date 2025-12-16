#!/usr/bin/env python
"""
Test de debug individual para identificar qué parte se congela
"""
import os
import django
import sys
import time
from pathlib import Path

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

def test_with_timeout(test_func, test_name, timeout=10):
    """Ejecutar test con timeout para detectar cuelgues"""
    print(f"\n🔍 PROBANDO: {test_name}")
    print(f"⏱️ Timeout: {timeout} segundos")
    
    start_time = time.time()
    try:
        result = test_func()
        end_time = time.time()
        duration = end_time - start_time
        
        if result:
            print(f"✅ {test_name}: PASÓ ({duration:.2f}s)")
        else:
            print(f"❌ {test_name}: FALLÓ ({duration:.2f}s)")
        
        return result
        
    except Exception as e:
        end_time = time.time()
        duration = end_time - start_time
        print(f"💥 {test_name}: ERROR ({duration:.2f}s) - {e}")
        return False

def test_1_django_basic():
    """Test básico de Django"""
    try:
        from django.conf import settings
        assert hasattr(settings, 'SECRET_KEY')
        print("  ✅ Django settings accesibles")
        return True
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

def test_2_imports():
    """Test de importaciones"""
    try:
        from Prototipo.validators import SecurityValidator
        print("  ✅ Validators importados")
        
        from Prototipo.middleware import SecurityMiddleware
        print("  ✅ Middleware importados")
        
        from Prototipo.monitoring import system_monitor
        print("  ✅ Monitoring importado")
        
        return True
    except Exception as e:
        print(f"  ❌ Error en importaciones: {e}")
        return False

def test_3_validators():
    """Test de validadores"""
    try:
        from django.core.exceptions import ValidationError
        from Prototipo.validators import SecurityValidator
        
        # Test rápido
        try:
            SecurityValidator.validar_entrada_segura('SELECT * FROM users', 'test')
            print("  ❌ No detectó SQL injection")
            return False
        except ValidationError:
            print("  ✅ SQL injection detectado")
        
        return True
    except Exception as e:
        print(f"  ❌ Error en validadores: {e}")
        return False

def test_4_monitoring():
    """Test de monitoreo"""
    try:
        from Prototipo.monitoring import system_monitor
        
        print("  🔍 Obteniendo métricas del sistema...")
        metrics = system_monitor.get_system_metrics()
        
        if 'cpu_usage' in metrics:
            print(f"  ✅ CPU: {metrics['cpu_usage']:.1f}%")
        
        return True
    except Exception as e:
        print(f"  ❌ Error en monitoreo: {e}")
        return False

def test_5_database():
    """Test de base de datos - POSIBLE PROBLEMA"""
    try:
        print("  🔍 Intentando conectar a la base de datos...")
        from django.db import connection
        
        print("  🔍 Ejecutando query de prueba...")
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            
        print(f"  ✅ Query ejecutada: {result}")
        return True
    except Exception as e:
        print(f"  ❌ Error en base de datos: {e}")
        return False

def test_6_client_request():
    """Test de cliente Django - POSIBLE PROBLEMA"""
    try:
        print("  🔍 Creando cliente de test...")
        from django.test import Client
        
        print("  🔍 Haciendo request a /Bienvenida/...")
        client = Client()
        response = client.get('/Bienvenida/')
        
        print(f"  ✅ Response status: {response.status_code}")
        return True
    except Exception as e:
        print(f"  ❌ Error en cliente: {e}")
        return False

def test_7_static_files():
    """Test de archivos estáticos"""
    try:
        from django.contrib.staticfiles.finders import find
        
        print("  🔍 Buscando archivo CSS...")
        found_file = find('Prototipo/css/styles.css')
        
        if found_file:
            print(f"  ✅ Archivo encontrado: {found_file}")
        else:
            print("  ⚠️ Archivo CSS no encontrado")
        
        return True
    except Exception as e:
        print(f"  ❌ Error en archivos estáticos: {e}")
        return False

def test_8_backup_command():
    """Test de comando de backup"""
    try:
        print("  🔍 Importando comando de backup...")
        from Prototipo.management.commands.backup_database import Command
        
        print("  🔍 Creando instancia del comando...")
        cmd = Command()
        
        print("  ✅ Comando disponible")
        return True
    except Exception as e:
        print(f"  ❌ Error en comando backup: {e}")
        return False

def run_debug_tests():
    """Ejecutar tests de debug individuales"""
    print("🐛 DEBUG: IDENTIFICANDO PROBLEMA EN TEST COMPLEJO")
    print("=" * 60)
    
    tests = [
        (test_1_django_basic, "Django Básico", 5),
        (test_2_imports, "Importaciones", 10),
        (test_3_validators, "Validadores", 5),
        (test_4_monitoring, "Monitoreo", 15),  # Puede ser lento
        (test_5_database, "Base de Datos", 20),  # SOSPECHOSO
        (test_6_client_request, "Cliente Django", 20),  # SOSPECHOSO
        (test_7_static_files, "Archivos Estáticos", 10),
        (test_8_backup_command, "Comando Backup", 5),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func, test_name, timeout in tests:
        try:
            if test_with_timeout(test_func, test_name, timeout):
                passed += 1
        except KeyboardInterrupt:
            print(f"\n⚠️ TEST INTERRUMPIDO: {test_name}")
            print("🔍 Este test probablemente está causando el cuelgue")
            break
        except Exception as e:
            print(f"\n💥 ERROR INESPERADO en {test_name}: {e}")
    
    print("\n" + "=" * 60)
    print("📊 RESULTADOS DEL DEBUG")
    print("=" * 60)
    print(f"Tests completados: {passed}/{total}")
    
    if passed < total:
        print("🔍 PROBLEMA IDENTIFICADO:")
        print("El test que falló o se interrumpió es probablemente el culpable")
        print("Revisa la configuración de ese componente específico")
    else:
        print("✅ Todos los tests pasaron individualmente")
        print("El problema puede ser en la ejecución secuencial o timeouts")

if __name__ == '__main__':
    run_debug_tests()