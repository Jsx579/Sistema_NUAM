"""
Script para probar las URLs de calificaciones
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NUAM.settings')
django.setup()

from django.urls import reverse
from Prototipo.models import Calificacion

print("=" * 60)
print("PRUEBA DE URLs DE CALIFICACIONES")
print("=" * 60)

# Obtener una calificación de prueba
try:
    cal = Calificacion.objects.first()
    if cal:
        print(f"\n✅ Calificación encontrada: ID={cal.pk}, Instrumento={cal.instrumento}")
        
        # Probar URLs
        try:
            url_detalle = reverse('calificacion_detalle', args=[cal.pk])
            print(f"✅ URL Detalle: {url_detalle}")
        except Exception as e:
            print(f"❌ Error URL Detalle: {e}")
        
        try:
            url_editar = reverse('calificacion_editar', args=[cal.pk])
            print(f"✅ URL Editar: {url_editar}")
        except Exception as e:
            print(f"❌ Error URL Editar: {e}")
        
        try:
            url_editar_paso2 = reverse('calificacion_editar_paso2', args=[cal.pk])
            print(f"✅ URL Editar Paso 2: {url_editar_paso2}")
        except Exception as e:
            print(f"❌ Error URL Editar Paso 2: {e}")
    else:
        print("\n⚠️ No hay calificaciones en la base de datos")
        print("Crea una calificación primero para probar las URLs")
except Exception as e:
    print(f"\n❌ Error al obtener calificaciones: {e}")

# Verificar que las vistas existen
print("\n" + "=" * 60)
print("VERIFICACIÓN DE VISTAS")
print("=" * 60)

try:
    from Prototipo import views
    
    if hasattr(views, 'calificacion_detalle'):
        print("✅ Vista 'calificacion_detalle' existe")
    else:
        print("❌ Vista 'calificacion_detalle' NO existe")
    
    if hasattr(views, 'calificacion_editar'):
        print("✅ Vista 'calificacion_editar' existe")
    else:
        print("❌ Vista 'calificacion_editar' NO existe")
    
    if hasattr(views, 'calificacion_editar_paso2'):
        print("✅ Vista 'calificacion_editar_paso2' existe")
    else:
        print("❌ Vista 'calificacion_editar_paso2' NO existe")
        
except Exception as e:
    print(f"❌ Error al importar vistas: {e}")

print("\n" + "=" * 60)
print("INSTRUCCIONES")
print("=" * 60)
print("""
Si todas las URLs y vistas existen:
1. Reinicia el servidor: python manage.py runserver
2. Limpia la caché del navegador (Ctrl+Shift+Delete)
3. Abre la consola del navegador (F12)
4. Intenta hacer clic en un botón
5. Verifica si hay errores en la consola

Si hay errores 404:
- Las URLs no están configuradas correctamente
- Verifica Prototipo/urls.py

Si los botones no hacen nada:
- Verifica que el JavaScript se esté cargando
- Abre la consola y escribe: document.querySelectorAll('.btn-accion-detalle').length
- Debería devolver un número > 0
""")
