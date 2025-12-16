from .models import Factor, Calificacion
from decimal import Decimal

# Lista de nombres de factores, basándonos en tu CSV (Factores 8 al 37, 29 en total)
NOMBRES_FACTORES = [f"Factor {i}" for i in range(8, 38)]
FACTORES_CRITICOS = range(8, 20) 
FACTORES_LIBRES = range(20, 38) 

NOMBRES_FACTORES_COMPLETOS = {
    "Factor 08": "No Constitutiva de Renta No Acogida a Impto.",
    "Factor 09": "Impto. 1ra Categ. Afecto Gl. Comp. Con Devolución",
    "Factor 10": "Impuesto Tasa Adicional Exento Art. 21",
    "Factor 11": "Incremento Impuesto 1ra Categoría",
    "Factor 12": "Impto. 1ra Categ. Afecto Gl. Comp. Sin Devolución",
    "Factor 13": "Impto. 1ra Categ. Afecto Gl. Comp. Sin Devolución",
    "Factor 14": "Impto. 1ra Categ. Exento Gl. Comp. Sin Devolución",
    "Factor 15": "Créditos pro Impuestos Externos",
    "Factor 16": "No Constitutiva de Renta Acogido a Impto.",
    "Factor 17": "No Constitutiva de Renta Devolución de Capital Art.17",
    "Factor 18": "Rentas Exentas de Impto. GC Y/O Impto Adicional",
    "Factor 19A": "Ingreso no Constitutiva de Renta",
    "Factor 20": "Sin Derecho a Devolución",
    "Factor 21": "Con Derecho a Devolución",
    "Factor 22": "Sin Derecho a Devolución",
    "Factor 23": "Con Derecho a Devolución",
    "Factor 24": "Sin Derecho a Devolución",
    "Factor 25": "Con Derecho a Devolución",
    "Factor 26": "Sin Derecho a Devolución",
    "Factor 27": "Con Derecho a Devolución",
    "Factor 28": "Crédito por IPE",
    "Factor 29": "Sin Derecho a Devolución",
    "Factor 30": "Con Derecho a Devolución",
    "Factor 31": "Sin Derecho a Devolución",
    "Factor 32": "Con Derecho a Devolución",
    "Factor 33": "Crédito por IPE",
    "Factor 34": "Cred. Por Impto. Tasa Adicional. Ex Art. 21 LIR",
    "Factor 35": "Tasa Efectiva Del Cred. Del FUNT (TEF)",
    "Factor 36": "Tasa Efectiva Del Cred. Del FUNT (TEIX)",
    "Factor 37": "Devolucion de Capital Art. 17 Num 7 LIR",
}

# 🔍 Para verificar:
# print(f"Total de factores: {len(NOMBRES_FACTORES)}")  # Debe ser 29
# print(f"Primer factor: {NOMBRES_FACTORES[0]}")        # Debe ser "Factor 8"
# print(f"Último factor: {NOMBRES_FACTORES[-1]}")       # Debe ser "Factor 36"


def inicializar_factores(calificacion_instance: Calificacion):
    """
    Crea los 30 factores tributarios enlazados a una Calificación recién creada.
    
    Args:
        calificacion_instance: Instancia de Calificacion a la que se enlazarán los factores
        
    Raises:
        ValueError: Si el número de factores no es exactamente 30
    """
    
    # Verificación de seguridad
    total_factores = len(NOMBRES_FACTORES)
    print(f"🔍 Verificando: Se van a crear {total_factores} factores")
    
    if total_factores != 30:
        raise ValueError(
            f"ERROR: NOMBRES_FACTORES tiene {total_factores} elementos, esperados 30"
        )
    
    # Crear lista de factores
    factores_a_crear = []
    for nombre_factor in NOMBRES_FACTORES:
        Factor.objects.create(
            calificacion=calificacion_instance,
            nombre=nombre_factor,
            valor=Decimal('0.00000000') # Valor inicial
        )
    
    # Crear todos los factores en una sola operación (más eficiente)
    Factor.objects.bulk_create(factores_a_crear)
    
    # Verificar que se crearon correctamente
    factores_creados = Factor.objects.filter(calificacion=calificacion_instance).count()
    print(f"✓ Factores creados en DB: {factores_creados}")
    
    if factores_creados != 30:
        raise ValueError(
            f"ERROR: Se crearon {factores_creados} factores, esperados 30"
        )


