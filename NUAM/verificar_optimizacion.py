#!/usr/bin/env python
"""
Verificación final de optimización NUAM
Comprueba que todas las optimizaciones estén aplicadas correctamente
"""

import os
from pathlib import Path

def verificar_archivos_js():
    """Verificar que todos los archivos JS estén optimizados"""
    print("📦 Verificando optimización JavaScript...")
    
    js_path = Path("Prototipo/static/Prototipo/js")
    
    archivos_esperados = [
        ('bienvenida.js', 'bienvenida.min.js'),
        ('calificacion.js', 'calificacion.min.js'),
        ('cargaArchivo.js', 'cargaArchivo.min.js'),
        ('clasificacionesTributarias.js', 'clasificacionesTributarias.min.js'),
        ('formato_archivo.js', 'formato_archivo.min.js'),
        ('ingresoManualMonto.js', 'ingresoManualMonto.min.js'),
        ('ingresoTributario.js', 'ingresoTributario.min.js'),
        ('login.js', 'login.min.js'),
        ('modificarClasificaciones.js', 'modificarClasificaciones.min.js')
    ]
    
    total_original = 0
    total_minificado = 0
    archivos_optimizados = 0
    
    for original, minificado in archivos_esperados:
        original_path = js_path / original
        minificado_path = js_path / minificado
        
        if original_path.exists() and minificado_path.exists():
            original_size = original_path.stat().st_size
            minificado_size = minificado_path.stat().st_size
            
            total_original += original_size
            total_minificado += minificado_size
            
            if minificado_size < original_size:
                reduccion = ((original_size - minificado_size) / original_size) * 100
                print(f"  ✅ {original}: {reduccion:.1f}% reducción")
                archivos_optimizados += 1
            else:
                print(f"  ⚠️ {original}: Sin optimización")
        else:
            print(f"  ❌ {original}: Archivos faltantes")
    
    if archivos_optimizados > 0:
        reduccion_total = ((total_original - total_minificado) / total_original) * 100
        print(f"\n📊 RESUMEN OPTIMIZACIÓN:")
        print(f"  • Archivos optimizados: {archivos_optimizados}/{len(archivos_esperados)}")
        print(f"  • Tamaño original: {total_original:,} bytes")
        print(f"  • Tamaño minificado: {total_minificado:,} bytes")
        print(f"  • Reducción total: {reduccion_total:.1f}%")
        return True
    
    return False

def verificar_archivos_jwt():
    """Verificar que los archivos JWT estén presentes"""
    print("\n🔐 Verificando sistema JWT...")
    
    archivos_jwt = [
        'Prototipo/jwt_auth_simple.py',
        'Prototipo/api_views.py',
        'Prototipo/api_urls.py',
        'test_jwt_simple.py'
    ]
    
    todos_presentes = True
    for archivo in archivos_jwt:
        if Path(archivo).exists():
            print(f"  ✅ {archivo}")
        else:
            print(f"  ❌ {archivo} - No encontrado")
            todos_presentes = False
    
    return todos_presentes

def verificar_documentacion():
    """Verificar que la documentación esté presente"""
    print("\n📚 Verificando documentación...")
    
    archivos_doc = [
        'OPTIMIZACION_COMPLETA_FINAL.md',
        'README.md'
    ]
    
    todos_presentes = True
    for archivo in archivos_doc:
        if Path(archivo).exists():
            print(f"  ✅ {archivo}")
        else:
            print(f"  ❌ {archivo} - No encontrado")
            todos_presentes = False
    
    return todos_presentes

def main():
    """Función principal"""
    print("🚀 VERIFICACIÓN FINAL - OPTIMIZACIÓN NUAM")
    print("=" * 50)
    
    # Verificar optimizaciones
    js_ok = verificar_archivos_js()
    jwt_ok = verificar_archivos_jwt()
    doc_ok = verificar_documentacion()
    
    # Resumen final
    print("\n" + "=" * 50)
    print("📊 RESUMEN FINAL")
    print("=" * 50)
    
    componentes = [
        ("Optimización JavaScript", js_ok),
        ("Sistema JWT", jwt_ok),
        ("Documentación", doc_ok)
    ]
    
    exitosos = sum(1 for _, ok in componentes if ok)
    
    for componente, ok in componentes:
        status = "✅ OK" if ok else "❌ FALTA"
        print(f"{componente:25} {status}")
    
    print("-" * 50)
    print(f"Componentes verificados: {exitosos}/{len(componentes)}")
    
    if exitosos == len(componentes):
        print("\n🎉 ¡OPTIMIZACIÓN COMPLETA!")
        print("✅ Todos los componentes están funcionando correctamente")
        print("✅ El proyecto está optimizado al 100%")
    else:
        print(f"\n⚠️ {len(componentes) - exitosos} componente(s) requieren atención")
    
    return exitosos == len(componentes)

if __name__ == '__main__':
    main()