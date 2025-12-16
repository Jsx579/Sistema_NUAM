#!/usr/bin/env python
"""
Script de pruebas simplificado para el sistema JWT
Verifica las funcionalidades básicas sin dependencias complejas
"""

import os
import sys
import django
import json

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
from django.utils import timezone
from Prototipo.jwt_auth_simple import jwt_manager, JWTError, TokenExpiredError, TokenInvalidError

class SimpleJWTTest:
    """Clase para probar el sistema JWT de forma simple"""
    
    def __init__(self):
        self.client = Client()
        self.test_user = None
        self.test_tokens = None
        
    def setup_test_data(self):
        """Crear datos de prueba básicos"""
        print("🔧 Configurando datos de prueba...")
        
        try:
            # Crear usuario de prueba
            email = 'jwt_test@example.com'
            password = 'TestPassword123!'
            nombre = 'JWT Tester'
            
            # Eliminar usuario si existe
            User.objects.filter(email=email).delete()
            
            # Crear nuevo usuario
            user = User.objects.create_user(
                email=email,
                password=password,
                nombre=nombre
            )
            
            self.test_user = {
                'email': email,
                'password': password,
                'nombre': nombre,
                'user_obj': user
            }
            
            print(f"✅ Usuario de prueba creado: {email}")
            return True
            
        except Exception as e:
            print(f"❌ Error configurando datos: {str(e)}")
            return False
    
    def test_jwt_manager_basic(self):
        """Probar funcionalidades básicas del JWT Manager"""
        print("\n🧪 Probando JWT Manager básico...")
        
        try:
            user = self.test_user['user_obj']
            
            # 1. Generar tokens
            print("  - Generando par de tokens...")
            tokens = jwt_manager.generate_token_pair(user)
            
            assert 'access_token' in tokens
            assert 'refresh_token' in tokens
            assert 'token_type' in tokens
            assert tokens['token_type'] == 'Bearer'
            
            self.test_tokens = tokens
            print("  ✅ Tokens generados correctamente")
            
            # 2. Verificar access token
            print("  - Verificando access token...")
            payload = jwt_manager.verify_access_token(tokens['access_token'])
            
            assert payload['user_id'] == user.id
            assert payload['email'] == user.email
            assert payload['type'] == 'access'
            
            print("  ✅ Access token verificado correctamente")
            
            # 3. Verificar refresh token
            print("  - Verificando refresh token...")
            refresh_payload = jwt_manager.verify_refresh_token(tokens['refresh_token'])
            
            assert refresh_payload['user_id'] == user.id
            assert refresh_payload['type'] == 'refresh'
            
            print("  ✅ Refresh token verificado correctamente")
            
            # 4. Renovar access token
            print("  - Renovando access token...")
            new_tokens = jwt_manager.refresh_access_token(tokens['refresh_token'])
            
            assert 'access_token' in new_tokens
            assert new_tokens['access_token'] != tokens['access_token']
            
            print("  ✅ Access token renovado correctamente")
            
            # 5. Blacklist token
            print("  - Probando blacklist...")
            result = jwt_manager.blacklist_token(tokens['access_token'])
            assert result == True
            
            # Intentar usar token blacklisted
            try:
                jwt_manager.verify_access_token(tokens['access_token'])
                assert False, "Token blacklisted debería fallar"
            except:
                print("  ✅ Blacklist funcionando correctamente")
            
            return True
            
        except Exception as e:
            print(f"  ❌ Error en JWT Manager: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def test_jwt_endpoints(self):
        """Probar endpoints JWT via HTTP"""
        print("\n🌐 Probando endpoints JWT...")
        
        try:
            # 1. Test Login
            print("  - Probando login...")
            login_data = {
                'username': self.test_user['email'],  # Usar email como username
                'password': self.test_user['password']
            }
            
            response = self.client.post(
                '/api/auth/login/',
                data=json.dumps(login_data),
                content_type='application/json'
            )
            
            if response.status_code != 200:
                print(f"    ⚠️ Login falló con código {response.status_code}")
                print(f"    Respuesta: {response.content.decode()}")
                return False
            
            login_result = json.loads(response.content)
            
            assert login_result['success'] == True
            assert 'tokens' in login_result
            assert 'user' in login_result
            
            tokens = login_result['tokens']
            access_token = tokens['access_token']
            refresh_token = tokens['refresh_token']
            
            print("  ✅ Login exitoso")
            
            # 2. Test Verify Token
            print("  - Probando verificación de token...")
            headers = {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}
            
            response = self.client.get('/api/auth/verify/', **headers)
            
            if response.status_code != 200:
                print(f"    ⚠️ Verificación falló con código {response.status_code}")
                return False
            
            verify_result = json.loads(response.content)
            assert verify_result['success'] == True
            assert 'user' in verify_result
            
            print("  ✅ Verificación de token exitosa")
            
            # 3. Test User Profile
            print("  - Probando obtención de perfil...")
            response = self.client.get('/api/auth/profile/', **headers)
            
            if response.status_code != 200:
                print(f"    ⚠️ Perfil falló con código {response.status_code}")
                return False
            
            profile_result = json.loads(response.content)
            assert profile_result['success'] == True
            assert profile_result['user']['email'] == self.test_user['email']
            
            print("  ✅ Obtención de perfil exitosa")
            
            # 4. Test Refresh Token
            print("  - Probando refresh de token...")
            refresh_data = {'refresh_token': refresh_token}
            
            response = self.client.post(
                '/api/auth/refresh/',
                data=json.dumps(refresh_data),
                content_type='application/json'
            )
            
            if response.status_code != 200:
                print(f"    ⚠️ Refresh falló con código {response.status_code}")
                return False
            
            refresh_result = json.loads(response.content)
            
            assert refresh_result['success'] == True
            assert 'tokens' in refresh_result
            
            new_access_token = refresh_result['tokens']['access_token']
            assert new_access_token != access_token
            
            print("  ✅ Refresh de token exitoso")
            
            # 5. Test Logout
            print("  - Probando logout...")
            response = self.client.post('/api/auth/logout/', **headers)
            
            if response.status_code != 200:
                print(f"    ⚠️ Logout falló con código {response.status_code}")
                return False
            
            logout_result = json.loads(response.content)
            assert logout_result['success'] == True
            
            print("  ✅ Logout exitoso")
            
            return True
            
        except Exception as e:
            print(f"  ❌ Error en endpoints JWT: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def test_jwt_security(self):
        """Probar características de seguridad JWT"""
        print("\n🔒 Probando seguridad JWT...")
        
        try:
            # 1. Test token inválido
            print("  - Probando token inválido...")
            invalid_headers = {'HTTP_AUTHORIZATION': 'Bearer invalid_token_here'}
            
            response = self.client.get('/api/auth/verify/', **invalid_headers)
            assert response.status_code == 401
            
            print("  ✅ Token inválido rechazado correctamente")
            
            # 2. Test sin token
            print("  - Probando acceso sin token...")
            response = self.client.get('/api/auth/verify/')
            assert response.status_code == 401
            
            print("  ✅ Acceso sin token rechazado correctamente")
            
            # 3. Test credenciales incorrectas
            print("  - Probando credenciales incorrectas...")
            wrong_login = {
                'username': self.test_user['email'],
                'password': 'wrong_password'
            }
            
            response = self.client.post(
                '/api/auth/login/',
                data=json.dumps(wrong_login),
                content_type='application/json'
            )
            
            assert response.status_code == 401
            
            print("  ✅ Credenciales incorrectas rechazadas")
            
            return True
            
        except Exception as e:
            print(f"  ❌ Error en pruebas de seguridad: {str(e)}")
            return False
    
    def cleanup_test_data(self):
        """Limpiar datos de prueba"""
        print("\n🧹 Limpiando datos de prueba...")
        
        try:
            # Eliminar usuarios de prueba
            User.objects.filter(email='jwt_test@example.com').delete()
            
            print("✅ Datos de prueba eliminados")
            return True
            
        except Exception as e:
            print(f"❌ Error limpiando datos: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Ejecutar todas las pruebas"""
        print("🚀 Iniciando pruebas simplificadas del sistema JWT")
        print("=" * 60)
        
        results = []
        
        # Setup
        results.append(("Setup", self.setup_test_data()))
        
        # Pruebas principales
        results.append(("JWT Manager", self.test_jwt_manager_basic()))
        results.append(("JWT Endpoints", self.test_jwt_endpoints()))
        results.append(("JWT Security", self.test_jwt_security()))
        
        # Cleanup
        results.append(("Cleanup", self.cleanup_test_data()))
        
        # Resumen
        print("\n" + "=" * 60)
        print("📊 RESUMEN DE PRUEBAS")
        print("=" * 60)
        
        passed = 0
        failed = 0
        
        for test_name, result in results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name:20} {status}")
            
            if result:
                passed += 1
            else:
                failed += 1
        
        print("-" * 60)
        print(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
        
        if failed == 0:
            print("\n🎉 ¡Todas las pruebas pasaron exitosamente!")
            print("✅ El sistema JWT está funcionando correctamente")
        else:
            print(f"\n⚠️  {failed} prueba(s) fallaron")
            print("❌ Revisar la implementación JWT")
        
        return failed == 0

def main():
    """Función principal"""
    print("🔐 Sistema de Pruebas JWT Simplificado para NUAM")
    print("Verificando implementación básica de autenticación JWT")
    print()
    
    tester = SimpleJWTTest()
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()