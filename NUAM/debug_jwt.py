#!/usr/bin/env python
"""
Script para debuggear el problema con jwt_auth
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

try:
    print("Intentando importar jwt_auth...")
    
    # Intentar ejecutar el archivo línea por línea para encontrar el error
    with open('Prototipo/jwt_auth.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("Ejecutando el archivo...")
    exec(content)
    
    print("Archivo ejecutado exitosamente!")
    
except Exception as e:
    print(f"Error ejecutando archivo: {e}")
    import traceback
    traceback.print_exc()

# Intentar importación normal
try:
    print("\nIntentando importación normal...")
    import Prototipo.jwt_auth as jwt_module
    print("Importación exitosa!")
    
    print("Contenido del módulo:")
    for attr in dir(jwt_module):
        if not attr.startswith('_'):
            print(f"  - {attr}")
            
except Exception as e:
    print(f"Error en importación normal: {e}")
    import traceback
    traceback.print_exc()