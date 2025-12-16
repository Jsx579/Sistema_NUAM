from django.db import migrations

def crear_roles_iniciales(apps, schema_editor):
    """Inserta los roles ADMINISTRADOR, AUDITOR y CORREDOR en la base de datos."""
    
    # 1. Obtener el modelo Rol
    # Usamos apps.get_model para obtener el modelo en el estado actual de esta migración.
    Rol = apps.get_model('Prototipo', 'Rol')

    # 2. Definir los roles que queremos asegurar
    roles_a_crear = [
        {'nombre': 'Administrador', 'descripcion': 'Gestión de Usuarios y sistema.'},
        {'nombre': 'Auditor', 'descripcion': 'Revisión y validación de clasificaciones tributarias.'},
        {'nombre': 'Corredor', 'descripcion': 'Carga de archivos y gestión de sus propias calificaciones.'},
    ]

    # 3. Crear los roles si no existen
    for rol_data in roles_a_crear:
        # Usa get_or_create para evitar duplicados si la migración se ejecuta más de una vez
        Rol.objects.get_or_create(
            nombre=rol_data['nombre'],
            defaults={'descripcion': rol_data['descripcion']}
        )
        
def revertir_roles_iniciales(apps, schema_editor):
    """Elimina los roles si la migración se revierte."""
    Rol = apps.get_model('Prototipo', 'Rol')
    
    nombres_a_eliminar = ['Administrador', 'Auditor', 'Corredor']
    Rol.objects.filter(nombre__in=nombres_a_eliminar).delete()


class Migration(migrations.Migration):
    
    dependencies = [
        # Asegúrate de que esta dependencia apunte a la última migración real de tu app.
        # En tu caso, es probable que sea la primera migración que creó los modelos.
        # Si usaste makemigrations Prototipo --empty, esta línea ya debería ser correcta.
        ('Prototipo', '0001_initial'), 
    ]

    operations = [
        # Ejecuta la función crear_roles_iniciales al aplicar la migración (forwards)
        migrations.RunPython(crear_roles_iniciales, revertir_roles_iniciales),
    ]
