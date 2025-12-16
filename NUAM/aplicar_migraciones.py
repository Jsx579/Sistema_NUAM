#!/usr/bin/env python
"""
Script para aplicar migraciones de forma no interactiva
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.core.management import execute_from_command_line
from django.db import connection

def aplicar_migraciones():
    """Aplicar migraciones de forma no interactiva"""
    print("🔄 Aplicando migraciones...")
    
    try:
        # Aplicar migraciones existentes
        execute_from_command_line(['manage.py', 'migrate', '--run-syncdb'])
        print("✅ Migraciones aplicadas correctamente")
        return True
    except Exception as e:
        print(f"❌ Error aplicando migraciones: {str(e)}")
        return False

def verificar_estructura():
    """Verificar la estructura de la base de datos"""
    print("\n🔍 Verificando estructura de la base de datos...")
    
    with connection.cursor() as cursor:
        try:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tablas = cursor.fetchall()
            
            print("📋 Tablas encontradas:")
            for tabla in tablas:
                print(f"  - {tabla[0]}")
            
            # Verificar tabla de calificaciones
            cursor.execute("PRAGMA table_info(Prototipo_calificacion);")
            columnas = cursor.fetchall()
            
            print("\n📊 Columnas en Prototipo_calificacion:")
            for columna in columnas:
                print(f"  - {columna[1]} ({columna[2]})")
            
            return True
        except Exception as e:
            print(f"❌ Error verificando estructura: {str(e)}")
            return False

def main():
    """Función principal"""
    print("🗄️ APLICACIÓN DE MIGRACIONES - NUAM")
    print("=" * 50)
    
    # 1. Aplicar migraciones
    migraciones_ok = aplicar_migraciones()
    
    # 2. Verificar estructura
    estructura_ok = verificar_estructura()
    
    # 3. Resumen
    print("\n" + "=" * 50)
    print("📊 RESUMEN")
    print("=" * 50)
    
    if migraciones_ok and estructura_ok:
        print("✅ Base de datos configurada correctamente")
    else:
        print("⚠️ Hubo algunos problemas durante la configuración")
    
    return migraciones_ok and estructura_ok

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)