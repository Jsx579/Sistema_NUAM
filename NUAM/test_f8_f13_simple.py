#!/usr/bin/env python3
"""
Test simple para verificar funcionalidad F8-F13
"""

import os
import sys
import django
from decimal import Decimal

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from Prototipo.models import Calificacion, UsuarioFinal

def test_f8_f13_basic():
    """Test básico de funcionalidad F8-F13"""
    print("🧪 Test básico F8-F13")
    
    # Obtener usuario
    usuario = UsuarioFinal.objects.first()
    if not usuario:
        print("❌ No hay usuarios")
        return False
    
    # Crear calificación con F8-F13
    cal = Calificacion.objects.create(
        ejercicio=2024,
        mercado='RV',
        nemotecnico='TEST',
        instrumento='TEST',
        fec_pago='2024-12-15',
        sec_eve='100000001',
        descripcion='Test F8-F13',
        f8_monto=Decimal('100.00000000'),
        f9_monto=Decimal('200.00000000'),
        f10_monto=Decimal('300.00000000'),
        f11_monto=Decimal('400.00000000'),
        f12_rex=Decimal('50.00000000'),
        f13_rex=Decimal('60.00000000'),
        usuario_creador=usuario
    )
    
    # Verificar suma
    suma = cal.f8_monto + cal.f9_monto + cal.f10_monto + cal.f11_monto + cal.f12_rex + cal.f13_rex
    print(f"✅ Suma F8-F13: {suma}")
    
    # Limpiar
    cal.delete()
    
    return True

if __name__ == "__main__":
    test_f8_f13_basic()
    print("✅ Test completado")