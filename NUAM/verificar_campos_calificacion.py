#!/usr/bin/env python
"""
Script para verificar los campos de la tabla Calificacion
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from Prototipo.models import Calificacion
from decimal import Decimal
from datetime import date

def verificar_campos_modelo():
    """Verificar que el modelo tenga todos los campos necesarios"""
    print("🔍 VERIFICACIÓN DE CAMPOS - MODELO CALIFICACION")
    print("=" * 60)
    
    # Campos esperados según la imagen
    campos_esperados = [
        'ejercicio', 'mercado', 'nemotecnico', 'fec_pago', 'sec_eve', 
        'descripcion', 'f8_monto', 'f9_monto', 'f10_monto', 'f11_monto', 
        'f12_rex', 'f13_rex'
    ]
    
    # Obtener campos del modelo
    campos_modelo = [field.name for field in Calificacion._meta.get_fields()]
    
    print(f"📋 Campos en el modelo ({len(campos_modelo)}):")
    for campo in sorted(campos_modelo):
        es_esperado = "✅" if campo in campos_esperados else "ℹ️"
        print(f"  {es_esperado} {campo}")
    
    # Verificar campos específicos
    campos_faltantes = []
    for campo in campos_esperados:
        if campo not in campos_modelo:
            campos_faltantes.append(campo)
    
    if campos_faltantes:
        print(f"\n⚠️ Campos faltantes: {', '.join(campos_faltantes)}")
        return False
    else:
        print(f"\n✅ Todos los campos esperados están presentes")
        return True

def mostrar_datos_existentes():
    """Mostrar algunos datos existentes"""
    print(f"\n📊 Datos existentes en la tabla:")
    
    try:
        calificaciones = Calificacion.objects.all()[:5]  # Primeros 5 registros
        
        if calificaciones:
            print(f"  📋 Mostrando {len(calificaciones)} registros:")
            for cal in calificaciones:
                print(f"    - {cal.ejercicio} | {getattr(cal, 'nemotecnico', 'N/A')} | {cal.descripcion[:30]}...")
        else:
            print("  ℹ️ No hay registros en la tabla")
        
        return True
    except Exception as e:
        print(f"  ❌ Error mostrando datos: {str(e)}")
        return False

def crear_registro_ejemplo():
    """Crear un registro de ejemplo con todos los campos"""
    print(f"\n📝 Creando registro de ejemplo...")
    
    try:
        from Prototipo.models import UsuarioFinal
        
        # Obtener un usuario existente o crear uno
        usuario = UsuarioFinal.objects.first()
        if not usuario:
            print("  ❌ No hay usuarios en la base de datos")
            return False
        
        # Crear calificación de ejemplo
        ejemplo = {
            'ejercicio': 2024,
            'mercado': 'AC',
            'nemotecnico': 'TEST',
            'fec_pago': date(2024, 12, 15),
            'sec_eve': '100000999',
            'descripcion': 'REGISTRO DE PRUEBA - CAMPOS COMPLETOS',
            'f8_monto': Decimal('1000.00000000'),
            'f9_monto': Decimal('200.00000000'),
            'f10_monto': Decimal('300.00000000'),
            'f11_monto': Decimal('400.00000000'),
            'f12_rex': Decimal('50.00000000'),
            'f13_rex': Decimal('60.00000000'),
            'factor_actualizacion': Decimal('1.10000000'),
            'usuario_creador': usuario
        }
        
        # Verificar si ya existe
        if Calificacion.objects.filter(nemotecnico='TEST', sec_eve='100000999').exists():
            print("  ℹ️ Registro de ejemplo ya existe")
            return True
        
        # Crear el registro
        calificacion = Calificacion.objects.create(**ejemplo)
        print(f"  ✅ Registro creado: ID {calificacion.id}")
        
        # Verificar que se guardó correctamente
        cal_verificacion = Calificacion.objects.get(id=calificacion.id)
        print(f"  ✅ Verificación: {cal_verificacion.nemotecnico} - {cal_verificacion.f8_monto}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error creando registro: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def verificar_estructura_completa():
    """Verificar que la estructura esté completa y funcional"""
    print(f"\n🔧 Verificación completa de estructura:")
    
    try:
        # Contar registros totales
        total = Calificacion.objects.count()
        print(f"  📊 Total de registros: {total}")
        
        # Verificar campos específicos en un registro
        if total > 0:
            registro = Calificacion.objects.first()
            campos_verificar = ['f8_monto', 'f9_monto', 'f10_monto', 'f11_monto', 'f12_rex', 'f13_rex']
            
            print(f"  🔍 Verificando campos F8-F13 en registro ID {registro.id}:")
            for campo in campos_verificar:
                if hasattr(registro, campo):
                    valor = getattr(registro, campo)
                    print(f"    ✅ {campo}: {valor}")
                else:
                    print(f"    ❌ {campo}: No existe")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error en verificación: {str(e)}")
        return False

def main():
    """Función principal"""
    print("🗄️ VERIFICACIÓN COMPLETA DE CAMPOS - NUAM")
    print("Verificando que todos los campos de la tabla estén presentes")
    print()
    
    # 1. Verificar campos del modelo
    campos_ok = verificar_campos_modelo()
    
    # 2. Mostrar datos existentes
    datos_ok = mostrar_datos_existentes()
    
    # 3. Crear registro de ejemplo
    if campos_ok:
        ejemplo_ok = crear_registro_ejemplo()
    else:
        ejemplo_ok = False
    
    # 4. Verificación completa
    if campos_ok and ejemplo_ok:
        estructura_ok = verificar_estructura_completa()
    else:
        estructura_ok = False
    
    # 5. Resumen final
    print("\n" + "=" * 60)
    print("📊 RESUMEN FINAL")
    print("=" * 60)
    
    if campos_ok and datos_ok and ejemplo_ok and estructura_ok:
        print("✅ Todos los campos están presentes y funcionando")
        print("✅ Base de datos configurada correctamente")
        print("✅ Campos F8-F13 agregados exitosamente")
        print("\n🎉 ¡Base de datos lista para usar con todos los campos!")
    else:
        print("⚠️ Algunos campos pueden estar faltando")
        print("📋 Revisar los errores mencionados arriba")
    
    return campos_ok and estructura_ok

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)