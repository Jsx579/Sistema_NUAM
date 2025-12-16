# Prototipo/csv_processor.py
"""
Procesador de Carga Masiva CSV
Implementa HUN-107, HUN-108, HUN-110 del Product Backlog
"""
import csv
import logging
from decimal import Decimal, InvalidOperation
from datetime import datetime
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Calificacion, Factor, Log, ArchivoCarga
from .validators import CalificacionValidator

logger = logging.getLogger(__name__)


class CSVProcessor:
    """Procesador de archivos CSV para calificaciones"""
    
    # Campos esperados en el CSV (según Tipos-de-Datos-Nuam.xlsx)
    CAMPOS_ESPERADOS = [
        'EJERCICIO', 'MERCADO', 'NEMO', 'FEC_PAGO', 'SEC_EVE', 'DESCRIPCION',
        'VALOR_HISTORICO', 'ANIOS_TRIBUTACION',
        # 29 Factores (F8 a F37)
        'F8', 'F9', 'F10', 'F11', 'F12', 'F13', 'F14', 'F15', 'F16',
        'F17', 'F18', 'F19', 'F20', 'F21', 'F22', 'F23', 'F24', 'F25',
        'F26', 'F27', 'F28', 'F29', 'F30', 'F31', 'F32', 'F33', 'F34',
        'F35', 'F36', 'F37'
    ]
    
    def __init__(self, archivo, usuario, validar_solo=False):
        self.archivo = archivo
        self.usuario = usuario
        self.validar_solo = validar_solo
        self.errores = []
        self.registros_procesados = 0
        self.registros_exitosos = 0
        self.registros_fallidos = 0
        self.registros_actualizados = 0
        self.registros_insertados = 0
    
    def procesar(self):
        """
        Procesar archivo CSV completo
        Returns: dict con resultados
        """
        try:
            # Leer archivo
            contenido = self.archivo.read().decode('utf-8')
            lineas = contenido.splitlines()
            reader = csv.DictReader(lineas)
            
            # Validar headers
            if not self._validar_headers(reader.fieldnames):
                return self._generar_reporte_error("Headers inválidos")
            
            # Procesar cada fila
            with transaction.atomic():
                for idx, fila in enumerate(reader, start=2):  # Start=2 porque la 1 es header
                    self.registros_procesados += 1
                    try:
                        self._procesar_fila(fila, idx)
                        self.registros_exitosos += 1
                    except Exception as e:
                        self.registros_fallidos += 1
                        self.errores.append(f"Línea {idx}: {str(e)}")
                        logger.error(f"Error en línea {idx}: {str(e)}")
                
                # Si es solo validación, hacer rollback
                if self.validar_solo:
                    transaction.set_rollback(True)
            
            return self._generar_reporte()
        
        except Exception as e:
            logger.error(f"Error procesando CSV: {str(e)}")
            return self._generar_reporte_error(str(e))
    
    def _validar_headers(self, headers):
        """Validar que el CSV tenga los headers correctos"""
        if not headers:
            self.errores.append("El archivo está vacío")
            return False
        
        headers_faltantes = set(self.CAMPOS_ESPERADOS) - set(headers)
        if headers_faltantes:
            self.errores.append(
                f"Faltan columnas requeridas: {', '.join(headers_faltantes)}"
            )
            return False
        
        return True
    
    def _procesar_fila(self, fila, numero_linea):
        """
        Procesar una fila del CSV
        Implementa HUN-110: Insert/Update por llave única
        """
        # Validar campos obligatorios
        self._validar_campos_obligatorios(fila, numero_linea)
        
        # Parsear datos
        datos_calificacion = self._parsear_calificacion(fila)
        datos_factores = self._parsear_factores(fila)
        
        # Llave única: ejercicio + mercado + nemo + secuencia_evento
        llave_unica = {
            'ejercicio': datos_calificacion['ejercicio'],
            'mercado': datos_calificacion['mercado'],
            'instrumento': datos_calificacion['instrumento'],
            'secuencia_evento': datos_calificacion['secuencia_evento']
        }
        
        # Buscar si existe (UPDATE o INSERT)
        try:
            calificacion = Calificacion.objects.get(**llave_unica)
            self._actualizar_calificacion(calificacion, datos_calificacion, datos_factores)
            self.registros_actualizados += 1
            metodo = 'UPDATE'
        except Calificacion.DoesNotExist:
            calificacion = self._crear_calificacion(datos_calificacion, datos_factores)
            self.registros_insertados += 1
            metodo = 'INSERT'
        
        # Crear log (HUN-110: Log de método)
        self._crear_log(calificacion, metodo, numero_linea)
    
    def _validar_campos_obligatorios(self, fila, numero_linea):
        """Validar que los campos obligatorios estén presentes"""
        campos_obligatorios = ['EJERCICIO', 'MERCADO', 'NEMO', 'SEC_EVE']
        faltantes = [campo for campo in campos_obligatorios if not fila.get(campo)]
        
        if faltantes:
            raise ValidationError(
                f"Campos obligatorios faltantes: {', '.join(faltantes)}"
            )
    
    def _parsear_calificacion(self, fila):
        """Parsear datos de Calificación desde CSV"""
        try:
            # Parsear fecha (formato DD-MM-YYYY según ejemplo)
            fecha_pago = None
            if fila.get('FEC_PAGO'):
                try:
                    fecha_pago = datetime.strptime(fila['FEC_PAGO'], '%d-%m-%Y').date()
                except ValueError:
                    # Intentar formato alternativo
                    fecha_pago = datetime.strptime(fila['FEC_PAGO'], '%Y-%m-%d').date()
            
            return {
                'ejercicio': int(fila['EJERCICIO']),
                'mercado': fila['MERCADO'],
                'instrumento': fila['NEMO'],  # NEMO es el instrumento
                'nemo': fila['NEMO'],
                'fecha_pago': fecha_pago,
                'secuencia_evento': fila['SEC_EVE'],
                'dividendo': fila.get('DESCRIPCION', ''),
                'tipo_sociedad': fila.get('TIPO_SOCIEDAD', ''),
                'valor_historico': Decimal(fila.get('VALOR_HISTORICO', '0') or '0'),
                'anios_tributacion': int(fila.get('ANIOS_TRIBUTACION', '0') or '0'),
                'origen': 'ARCHIVO',  # HUN-111: Origen
                'creado_por': self.usuario,
                'modificado_por': self.usuario
            }
        except (ValueError, InvalidOperation) as e:
            raise ValidationError(f"Error parseando calificación: {str(e)}")
    
    def _parsear_factores(self, fila):
        """Parsear factores desde CSV y validar"""
        factores = {}
        
        for i in range(8, 38):  # Factores 8 a 37
            campo = f'F{i}'
            campo_modelo = f'factor_{i}'
            
            # Obtener valor
            valor_str = fila.get(campo, '0') or '0'
            
            try:
                # Validar y convertir
                valor = CalificacionValidator.validar_factor_individual(
                    valor_str, campo
                )
                factores[campo_modelo] = valor
            except ValidationError as e:
                raise ValidationError(f"Factor {i}: {str(e)}")
        
        # Validar suma de factores 8-16 <= 1
        suma_factores = sum(
            factores[f'factor_{i}'] for i in range(8, 17)
        )
        
        if suma_factores > Decimal('1'):
            raise ValidationError(
                f"Suma de factores 8-16 ({suma_factores}) excede 1"
            )
        
        return factores
    
    def _crear_calificacion(self, datos_calificacion, datos_factores):
        """Crear nueva calificación con factores"""
        calificacion = Calificacion.objects.create(**datos_calificacion)
        Factor.objects.create(calificacion=calificacion, **datos_factores)
        return calificacion
    
    def _actualizar_calificacion(self, calificacion, datos_calificacion, datos_factores):
        """Actualizar calificación existente"""
        # Actualizar calificación
        for campo, valor in datos_calificacion.items():
            if campo not in ['creado_por']:  # No actualizar creado_por
                setattr(calificacion, campo, valor)
        calificacion.save()
        
        # Actualizar factores
        factores = calificacion.factores
        for campo, valor in datos_factores.items():
            setattr(factores, campo, valor)
        factores.save()
    
    def _crear_log(self, calificacion, metodo, numero_linea):
        """Crear registro de log (HUN-110)"""
        Log.objects.create(
            usuario=self.usuario,
            accion=f'CARGA_MASIVA_{metodo}',
            detalle_cambio=f'Línea {numero_linea}: {metodo} de calificación '
                          f'{calificacion.ejercicio}-{calificacion.mercado}-'
                          f'{calificacion.instrumento}-{calificacion.secuencia_evento}'
        )
    
    def _generar_reporte(self):
        """Generar reporte de procesamiento"""
        return {
            'success': True,
            'validar_solo': self.validar_solo,
            'registros_procesados': self.registros_procesados,
            'registros_exitosos': self.registros_exitosos,
            'registros_fallidos': self.registros_fallidos,
            'registros_insertados': self.registros_insertados,
            'registros_actualizados': self.registros_actualizados,
            'errores': self.errores[:100],  # Limitar a 100 errores
            'mensaje': self._generar_mensaje()
        }
    
    def _generar_reporte_error(self, mensaje_error):
        """Generar reporte de error"""
        return {
            'success': False,
            'validar_solo': self.validar_solo,
            'registros_procesados': self.registros_procesados,
            'registros_exitosos': 0,
            'registros_fallidos': self.registros_procesados,
            'errores': self.errores + [mensaje_error],
            'mensaje': f'Error: {mensaje_error}'
        }
    
    def _generar_mensaje(self):
        """Generar mensaje descriptivo"""
        if self.validar_solo:
            if self.errores:
                return f'Validación completada con {len(self.errores)} errores'
            return 'Validación exitosa. Archivo listo para procesar'
        
        return (f'Procesados: {self.registros_procesados}, '
                f'Exitosos: {self.registros_exitosos}, '
                f'Fallidos: {self.registros_fallidos}, '
                f'Insertados: {self.registros_insertados}, '
                f'Actualizados: {self.registros_actualizados}')


def procesar_archivo_csv(archivo, usuario, validar_solo=False):
    """
    Función auxiliar para procesar archivo CSV
    """
    processor = CSVProcessor(archivo, usuario, validar_solo)
    return processor.procesar()
