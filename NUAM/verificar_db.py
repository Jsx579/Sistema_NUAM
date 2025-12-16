#!/usr/bin/env python
"""
Script para verificar y crear la estructura de base de datos
"""

import sqlite3
import os

def verificar_base_datos():
    """Verificar el estado actual de la base de datos"""
    print("🔍 VERIFICACIÓN DE BASE DE DATOS - NUAM")
    print("=" * 50)
    
    db_path = 'db.sqlite3'
    
    if not os.path.exists(db_path):
        print(f"❌ Base de datos no encontrada: {db_path}")
        return False
    
    print(f"✅ Base de datos encontrada: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Listar todas las tablas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tablas = cursor.fetchall()
        
        print(f"\n📋 Tablas encontradas ({len(tablas)}):")
        for tabla in tablas:
            print(f"  - {tabla[0]}")
        
        # Buscar tablas relacionadas con Prototipo
        tablas_prototipo = [t[0] for t in tablas if 'prototipo' in t[0].lower()]
        
        if tablas_prototipo:
            print(f"\n📊 Tablas de Prototipo:")
            for tabla in tablas_prototipo:
                print(f"  - {tabla}")
                
                # Mostrar estructura de cada tabla
                cursor.execute(f"PRAGMA table_info({tabla})")
                columnas = cursor.fetchall()
                
                print(f"    Columnas ({len(columnas)}):")
                for col in columnas:
                    print(f"      - {col[1]} ({col[2]})")
                    
                # Si es la tabla de calificaciones, mostrar algunos datos
                if 'calificacion' in tabla.lower():
                    cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
                    count = cursor.fetchone()[0]
                    print(f"    Registros: {count}")
        else:
            print("❌ No se encontraron tablas de Prototipo")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error verificando base de datos: {str(e)}")
        return False

if __name__ == '__main__':
    verificar_base_datos()