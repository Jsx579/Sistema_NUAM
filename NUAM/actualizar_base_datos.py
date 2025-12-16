#!/usr/bin/env python
"""
Script para actualizar la base de datos con los nuevos campos
Agrega los campos F8-F13 y otros campos necesarios para la tabla de calificaciones
"""

import os
import sys
import django
from datetime import date

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.db import connection, transaction
from django.core.management import execute_from_command_line

def verificar_campos_existentes():
    """Verificar qué campos ya existen en la tabla"""
    print("🔍 Verificando estructura actual de la base de datos...")
    
    with connection.cursor() as cursor:
        # Obtener información de las columnas de la tabla Calificacion
        cursor.execute("PRAGMA table_info(Prototipo_calificacion);")
        columnas = cursor.fetchall()
        
        print("\n📋 Columnas actuales en Prototipo_calificacion:")
        campos_existentes = []
        for columna in columnas:
            nombre_campo = columna[1]
            tipo_campo = columna[2]
            print(f"  - {nombre_campo} ({tipo_campo})")
            campos_existentes.append(nombre_campo)
        
        return campos_existentes

def agregar_campos_faltantes():
    """Agregar los campos que faltan en la base de datos"""
    print("\n🔧 Agregando campos faltantes...")
    
    campos_existentes = verificar_campos_existentes()
    
    # Definir los campos que necesitamos agregar
    campos_nuevos = {
        'mercado': "VARCHAR(10) DEFAULT 'AC'",
        'nemotecnico': "VARCHAR(100) DEFAULT 'DEFAULT'",
        'fec_pago': f"DATE DEFAULT '{date.today()}'",
        'sec_eve': "VARCHAR(50) DEFAULT '100000000'",
        'f8_monto': "DECIMAL(18,8) DEFAULT 0.00000000",
        'f9_monto': "DECIMAL(18,8) DEFAULT 0.00000000",
        'f10_monto': "DECIMAL(18,8) DEFAULT 0.00000000",
        'f11_monto': "DECIMAL(18,8) DEFAULT 0.00000000",
        'f12_rex': "DECIMAL(18,8) DEFAULT 0.00000000",
        'f13_rex': "DECIMAL(18,8) DEFAULT 0.00000000"
    }
    
    with connection.cursor() as cursor:
        for campo, definicion in campos_nuevos.items():
            if campo not in campos_existentes:
                try:
                    sql = f"ALTER TABLE Prototipo_calificacion ADD COLUMN {campo} {definicion};"
                    print(f"  ✅ Agregando campo: {campo}")
                    cursor.execute(sql)
                except Exception as e:
                    print(f"  ⚠️ Error agregando {campo}: {str(e)}")
            else:
                print(f"  ℹ️ Campo {campo} ya existe")

