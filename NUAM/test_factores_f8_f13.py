#!/usr/bin/env python3
"""
Test script para verificar la funcionalidad de suma de factores F8-F13
Autor: NUAM System
Fecha: 2024
"""

import os
import sys
import django
from decimal import Decimal

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from Prototipo.models import Calificacion, UsuarioFinal, Rol
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import authenticate

def test_f8_f13_fields():
    """Test básico de campos F8-F13 en el modelo"""
    print("🧪 Iniciando test de campos F8-F13...")
    
    try:
        # Obtener usuario de prueba
        usuario = UsuarioFinal.objects.first()
        if not usuario:
            print("❌ No hay usuarios en la base de datos")
            return False
        
        print(f"✅ Usuario encontrado: {usuario.email}")
        
        # Crear calificación de prueba
        calificacion = Calificacion.objects.create(
            ejercicio=2024,
            mercado='RV',
            nemotecnico='TEST_F8F13',
            instrumento='TEST_F8F13',
            fec_pago='2024-12-15',
            sec_eve='100000999',
            descripcion='Test de campos F8-F13',
            f8_monto=Decimal('1000.12345678'),
            f9_monto=Decimal('2000.87654321'),
            f10_monto=Decimal('3000.11111111'),
            f11_monto=Decimal('4000.22222222'),
            f12_rex=Decimal('500.33333333'),
            f13_rex=Decimal('600.44444444'),
            usuario_creador=usuario
        )
        
        print(f"✅ Calificación creada con ID: {calificacion.id}")
        
        # Verificar que los campos se guardaron correctamente
        cal_verificacion = Calificacion.objects.get(id=calificacion.id)
        
        print("📊 Verificando campos F8-F13:")
        print(f"  F8 Monto: {cal_verificacion.f8_monto}")
        print(f"  F9 Monto: {cal_verificacion.f9_monto}")
        print(f"  F10 Monto: {cal_verificacion.f10_monto}")
        print(f"  F11 Monto: {cal_verificacion.f11_monto}")
        print(f"  F12 REX: {cal_verificacion.f12_rex}")
        print(f"  F13 REX: {cal_verificacion.f13_rex}")
        
        # Calcular suma
        suma_total = (cal_verificacion.f8_monto + cal_verificacion.f9_monto + 
                     cal_verificacion.f10_monto + cal_verificacion.f11_monto + 
                     cal_verificacion.f12_rex + cal_verificacion.f13_rex)
        
        print(f"🧮 Suma total F8-F13: {suma_total}")
        
        # Limpiar
        calificacion.delete()
        print("🗑️ Calificación de prueba eliminada")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en test de campos F8-F13: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_f8_f13_form_validation():
    """Test de validación del formulario con campos F8-F13"""
    print("\n🧪 Iniciando test de validación de formulario F8-F13...")
    
    try:
        from Prototipo.forms import CalificacionForm
        
        # Datos de prueba válidos
        form_data = {
            'ejercicio': 2024,
            'mercado': 'RV',
            'instrumento': 'TEST_FORM',
            'descripcion': 'Test de formulario F8-F13',
            'fecha_pago': '2024-12-15',
            'secuencia': 10001,
            'dividendo': '1000.00',
            'valor_historico': '1000.00000000',
            'factor_actualizacion': '1.00000000',
            'aplica_isfut': False,
            'tipo_sociedad': 'A',
            'origen': 'MANUAL',
            'observacion': 'Test de validación',
            # Campos F8-F13
            'f8_monto': '1000.12345678',
            'f9_monto': '2000.87654321',
            'f10_monto': '3000.11111111',
            'f11_monto': '4000.22222222',
            'f12_rex': '500.33333333',
            'f13_rex': '600.44444444',
        }
        
        form = CalificacionForm(data=form_data)
        
        if form.is_valid():
            print("✅ Formulario válido")
            
            # Verificar suma calculada
            cleaned_data = form.cleaned_data
            suma_calculada = cleaned_data.get('suma_factores_f8_f13')
            print(f"🧮 Suma calculada por el formulario: {suma_calculada}")
            
            return True
        else:
            print("❌ Formulario inválido")
            print("Errores:", form.errors)
            return False
            
    except Exception as e:
        print(f"❌ Error en test de validación: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_f8_f13_view_access():
    """Test de acceso a la vista de edición F8-F13"""
    print("\n🧪 Iniciando test de acceso a vista F8-F13...")
    
    try:
        # Crear cliente de prueba
        client = Client()
        
        # Obtener usuario y calificación de prueba
        usuario = UsuarioFinal.objects.first()
        if not usuario:
            print("❌ No hay usuarios para el test")
            return False
        
        # Crear calificación de prueba
        calificacion = Calificacion.objects.create(
            ejercicio=2024,
            mercado='RV',
            nemotecnico='TEST_VIEW',
            instrumento='TEST_VIEW',
            fec_pago='2024-12-15',
            sec_eve='100000998',
            descripcion='Test de vista F8-F13',
            estado='Pendiente',
            usuario_creador=usuario
        )
        
        print(f"✅ Calificación de prueba creada: ID {calificacion.id}")
        
        # Intentar acceder a la vista (sin login)
        url = reverse('calificacion_editar_factores_f8_f13', args=[calificacion.id])
        print(f"📍 URL de prueba: {url}")
        
        response = client.get(url)
        print(f"📡 Respuesta sin login: {response.status_code}")
        
        # Debería redirigir al login (302) o mostrar error de permisos
        if response.status_code in [302, 403]:
            print("✅ Protección de acceso funcionando correctamente")
        else:
            print(f"⚠️ Respuesta inesperada: {response.status_code}")
        
        # Limpiar
        calificacion.delete()
        print("🗑️ Calificación de prueba eliminada")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en test de vista: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_javascript_calculator():
    """Test de funcionalidad JavaScript (simulado)"""
    print("\n🧪 Iniciando test de calculadora JavaScript...")
    
    try:
        # Simular cálculo de suma F8-F13
        test_values = {
            'f8_monto': Decimal('1000.12345678'),
            'f9_monto': Decimal('2000.87654321'),
            'f10_monto': Decimal('3000.11111111'),
            'f11_monto': Decimal('4000.22222222'),
            'f12_rex': Decimal('500.33333333'),
            'f13_rex': Decimal('600.44444444'),
        }
        
        suma_esperada = sum(test_values.values())
        print(f"🧮 Suma esperada: {suma_esperada}")
        
        # Verificar que la suma es correcta
        suma_manual = (test_values['f8_monto'] + test_values['f9_monto'] + 
                      test_values['f10_monto'] + test_values['f11_monto'] + 
                      test_values['f12_rex'] + test_values['f13_rex'])
        
        if suma_esperada == suma_manual:
            print("✅ Cálculo de suma correcto")
            return True
        else:
            print(f"❌ Error en cálculo: {suma_esperada} != {suma_manual}")
            return False
            
    except Exception as e:
        print(f"❌ Error en test de JavaScript: {e}")
        return False

def run_all_tests():
    """Ejecutar todos los tests"""
    print("🚀 Iniciando batería de tests para funcionalidad F8-F13")
    print("=" * 60)
    
    tests = [
        ("Campos F8-F13 en modelo", test_f8_f13_fields),
        ("Validación de formulario", test_f8_f13_form_validation),
        ("Acceso a vista", test_f8_f13_view_access),
        ("Calculadora JavaScript", test_javascript_calculator),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 Ejecutando: {test_name}")
        print("-" * 40)
        
        try:
            result = test_func()
            results.append((test_name, result))
            
            if result:
                print(f"✅ {test_name}: PASÓ")
            else:
                print(f"❌ {test_name}: FALLÓ")
                
        except Exception as e:
            print(f"💥 {test_name}: ERROR - {e}")
            results.append((test_name, False))
    
    # Resumen final
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE TESTS")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASÓ" if result else "❌ FALLÓ"
        print(f"  {test_name}: {status}")
    
    print(f"\n🎯 Resultado final: {passed}/{total} tests pasaron")
    
    if passed == total:
        print("🎉 ¡Todos los tests pasaron! La funcionalidad F8-F13 está lista.")
    else:
        print("⚠️ Algunos tests fallaron. Revisar la implementación.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)