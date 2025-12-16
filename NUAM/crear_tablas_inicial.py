#!/usr/bin/env python
"""
Script para crear las tablas iniciales de la aplicación
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.core.management import execute_from_command_line
from django.db import connection

def crear_migraciones_iniciales():
    """Crear migraciones iniciales para la aplicación"""
    print("🔄 Creando migraciones iniciales...")
    
    try:
        # Crear migraciones para la app Prototipo
        execute_from_command_line(['manage.py', 'makemigrations', 'Prototipo'])
        print("✅ Migraciones creadas")
        return True
    except Exception as e:
        print(f"❌ Error creando migraciones: {str(e)}")
        return False

def aplicar_migraciones():
    """Aplicar todas las migraciones"""
    print("🔄 Aplicando migraciones...")
    
    try:
        # Aplicar migraciones
        execute_from_command_line(['manage.py', 'migrate'])
        print("✅ Migraciones aplicadas")
        return True
    except Exception as e:
        print(f"❌ Error aplicando migraciones: {str(e)}")
        return False

def verificar_tablas_creadas():
    """Verificar que las tablas se crearon correctamente"""
    print("🔍 Verificando tablas creadas...")
    
    with connection.cursor() as cursor:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'Prototipo_%';")
        tablas = cursor.fetchall()
        
        print(f"📋 Tablas de Prototipo encontradas ({len(tablas)}):")
        for tabla in tablas:
            print(f"  - {tabla[0]}")
            
            # Mostrar columnas de cada tabla
            cursor.execute(f"PRAGMA table_info({tabla[0]})")
            columnas = cursor.fetchall()
            print(f"    Columnas ({len(columnas)}):")
            for col in columnas[:5]:  # Mostrar solo las primeras 5
                print(f"      - {col[1]} ({col[2]})")
            if len(columnas) > 5:
                print(f"      ... y {len(columnas) - 5} más")
        
        return len(tablas) > 0

def crear_usuario_admin():
    """Crear un usuario administrador por defecto"""
    print("👤 Creando usuario administrador...")
    
    try:
        from Prototipo.models import UsuarioFinal, Rol
        
        # Crear rol administrador si no existe
        rol_admin, created = Rol.objects.get_or_create(
            nombre='Administrador',
            defaults={'descripcion': 'Administrador del sistema'}
        )
        
        if created:
            print("  ✅ Rol Administrador creado")
        else:
            print("  ℹ️ Rol Administrador ya existe")
        
        # Crear usuario admin si no existe
        admin_email = 'admin@nuam.com'
        if not UsuarioFinal.objects.filter(email=admin_email).exists():
            admin_user = UsuarioFinal.objects.create_user(
                email=admin_email,
                password='admin123',
                nombre='Administrador Sistema',
                rol=rol_admin
            )
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.save()
            print(f"  ✅ Usuario administrador creado: {admin_email}")
        else:
            print(f"  ℹ️ Usuario administrador ya existe: {admin_email}")
        
        return True
    except Exception as e:
        print(f"  ❌ Error creando usuario admin: {str(e)}")
        return False

def main():
    """Función principal"""
    print("🗄️ CREACIÓN DE TABLAS INICIALES - NUAM")
    print("=" * 60)
    
    # 1. Crear migraciones iniciales
    migraciones_creadas = crear_migraciones_iniciales()
    
    # 2. Aplicar migraciones
    if migraciones_creadas:
        migraciones_aplicadas = aplicar_migraciones()
    else:
        migraciones_aplicadas = False
    
    # 3. Verificar tablas
    if migraciones_aplicadas:
        tablas_ok = verificar_tablas_creadas()
    else:
        tablas_ok = False
    
    # 4. Crear usuario admin
    if tablas_ok:
        admin_ok = crear_usuario_admin()
    else:
        admin_ok = False
    
    # 5. Resumen
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE CREACIÓN")
    print("=" * 60)
    
    if migraciones_creadas and migraciones_aplicadas and tablas_ok and admin_ok:
        print("✅ Tablas creadas correctamente")
        print("✅ Usuario administrador configurado")
        print("✅ Base de datos lista para usar")
        print("\n🎉 ¡Configuración inicial completada!")
    else:
        print("⚠️ Hubo algunos problemas durante la configuración")
        print("📋 Revisar los errores mencionados arriba")
    
    return migraciones_creadas and migraciones_aplicadas and tablas_ok

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)