# Prototipo/validators.py
"""
Validadores Reforzados para Calificaciones Tributarias
Implementa validaciones de seguridad robustas y prevención de ataques
"""
from decimal import Decimal, InvalidOperation
from django.core.exceptions import ValidationError
from django.utils.html import escape
import re
import datetime


class SecurityValidator:
    """Validador de seguridad para prevenir ataques"""
    
    # Patrones peligrosos
    SQL_INJECTION_PATTERNS = [
        r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)",
        r"(--|#|/\*|\*/)",
        r"(\bOR\b.*=.*\bOR\b)",
        r"(\bAND\b.*=.*\bAND\b)",
        r"(;|\||&)"
    ]
    
    XSS_PATTERNS = [
        r"<script[^>]*>.*?</script>",
        r"javascript:",
        r"on\w+\s*=",
        r"<iframe[^>]*>.*?</iframe>",
        r"<object[^>]*>.*?</object>",
        r"<embed[^>]*>.*?</embed>"
    ]
    
    @staticmethod
    def validar_entrada_segura(valor, campo_nombre):
        """Validar que la entrada no contenga código malicioso"""
        if not valor:
            return valor
        
        valor_str = str(valor).strip()
        
        # Validar longitud máxima
        if len(valor_str) > 1000:
            raise ValidationError(f"{campo_nombre}: Excede la longitud máxima permitida (1000 caracteres)")
        
        # Detectar SQL Injection
        for pattern in SecurityValidator.SQL_INJECTION_PATTERNS:
            if re.search(pattern, valor_str, re.IGNORECASE):
                raise ValidationError(f"{campo_nombre}: Contiene patrones no permitidos por seguridad")
        
        # Detectar XSS
        for pattern in SecurityValidator.XSS_PATTERNS:
            if re.search(pattern, valor_str, re.IGNORECASE):
                raise ValidationError(f"{campo_nombre}: Contiene código no permitido por seguridad")
        
        # Escapar HTML por seguridad
        return escape(valor_str)
    
    @staticmethod
    def validar_archivo_seguro(file):
        """Validar que el archivo sea seguro"""
        if not file:
            raise ValidationError("Archivo requerido")
        
        # Validar extensión permitida
        extensiones_permitidas = ['.csv', '.xlsx', '.xls']
        if not any(file.name.lower().endswith(ext) for ext in extensiones_permitidas):
            raise ValidationError("Tipo de archivo no permitido. Solo CSV, XLSX, XLS")
        
        # Validar tamaño (máximo 5MB)
        if file.size > 5 * 1024 * 1024:
            raise ValidationError("Archivo excede el tamaño máximo de 5MB")
        
        # Validar nombre del archivo
        if re.search(r'[<>:"/\\|?*]', file.name):
            raise ValidationError("Nombre de archivo contiene caracteres no permitidos")
        
        return True


