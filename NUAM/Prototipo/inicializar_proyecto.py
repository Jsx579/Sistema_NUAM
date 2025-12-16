# inicializar_proyecto.py
"""
Script para inicializar el proyecto automáticamente
"""
import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from Prototipo.models import Rol


def crear_roles():
    """Crear roles iniciales"""
    roles = [
        {'nombre': 'Administrador', 'descripcion': 'Usuario administrador del sistema'},
        {'nombre': 'Auditor', 'descripcion': 'Usuario auditor con permisos de lectura'},
        {'nombre': 'Corredor', 'descripcion': 'Usuario corredor con permisos de edición'},
    ]
    
    for rol_data in roles:
        rol, created = Rol.objects.get_or_create(
            nombre=rol_data['nombre'],
            defaults={'descripcion': rol_data['descripcion']}
        )
        if created:
            print(f"✅ Rol '{rol.nombre}' creado")
        else:
            print(f"ℹ️  Rol '{rol.nombre}' ya existe")


def crear_directorios():
    """Crear directorios necesarios"""
    directorios = ['logs', 'media', 'media/uploads']
    
    for directorio in directorios:
        os.makedirs(directorio, exist_ok=True)
        print(f"✅ Directorio '{directorio}' creado/verificado")


if __name__ == '__main__':
    print("🚀 Inicializando proyecto NUAM...")
    print()
    
    print("📁 Creando directorios...")
    crear_directorios()
    print()
    
    print("👥 Creando roles...")
    crear_roles()
    print()
    
    print("✨ ¡Proyecto inicializado correctamente!")
    print()
    print("Siguiente paso: python manage.py runserver")
