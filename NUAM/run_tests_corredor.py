#!/usr/bin/env python
"""
Script para ejecutar las pruebas de Corredor
Uso: python run_tests_corredor.py [opciones]
"""
import sys
import subprocess
import argparse


def run_tests(test_type='all', verbose=False, coverage=False):
    """Ejecutar las pruebas según el tipo especificado"""
    
    base_command = ['pytest', 'Prototipo/test_corredor.py']
    
    # Agregar verbosidad
    if verbose:
        base_command.append('-v')
    
    # Agregar cobertura
    if coverage:
        base_command.extend(['--cov=Prototipo', '--cov-report=html', '--cov-report=term'])
    
    # Seleccionar tipo de prueba
    if test_type == 'unit':
        base_command.append('Prototipo/test_corredor.py::TestCorredorViews')
        print("🧪 Ejecutando pruebas unitarias...")
    elif test_type == 'selenium':
        base_command.extend(['-m', 'selenium'])
        print("🌐 Ejecutando pruebas de Selenium...")
    elif test_type == 'js':
        base_command.append('Prototipo/test_corredor.py::TestCorredorJavaScript')
        print("📜 Ejecutando pruebas de JavaScript...")
    else:
        print("🚀 Ejecutando TODAS las pruebas...")
    
    # Ejecutar las pruebas
    try:
        result = subprocess.run(base_command, check=False)
        return result.returncode
    except FileNotFoundError:
        print("❌ Error: pytest no está instalado")
        print("Instala con: pip install pytest pytest-django selenium")
        return 1
    except Exception as e:
        print(f"❌ Error al ejecutar pruebas: {e}")
        return 1


def main():
    """Función principal"""
    parser = argparse.ArgumentParser(
        description='Ejecutar pruebas de funcionalidades de Corredor',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python run_tests_corredor.py                    # Todas las pruebas
  python run_tests_corredor.py --unit            # Solo pruebas unitarias
  python run_tests_corredor.py --selenium        # Solo pruebas de Selenium
  python run_tests_corredor.py --js              # Solo pruebas de JavaScript
  python run_tests_corredor.py -v --coverage     # Con verbosidad y cobertura
        """
    )
    
    parser.add_argument(
        '--unit',
        action='store_true',
        help='Ejecutar solo pruebas unitarias'
    )
    
    parser.add_argument(
        '--selenium',
        action='store_true',
        help='Ejecutar solo pruebas de Selenium'
    )
    
    parser.add_argument(
        '--js',
        action='store_true',
        help='Ejecutar solo pruebas de JavaScript'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Modo verbose (más detalles)'
    )
    
    parser.add_argument(
        '--coverage',
        action='store_true',
        help='Generar reporte de cobertura'
    )
    
    args = parser.parse_args()
    
    # Determinar tipo de prueba
    test_type = 'all'
    if args.unit:
        test_type = 'unit'
    elif args.selenium:
        test_type = 'selenium'
    elif args.js:
        test_type = 'js'
    
    # Ejecutar pruebas
    print("=" * 60)
    print("🧪 PRUEBAS DE CORREDOR - NUAM")
    print("=" * 60)
    print()
    
    exit_code = run_tests(
        test_type=test_type,
        verbose=args.verbose,
        coverage=args.coverage
    )
    
    print()
    print("=" * 60)
    if exit_code == 0:
        print("✅ Todas las pruebas pasaron exitosamente")
    else:
        print("❌ Algunas pruebas fallaron")
    print("=" * 60)
    
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
