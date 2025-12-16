"""
Script para agregar índices a la base de datos para mejorar el rendimiento.
Ejecutar con: python manage.py shell < agregar_indices.py
"""

from django.db import connection

def agregar_indices():
    """Agrega índices a las tablas principales para mejorar el rendimiento"""
    
    with connection.cursor() as cursor:
        print("🔧 Agregando índices a la base de datos...")
        
        try:
            # Índice en Calificacion.instrumento
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_calificacion_instrumento 
                ON "Prototipo_calificacion" (instrumento);
            """)
            print("✅ Índice en instrumento creado")
            
            # Índice en Calificacion.ejercicio
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_calificacion_ejercicio 
                ON "Prototipo_calificacion" (ejercicio);
            """)
            print("✅ Índice en ejercicio creado")
            
            # Índice en Calificacion.estado
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_calificacion_estado 
                ON "Prototipo_calificacion" (estado);
            """)
            print("✅ Índice en estado creado")
            
            # Índice en Calificacion.fecha_creacion
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_calificacion_fecha_creacion 
                ON "Prototipo_calificacion" (fecha_creacion DESC);
            """)
            print("✅ Índice en fecha_creacion creado")
            
            # Índice compuesto en mercado y ejercicio
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_calificacion_mercado_ejercicio 
                ON "Prototipo_calificacion" (mercado, ejercicio);
            """)
            print("✅ Índice compuesto en mercado y ejercicio creado")
            
            # Índice compuesto en estado y fecha_creacion
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_calificacion_estado_fecha 
                ON "Prototipo_calificacion" (estado, fecha_creacion DESC);
            """)
            print("✅ Índice compuesto en estado y fecha_creacion creado")
            
            # Índice en Factor.calificacion_id
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_factor_calificacion 
                ON "Prototipo_factor" (calificacion_id);
            """)
            print("✅ Índice en factor.calificacion_id creado")
            
            # Índice en UsuarioFinal.email
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_usuario_email 
                ON "Prototipo_usuariofinal" (email);
            """)
            print("✅ Índice en usuario.email creado")
            
            print("\n✨ Todos los índices han sido creados exitosamente!")
            print("📊 El rendimiento de las consultas debería mejorar significativamente.")
            
        except Exception as e:
            print(f"❌ Error al crear índices: {e}")
            print("Nota: Algunos índices pueden ya existir, esto es normal.")

if __name__ == '__main__':
    agregar_indices()