class CalificacionValidator:
    """Validador para calificaciones y factores"""
    
    # Factores que deben sumar <= 1 (F8 a F16)
    FACTORES_SUMA = [
        'factor_8', 'factor_9', 'factor_10', 'factor_11',
        'factor_12', 'factor_13', 'factor_14', 'factor_15', 'factor_16'
    ]
    
    @staticmethod
    def validar_suma_factores(factor_instance):
        """
        Validación crítica: Suma de factores 8-16 debe ser <= 1
        Según Tipos-de-Datos-Nuam.xlsx
        """
        suma = Decimal('0')
        factores_dict = {}
        
        # Obtener valores de los factores
        for campo in CalificacionValidator.FACTORES_SUMA:
            valor = getattr(factor_instance, campo, Decimal('0'))
            if valor is None:
                valor = Decimal('0')
            factores_dict[campo] = valor
            suma += valor
        
        if suma > Decimal('1'):
            raise ValidationError(
                f'La suma de factores 8-16 ({suma}) excede el límite de 1. '
                f'Factores: {factores_dict}'
            )
        
        return True
    
    @staticmethod
    def validar_factor_individual(valor, campo_nombre):
        """Validar que un factor individual sea válido"""
        if valor is None:
            return Decimal('0')
        
        try:
            valor_decimal = Decimal(str(valor))
        except (InvalidOperation, ValueError, TypeError):
            raise ValidationError(
                f'{campo_nombre}: Valor inválido "{valor}". Debe ser un número decimal.'
            )
        
        # Validar rango
        if valor_decimal < 0:
            raise ValidationError(
                f'{campo_nombre}: No puede ser negativo. Valor: {valor_decimal}'
            )
        
        if valor_decimal > 1:
            raise ValidationError(
                f'{campo_nombre}: No puede ser mayor que 1. Valor: {valor_decimal}'
            )
        
        # Validar precisión (8 decimales máximo)
        if valor_decimal.as_tuple().exponent < -8:
            raise ValidationError(
                f'{campo_nombre}: Máximo 8 decimales permitidos. Valor: {valor_decimal}'
            )
        
        return valor_decimal
    
    @staticmethod
    def validar_calificacion_completa(calificacion, factores=None):
        """Validar una calificación completa con todos sus factores"""
        errores = []
        
        # Validar campos obligatorios de Calificación con seguridad
        if not calificacion.mercado:
            errores.append("Mercado es obligatorio")
        else:
            try:
                SecurityValidator.validar_entrada_segura(calificacion.mercado, "Mercado")
            except ValidationError as e:
                errores.append(str(e))
        
        if not calificacion.instrumento:
            errores.append("Instrumento es obligatorio")
        else:
            try:
                SecurityValidator.validar_entrada_segura(calificacion.instrumento, "Instrumento")
            except ValidationError as e:
                errores.append(str(e))
        
        if not calificacion.ejercicio:
            errores.append("Ejercicio es obligatorio")
        else:
            # Validar que el ejercicio sea un año válido
            try:
                ejercicio_int = int(calificacion.ejercicio)
                año_actual = datetime.datetime.now().year
                if ejercicio_int < 2000 or ejercicio_int > año_actual + 5:
                    errores.append(f"Ejercicio debe estar entre 2000 y {año_actual + 5}")
            except (ValueError, TypeError):
                errores.append("Ejercicio debe ser un año válido")
        
        # Validar fecha de pago
        if calificacion.fecha_pago:
            if calificacion.fecha_pago > datetime.date.today():
                errores.append("La fecha de pago no puede ser futura")
        
        # Validar secuencia
        if hasattr(calificacion, 'secuencia') and calificacion.secuencia:
            if calificacion.secuencia < 1 or calificacion.secuencia > 999999:
                errores.append("Secuencia debe estar entre 1 y 999999")
        
        # Validar descripción si existe
        if hasattr(calificacion, 'descripcion') and calificacion.descripcion:
            try:
                SecurityValidator.validar_entrada_segura(calificacion.descripcion, "Descripción")
            except ValidationError as e:
                errores.append(str(e))
        
        # Validar factores si se proporcionan
        if factores:
            try:
                CalificacionValidator.validar_suma_factores(factores)
            except ValidationError as e:
                errores.append(str(e))
        
        if errores:
            raise ValidationError(errores)
        
        return True
    
    @staticmethod
    def validar_datos_usuario(datos):
        """Validar datos de usuario con seguridad reforzada"""
        errores = []
        
        # Validar email
        if 'email' in datos:
            email = datos['email']
            if not email:
                errores.append("Email es obligatorio")
            else:
                # Validar formato de email
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if not re.match(email_pattern, email):
                    errores.append("Formato de email inválido")
                
                # Validar seguridad
                try:
                    SecurityValidator.validar_entrada_segura(email, "Email")
                except ValidationError as e:
                    errores.append(str(e))
        
        # Validar nombre
        if 'nombre' in datos:
            nombre = datos['nombre']
            if not nombre:
                errores.append("Nombre es obligatorio")
            else:
                if len(nombre) < 2:
                    errores.append("Nombre debe tener al menos 2 caracteres")
                if len(nombre) > 100:
                    errores.append("Nombre no puede exceder 100 caracteres")
                
                # Solo letras, espacios y algunos caracteres especiales
                if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\-\.]+$', nombre):
                    errores.append("Nombre contiene caracteres no permitidos")
        
        # Validar contraseña
        if 'password' in datos:
            password = datos['password']
            if password:
                if len(password) < 8:
                    errores.append("Contraseña debe tener al menos 8 caracteres")
                if len(password) > 128:
                    errores.append("Contraseña no puede exceder 128 caracteres")
                
                # Validar complejidad
                if not re.search(r'[A-Z]', password):
                    errores.append("Contraseña debe contener al menos una mayúscula")
                if not re.search(r'[a-z]', password):
                    errores.append("Contraseña debe contener al menos una minúscula")
                if not re.search(r'\d', password):
                    errores.append("Contraseña debe contener al menos un número")
        
        if errores:
            raise ValidationError(errores)
        
        return True


def validar_archivo_csv(file):
    """Validar archivo CSV antes de procesarlo"""
    # Validar extensión
    if not file.name.endswith('.csv'):
        raise ValidationError('El archivo debe ser CSV')
    
    # Validar tamaño (máximo 10MB)
    if file.size > 10 * 1024 * 1024:
        raise ValidationError('El archivo excede el tamaño máximo de 10MB')
    
    return True
