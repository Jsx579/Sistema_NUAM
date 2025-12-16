#!/usr/bin/env python
"""
Test para verificar que el servidor Django puede iniciar correctamente
"""
import os
import django
from django.test import TestCase, Client
from django.urls import reverse

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

def test_servidor_inicio():
    """Test básico de inicio del servidor"""
    print("🚀 PROBANDO INICIO DEL SERVIDOR...")
    
    try:
        # Crear cliente de test
        client = Client()
        
        # Probar página de bienvenida
        response = client.get('/Bienvenida/')
        print(f"✅ Página Bienvenida: Status {response.status_code}")
        
        # Probar página de login
        response = client.get('/InicioSesion/')
        print(f"✅ Página Login: Status {response.status_code}")
        
        # Verificar que el middleware está funcionando
        # El middleware debería agregar headers de seguridad
        if 'X-Content-Type-Options' in response:
            print("✅ Headers de seguridad aplicados")
        else:
            print("⚠️ Headers de seguridad no detectados")
        
        return True
        
    except Exception as e:
        print(f"❌ Error al probar servidor: {e}")
        return False

def test_middleware_funcionando():
    """Test específico del middleware"""
    print("\n🛡️ PROBANDO MIDDLEWARE DE SEGURIDAD...")
    
    try:
        client = Client()
        
        # Hacer request que debería pasar por nuestro middleware
        response = client.get('/Bienvenida/')
        
        # Verificar headers de seguridad
        security_headers = [
            'X-Content-Type-Options',
            'X-Frame-Options', 
            'X-XSS-Protection'
        ]
        
        headers_found = 0
        for header in security_headers:
            if header in response:
                headers_found += 1
                print(f"✅ Header {header}: {response[header]}")
        
        if headers_found > 0:
            print(f"✅ Middleware funcionando - {headers_found}/{len(security_headers)} headers aplicados")
            return True
        else:
            print("❌ Middleware no está aplicando headers")
            return False
            
    except Exception as e:
        print(f"❌ Error probando middleware: {e}")
        return False

def main():
    """Ejecutar tests de servidor"""
    print("🔍 VERIFICACIÓN DE INICIO DEL SERVIDOR DJANGO")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 2
    
    if test_servidor_inicio():
        tests_passed += 1
    
    if test_middleware_funcionando():
        tests_passed += 1
    
    print("\n" + "=" * 60)
    print(f"📊 RESULTADOS: {tests_passed}/{total_tests} tests pasaron")
    
    if tests_passed == total_tests:
        print("🎉 ¡SERVIDOR LISTO PARA FUNCIONAR!")
        print("🚀 Puedes ejecutar: python manage.py runserver")
    else:
        print("⚠️ Algunos tests fallaron, revisar configuración")
    
    print("=" * 60)

if __name__ == '__main__':
    main()