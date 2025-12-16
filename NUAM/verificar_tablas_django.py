#!/usr/bin/env python
"""
Script para verificar las tablas usando Django ORM
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.db import connection
from Prototipo.models import Calificacion, UsuarioFinal, Rol

def verificar_modelos():
    """Verificar que los modelos funcionen correctamente"""
    print("🔍 VERIFICACIÓN DE MODELOS DJANGO - NUAM")
    print("=" * 60)
    
    try:
        # Verificar tabla de Calificacion
        print("📊 Verificando modelo Calificacion...")
        count_calificaciones = Calificacion.objects.count()
        print(f"  ✅ Tabla Calificacion accesible - {count_calificaciones} registros")
        
        # Verificar tabla de UsuarioFinal
        print("👤 Verificando modelo UsuarioFinal...")
        count_usuarios = UsuarioFinal.objects.count()
        print(f"  ✅ Tabla UsuarioFinal accesible - {count_usuarios} registros")
        
        # Verificar tabla de Rol
        print("🔐 Verificando modelo Rol...")
        count_roles = Rol.objects.count()
        print(f"  ✅ Tabla Rol accesible - {count_roles} registros")
        
        return True
        
    except Exception as e:
        print(f"❌ Error verificando modelos: {str(e)}")
        return False

def mostrar_estructura_calificacion():
    """Mostrar la estructura de la tabla Calificacion"""
    print("\n📋 Estructura de la tabla Calificacion:")
    
    with connection.cursor() as cursor:
        # Buscar la tabla de calificaciones
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%calificacion%';")
        tablas = cursor.fetchall()
        
        if tablas:
            tabla_nombre = tablas[0][0]
            print(f"  📊 Tabla encontrada: {tabla_nombre}")
            
            cursor.execute(f"PRAGMA table_info({tabla_nombre})")
            columnas = cursor.fetchall()
            
            print(f"  📋 Columnas ({len(columnas)}):")
            campos_esperados = ['ejercicio', 'mercado', 'nemotecnico', 'fec_pago', 'sec_eve', 
                              'descripcion', 'f8_monto', 'f9_monto', 'f10_monto', 'f11_monto', 
                              'f12_rex', 'f13_rex']
            
            for col in columnas:
                nombre_campo = col[1]
                tipo_campo = col[2]
                es_esperado = "✅" if nombre_campo in campos_esperados else "ℹ️"
                print(f"    {es_esperado} {nombre_campo} ({tipo_campo})")
            
            # Verificar campos específicos
            campos_encontrados = [col[1] for col in columnas]
            campos_faltantes = [campo for campo in campos_esperados if campo not in campos_encontrados]
            
            if campos_faltantes:
                print(f"  ⚠️ Campos faltantes: {', '.join(campos_faltantes)}")
            else:
                print(f"  ✅ Todos los campos esperados están presentes")
            
            return len(campos_faltantes) == 0
        else:
            print("  ❌ No se encontró tabla de calificaciones")
            return False

def crear_datos_ejemplo():
    """Crear algunos datos de ejemplo"""
    print("\n📊 Creando datos de ejemplo...")
    
    try:
        from decimal import Decimal
        from datetime import date
        
        # Crear rol si no existe
        rol_admin, created = Rol.objects.get_or_create(
            nombre='Administrador',
            defaults={'descripcion': 'Administrador del sistema'}
        )
        
        # Crear usuario si no existe
        usuario, created = UsuarioFinal.objects.get_or_create(
            email='admin@nuam.com',
            defaults={
                'nombre': 'Administrador Sistema',
                'rol': rol_admin
            }
        )
        
        if created:
            usuario.set_password('admin123')
            usuario.save()
            print("  ✅ Usuario administrador creado")
        else:
            print("  ℹ️ Usuario administrador ya existe")
        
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
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error creando datos de ejemplo: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Función principal"""
    # 1. Verificar modelos
    modelos_ok = verificar_modelos()
    
    # 2. Mostrar estructura
    if modelos_ok:
        estructura_ok = mostrar_estructura_calificacion()
    else:
        estructura_ok = False
    
    # 3. Crear datos de ejemplo
    if estructura_ok:
        datos_ok = crear_datos_ejemplo()
    else:
        datos_ok = False
    
    # 4. Resumen final
    print("\n" + "=" * 60)
    print("📊 RESUMEN FINAL")
    print("=" * 60)
    
    if modelos_ok and estructura_ok and datos_ok:
        print("✅ Base de datos configurada correctamente")
        print("✅ Todos los campos necesarios están presentes")
        print("✅ Datos de ejemplo creados")
        print("\n🎉 ¡Base de datos lista para usar!")
        
        # Mostrar información de acceso
        print("\n📋 INFORMACIÓN DE ACCESO:")
        print("  Email: admin@nuam.com")
        print("  Password: admin123")
        
    else:
        print("⚠️ Hubo algunos problemas durante la verificación")
    
    return modelos_ok and estructura_ok and datos_ok

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)