def validar_suma_factores(formset):
    """
    Suma los valores de Factor 8 a Factor 19 (índices 7 a 18).
    Devuelve Decimal exacto.
    """
    suma = Decimal('0')

    for idx, form in enumerate(formset.forms):
        if 7 <= idx <= 18:  # Factor 8 a 19
            valor = form.cleaned_data.get('valor')
            if valor is None:
                valor = Decimal('0')
            try:
                suma += Decimal(valor)
            except:
                suma += Decimal('0')

    return suma


def obtener_nombre_completo_factor(nombre_corto: str) -> str:
    """
    Obtiene el nombre descriptivo completo de un factor.
    
    Args:
        nombre_corto: Nombre corto del factor (ej: "Factor 8")
        
    Returns:
        str: Nombre completo descriptivo o el nombre corto si no se encuentra
        
    Example:
        >>> obtener_nombre_completo_factor("Factor 8")
        "No Constitutiva de Renta No Acogido a Impto."
    """
    return NOMBRES_FACTORES_COMPLETOS.get(nombre_corto, nombre_corto)


def validar_factor_critico(numero_factor: int) -> bool:
    """
    Verifica si un factor es crítico (debe cumplir restricción de suma).
    
    Args:
        numero_factor: Número del factor (8-37)
        
    Returns:
        bool: True si es factor crítico, False si es libre
        
    Example:
        >>> validar_factor_critico(8)
        True
        >>> validar_factor_critico(20)
        False
    """
    return numero_factor in FACTORES_CRITICOS


def obtener_info_factores():
    """
    Retorna información estructurada sobre los factores.
    Útil para mostrar tooltips o ayuda contextual en el frontend.
    
    Returns:
        dict: Diccionario con información de factores críticos y libres
    """
    return {
        'factores_criticos': {
            'titulo': 'Factores Críticos (Suma ≤ 1.0)',
            'descripcion': 'La suma de estos factores no puede exceder 1.0',
            'rango': list(FACTORES_CRITICOS),
            'cantidad': len(list(FACTORES_CRITICOS))
        },
        'factores_libres': {
            'titulo': 'Factores Complementarios',
            'descripcion': 'Sin restricción de suma',
            'rango': list(FACTORES_LIBRES),
            'cantidad': len(list(FACTORES_LIBRES))
        },
        'total': len(NOMBRES_FACTORES)
    }


def calcular_estadisticas_factores(calificacion_id: int) -> dict:
    """
    Calcula estadísticas de los factores de una calificación.
    
    Args:
        calificacion_id: ID de la calificación
        
    Returns:
        dict: Diccionario con estadísticas calculadas
    """
    factores = Factor.objects.filter(calificacion_id=calificacion_id)
    
    suma_criticos = sum(
        f.valor for f in factores 
        if validar_factor_critico(int(f.nombre.replace('Factor ', '')))
    )
    
    suma_libres = sum(
        f.valor for f in factores 
        if not validar_factor_critico(int(f.nombre.replace('Factor ', '')))
    )
    
    return {
        'suma_criticos': suma_criticos,
        'suma_libres': suma_libres,
        'suma_total': suma_criticos + suma_libres,
        'cumple_restriccion': suma_criticos <= Decimal('1.0'),
        'margen_disponible': Decimal('1.0') - suma_criticos if suma_criticos <= Decimal('1.0') else Decimal('0'),
        'factores_con_valor': factores.exclude(valor=0).count(),
        'factores_sin_valor': factores.filter(valor=0).count()
    }