def crear_datos_ejemplo():
    """Crear algunos datos de ejemplo con los nuevos campos"""
    print("\n📊 Creando datos de ejemplo...")
    
    from Prototipo.models import Calificacion, UsuarioFinal
    from decimal import Decimal
    
    try:
        # Obtener o crear un usuario por defecto
        usuario, created = UsuarioFinal.objects.get_or_create(
            email='admin@nuam.com',
            defaults={
                'nombre': 'Administrador Sistema',
                'password': 'pbkdf2_sha256$600000$dummy$dummy'  # Password dummy
            }
        )
        
        # Crear calificaciones de ejemplo
        ejemplos = [
            {
                'ejercicio': 2024,
                'mercado': 'AC',
                'nemotecnico': 'JEEP',
                'fec_pago': date(2024, 1, 15),
                'sec_eve': '100000807',
                'descripcion': 'JEEP - DIVIDENDO ORDINARIO',
                'f8_monto': Decimal('1250.50000000'),
                'f9_monto': Decimal('0.00000000'),
                'f10_monto': Decimal('0.00000000'),
                'f11_monto': Decimal('0.00000000'),
                'f12_rex': Decimal('0.00000000'),
                'f13_rex': Decimal('0.00000000'),
                'factor_actualizacion': Decimal('1.05000000'),
                'usuario_creador': usuario
            },
            {
                'ejercicio': 2024,
                'mercado': 'AC',
                'nemotecnico': 'COPEC',
                'fec_pago': date(2024, 2, 20),
                'sec_eve': '100000808',
                'descripcion': 'COPEC - DIVIDENDO ORDINARIO',
                'f8_monto': Decimal('6800.00000000'),
                'f9_monto': Decimal('0.00000000'),
                'f10_monto': Decimal('0.00000000'),
                'f11_monto': Decimal('0.00000000'),
                'f12_rex': Decimal('0.00000000'),
                'f13_rex': Decimal('0.00000000'),
                'factor_actualizacion': Decimal('1.03000000'),
                'usuario_creador': usuario
            }
        ]
        
        for ejemplo in ejemplos:
            calificacion, created = Calificacion.objects.get_or_create(
                ejercicio=ejemplo['ejercicio'],
                nemotecnico=ejemplo['nemotecnico'],
                sec_eve=ejemplo['sec_eve'],
                defaults=ejemplo
            )
            
            if created:
                print(f"  ✅ Creada calificación: {ejemplo['nemotecnico']}")
            else:
                print(f"  ℹ️ Calificación ya existe: {ejemplo['nemotecnico']}")
                
    except Exception as e:
        print(f"  ❌ Error creando datos de ejemplo: {str(e)}")

def verificar_estructura_final():
    """Verificar que la estructura final sea correcta"""
    print("\n✅ Verificando estructura final...")
    
    campos_esperados = [
        'id', 'ejercicio', 'mercado', 'nemotecnico', 'instrumento', 
        'fec_pago', 'fecha_pago', 'sec_eve', 'descripcion', 'secuencia',
        'factor_actualizacion', 'f8_monto', 'f9_monto', 'f10_monto', 
        'f11_monto', 'f12_rex', 'f13_rex', 'dividendo', 'valor_historico',
        'evento_capital', 'ingreso_por_montos', 'aplica_isfut', 
        'tipo_sociedad', 'usuario_creador_id', 'estado', 'fecha_creacion',
        'origen', 'observacion'
    ]
    
    campos_existentes = verificar_campos_existentes()
    
    campos_faltantes = []
    for campo in campos_esperados:
        if campo not in campos_existentes:
            campos_faltantes.append(campo)
    
    if campos_faltantes:
        print(f"  ⚠️ Campos aún faltantes: {', '.join(campos_faltantes)}")
    else:
        print("  ✅ Todos los campos esperados están presentes")
    
    return len(campos_faltantes) == 0

def main():
    """Función principal"""
    print("🗄️ ACTUALIZACIÓN DE BASE DE DATOS - NUAM")
    print("Agregando campos F8-F13 y estructura completa de calificaciones")
    print("=" * 60)
    
    try:
        # 1. Verificar estructura actual
        campos_existentes = verificar_campos_existentes()
        
        # 2. Agregar campos faltantes
        agregar_campos_faltantes()
        
        # 3. Crear datos de ejemplo
        crear_datos_ejemplo()
        
        # 4. Verificar estructura final
        estructura_correcta = verificar_estructura_final()
        
        # 5. Resumen final
        print("\n" + "=" * 60)
        print("📊 RESUMEN DE ACTUALIZACIÓN")
        print("=" * 60)
        
        if estructura_correcta:
            print("✅ Base de datos actualizada correctamente")
            print("✅ Todos los campos necesarios están presentes")
            print("✅ Datos de ejemplo creados")
            print("\n🎉 ¡Actualización completada exitosamente!")
        else:
            print("⚠️ La actualización se completó con algunas advertencias")
            print("📋 Revisar los campos faltantes mencionados arriba")
        
        return estructura_correcta
        
    except Exception as e:
        print(f"\n❌ Error durante la actualización: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)