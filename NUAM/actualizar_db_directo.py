#!/usr/bin/env python
"""
Script para actualizar la base de datos directamente con SQL
"""

import sqlite3
import os
from datetime import date

def conectar_db():
    """Conectar a la base de datos SQLite"""
    db_path = 'db.sqlite3'
    if not os.path.exists(db_path):
        print(f"❌ Base de datos no encontrada: {db_path}")
        return None
    
    try:
        conn = sqlite3.connect(db_path)
        return conn
    except Exception as e:
        print(f"❌ Error conectando a la base de datos: {str(e)}")
        return None

def verificar_tabla_existe(conn, tabla):
    """Verificar si una tabla existe"""
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tabla,))
    return cursor.fetchone() is not None

def obtener_columnas(conn, tabla):
    """Obtener las columnas de una tabla"""
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({tabla})")
    columnas = cursor.fetchall()
    return [col[1] for col in columnas]

def agregar_campo_si_no_existe(conn, tabla, campo, definicion):
    """Agregar un campo a la tabla si no existe"""
    columnas_existentes = obtener_columnas(conn, tabla)
    
    if campo not in columnas_existentes:
        try:
            cursor = conn.cursor()
            sql = f"ALTER TABLE {tabla} ADD COLUMN {campo} {definicion}"
            cursor.execute(sql)
            conn.commit()
            print(f"  ✅ Campo agregado: {campo}")
            return True
        except Exception as e:
            print(f"  ❌ Error agregando {campo}: {str(e)}")
            return False
    else:
        print(f"  ℹ️ Campo {campo} ya existe")
        return True

def actualizar_base_datos():
    """Actualizar la base de datos con los campos necesarios"""
    print("🗄️ ACTUALIZACIÓN DIRECTA DE BASE DE DATOS - NUAM")
    print("=" * 60)
    
    # Conectar a la base de datos
    conn = conectar_db()
    if not conn:
        return False
    
    tabla = 'Prototipo_calificacion'
    
    # Verificar que la tabla existe
    if not verificar_tabla_existe(conn, tabla):
        print(f"❌ Tabla {tabla} no encontrada")
        conn.close()
        return False
    
    print(f"✅ Tabla {tabla} encontrada")
    
    # Mostrar columnas actuales
    print("\n📋 Columnas actuales:")
    columnas_actuales = obtener_columnas(conn, tabla)
    for col in columnas_actuales:
        print(f"  - {col}")
    
    # Definir campos a agregar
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
    
    print(f"\n🔧 Agregando {len(campos_nuevos)} campos...")
    
    # Agregar cada campo
    campos_agregados = 0
    for campo, definicion in campos_nuevos.items():
        if agregar_campo_si_no_existe(conn, tabla, campo, definicion):
            campos_agregados += 1
    
    # Verificar estructura final
    print(f"\n✅ Verificando estructura final...")
    columnas_finales = obtener_columnas(conn, tabla)
    
    print(f"\n📊 Columnas finales ({len(columnas_finales)}):")
    for col in sorted(columnas_finales):
        print(f"  - {col}")
    
    # Crear algunos datos de ejemplo
    print(f"\n📊 Creando datos de ejemplo...")
    try:
        cursor = conn.cursor()
        
        # Verificar si ya hay datos
        cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
        count = cursor.fetchone()[0]
        
        if count == 0:
            # Insertar datos de ejemplo
            ejemplos = [
                (2024, 'AC', 'JEEP', '2024-01-15', '100000807', 'JEEP - DIVIDENDO ORDINARIO', 
                 1250.50000000, 0.0, 0.0, 0.0, 0.0, 0.0, 1.05000000, 1),
                (2024, 'AC', 'COPEC', '2024-02-20', '100000808', 'COPEC - DIVIDENDO ORDINARIO', 
                 6800.00000000, 0.0, 0.0, 0.0, 0.0, 0.0, 1.03000000, 1)
            ]
            
            for ejemplo in ejemplos:
                try:
                    cursor.execute(f"""
                        INSERT INTO {tabla} 
                        (ejercicio, mercado, nemotecnico, fec_pago, sec_eve, descripcion,
                         f8_monto, f9_monto, f10_monto, f11_monto, f12_rex, f13_rex,
                         factor_actualizacion, usuario_creador_id)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, ejemplo)
                    print(f"  ✅ Creado registro: {ejemplo[2]}")
                except Exception as e:
                    print(f"  ⚠️ Error creando {ejemplo[2]}: {str(e)}")
            
            conn.commit()
        else:
            print(f"  ℹ️ Ya existen {count} registros en la tabla")
    
    except Exception as e:
        print(f"  ❌ Error creando datos de ejemplo: {str(e)}")
    
    conn.close()
    
    print(f"\n🎉 Actualización completada!")
    print(f"✅ {campos_agregados} campos procesados")
    print(f"✅ Base de datos actualizada correctamente")
    
    return True

if __name__ == '__main__':
    success = actualizar_base_datos()
    exit(0 if success else 1)