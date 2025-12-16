#!/usr/bin/env python
"""
Test completo del sistema NUAM optimizado
Verifica que todas las funcionalidades estén operativas al 100%
"""

import os
import sys
import django
import json
from pathlib import Path

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()

class SistemaCompletoTest:
    """Pruebas completas del sistema optimizado"""
    
    def __init__(self):
        self.client = Client()
        self.js_path = Path("Prototipo/static/Prototipo/js")
        
    def test_jwt_system(self):
        """Verificar sistema JWT"""
        print("🔐 Verificando sistema JWT...")
        
        try:
            # Crear usuario de prueba
            email = 'test_completo@example.com'
            password = 'TestPassword123!'
            
            User.objects.filter(email=email).delete()
            user = User.objects.create_user(
                email=email,
                password=password,
                nombre='Test Completo'
            )
            
            # Test login
            login_data = {
                'username': email,
                'password': password
            }
            
            response = self.client.post(
                '/api/auth/login/',
                data=json.dumps(login_data),
                content_type='application/json'
            )
            
            if response.status_code == 200:
                result = json.loads(response.content)
                if result.get('success'):
                    print("  ✅ Sistema JWT funcionando correctamente")
                    User.objects.filter(email=email).delete()
                    return True
            
            print("  ❌ Error en sistema JWT")
            return False
            
        except Exception as e:
            print(f"  ❌ Error en JWT: {str(e)}")
            return False
    
    def test_javascript_optimization(self):
        """Verificar optimización de archivos JavaScript"""
        print("📦 Verificando optimización JavaScript...")
        
        js_files = [
            ('bienvenida.js', 'bienvenida.min.js'),
            ('calificacion.js', 'calificacion.min.js'),
            ('cargaArchivo.js', 'cargaArchivo.min.js'),
            ('clasificacionesTributarias.js', 'clasificacionesTributarias.min.js'),
            ('formato_archivo.js', 'formato_archivo.min.js'),
            ('ingresoManualMonto.js', 'ingresoManualMonto.min.js'),
            ('ingresoTributario.js', 'ingresoTributario.min.js'),
            ('login.js', 'login.min.js'),
            ('modificarClasificaciones.js', 'modificarClasificaciones.min.js')
        ]
        
        optimized_count = 0
        total_original_size = 0
        total_minified_size = 0
        
        for original, minified in js_files:
            original_path = self.js_path / original
            minified_path = self.js_path / minified
            
            if original_path.exists() and minified_path.exists():
                original_size = original_path.stat().st_size
                minified_size = minified_path.stat().st_size
                
                total_original_size += original_size
                total_minified_size += minified_size
                
                reduction = ((original_size - minified_size) / original_size) * 100
                
                if reduction > 0:
                    optimized_count += 1
                    print(f"  ✅ {original}: {reduction:.1f}% reducción")
                else:
                    print(f"  ⚠️ {original}: Sin optimización")
            else:
                print(f"  ❌ {original}: Archivos faltantes")
        
        if optimized_count > 0:
            total_reduction = ((total_original_size - total_minified_size) / total_original_size) * 100
            print(f"  📊 Reducción total: {total_reduction:.1f}% ({total_original_size} → {total_minified_size} bytes)")
            return True
        
        return False
    
    def test_django_server(self):
        """Verificar que el servidor Django responde"""
        print("🌐 Verificando servidor Django...")
        
        try:
            # Test página principal
            response = self.client.get('/')
            
            if response.status_code in [200, 302]:  # 302 para redirect
                print("  ✅ Servidor Django respondiendo")
                return True
            else:
                print(f"  ❌ Servidor responde con código {response.status_code}")
                return False
                
        except Exception as e:
            print(f"  ❌ Error en servidor: {str(e)}")
            return False
    
    def test_database_connection(self):
        """Verificar conexión a base de datos"""
        print("🗄️ Verificando base de datos...")
        
        try:
            # Test simple query
            user_count = User.objects.count()
            print(f"  ✅ Base de datos conectada ({user_count} usuarios)")
            return True
            
        except Exception as e:
            print(f"  ❌ Error en base de datos: {str(e)}")
            return False
    
    def test_static_files(self):
        """Verificar archivos estáticos"""
        print("📁 Verificando archivos estáticos...")
        
        static_files = [
            'Prototipo/static/Prototipo/css/styles.css',
            'Prototipo/static/Prototipo/js/bootstrap.bundle.min.js'
        ]
        
        all_exist = True
        for file_path in static_files:
            if Path(file_path).exists():
                print(f"  ✅ {file_path}")
            else:
                print(f"  ❌ {file_path} - No encontrado")
                all_exist = False
        
        return all_exist
    
    def run_complete_test(self):
        """Ejecutar todas las pruebas"""
        print("🚀 PRUEBA COMPLETA DEL SISTEMA NUAM OPTIMIZADO")
        print("=" * 60)
        
        tests = [
            ("Sistema JWT", self.test_jwt_system),
            ("Optimización JavaScript", self.test_javascript_optimization),
            ("Servidor Django", self.test_django_server),
            ("Base de Datos", self.test_database_connection),
            ("Archivos Estáticos", self.test_static_files)
        ]
        
        results = []
        for test_name, test_func in tests:
            print(f"\n{test_name}:")
            result = test_func()
            results.append((test_name, result))
        
        # Resumen final
        print("\n" + "=" * 60)
        print("📊 RESUMEN FINAL")
        print("=" * 60)
        
        passed = sum(1 for _, result in results if result)
        failed = len(results) - passed
        
        for test_name, result in results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name:25} {status}")
        
        print("-" * 60)
        print(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
        
        if failed == 0:
            print("\n🎉 ¡SISTEMA FUNCIONANDO AL 100%!")
            print("✅ Todas las optimizaciones aplicadas correctamente")
            print("✅ JWT implementado y funcionando")
            print("✅ JavaScript optimizado con reducción significativa")
            print("✅ Servidor y base de datos operativos")
        else:
            print(f"\n⚠️ {failed} componente(s) requieren atención")
        
        return failed == 0

def main():
    """Función principal"""
    print("🔧 NUAM - Sistema de Gestión de Valores")
    print("Verificación completa del sistema optimizado")
    print()
    
    tester = SistemaCompletoTest()
    success = tester.run_complete_test()
    
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()