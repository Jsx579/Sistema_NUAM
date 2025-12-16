from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from .forms import LoginForm , AdministradorUsuarioForm , CalificacionForm, get_calificacion_creation_formset, FactorFormSet, FactorForm, modelformset_factory
from .models import Rol, Log, Calificacion, Factor
from django.db.models import Q
from .decorators import role_required 
from Prototipo.models import UsuarioFinal 
from django.contrib.auth.hashers import check_password ,make_password
from django.db import transaction
from decimal import Decimal, InvalidOperation
from django.contrib import messages
import csv
from .utils import NOMBRES_FACTORES, validar_suma_factores, inicializar_factores
import logging
from django.db import transaction, IntegrityError
logger = logging.getLogger(__name__)
from django.http import JsonResponse
from django.forms import modelformset_factory 
from django.core.paginator import Paginator





# Create your views here.

def bienvenida(request):
    return render(request, 'bienvenida.html')

def home(request):
    return render(request, 'Prototipo/index.html')

def inicioSesion(request):
    return render(request, 'inicioSesion.html')


def cargaArchivo(request):
    return render(request, 'Prototipo/cargaArchivo.html')

@login_required
def clasificacionesTributarias(request):
    # Obtener parámetros de filtro
    mercado = request.GET.get('mercado', '')
    origen = request.GET.get('origen', '')
    corredor = request.GET.get('corredor', '')
    periodo = request.GET.get('periodoComercial', '')
    calificacion_pendiente = request.GET.get('calificacionPendiente', '') == 'on'
    
    # Construir query optimizada con select_related y prefetch_related
    calificaciones = Calificacion.objects.select_related(
        'usuario_creador'
    ).prefetch_related(
        'factor_set'
    ).only(
        'id', 'instrumento', 'ejercicio', 'mercado', 'estado', 
        'fecha_pago', 'descripcion', 'secuencia', 'fecha_creacion',
        'usuario_creador__nombre', 'usuario_creador__email'
    )
    
    # Aplicar filtros
    if mercado:
        calificaciones = calificaciones.filter(mercado=mercado)
    
    if origen:
        calificaciones = calificaciones.filter(origen=origen)
    
    if periodo:
        calificaciones = calificaciones.filter(ejercicio=periodo)
    
    if calificacion_pendiente:
        calificaciones = calificaciones.filter(
            Q(estado='Pendiente') | Q(estado='Borrador')
        )
    
    # Ordenar por fecha de creación descendente
    calificaciones = calificaciones.order_by('-fecha_creacion')
    
    # Paginación ANTES de procesar factores (más eficiente)
    paginator = Paginator(calificaciones, 10)
    page_number = request.GET.get('page', 1)
    
    # Validar número de página
    try:
        page_number = int(page_number)
        if page_number < 1:
            page_number = 1
    except (ValueError, TypeError):
        page_number = 1
    
    page_obj = paginator.get_page(page_number)
    
    # Agregar factores solo a las calificaciones de la página actual
    calificaciones_con_factores = []
    for cal in page_obj:
        # Obtener factores de la calificación (ya están en caché por prefetch_related)
        factores_dict = {}
        for factor in cal.factor_set.all():
            # Extraer número del factor (ej: "Factor 8" -> 8)
            try:
                num_factor = int(factor.nombre.split()[-1])
                factores_dict[f'factor_{num_factor:02d}'] = factor.valor
            except (ValueError, IndexError):
                pass
        
        # Agregar factores como atributos del objeto
        for i in range(8, 38):
            setattr(cal, f'factor_{i:02d}', factores_dict.get(f'factor_{i:02d}', Decimal('0.00000000')))
        
        calificaciones_con_factores.append(cal)
    
    # Actualizar page_obj con las calificaciones procesadas
    page_obj.object_list = calificaciones_con_factores
    
    context = {
        'calificaciones': page_obj,
        'mercado': mercado,
        'origen': origen,
        'corredor': corredor,
        'periodo': periodo,
        'calificacion_pendiente': calificacion_pendiente,
        'total_registros': paginator.count,
    }
    
    return render(request, 'Prototipo/ClasificacionesTributarias.html', context)

def ingresoTributaria(request):
    return render(request, 'Prototipo/ingresoTributaria.html')

def inicioSesionAuditor(request):
    return render(request, 'inicioSesionAuditor.html')

def inicioSesionCorredor(request):
    return render(request, 'inicioSesionCorredor.html')

def registroUsuario(request):
    return render(request, 'registroUsuario.html')

def registroAuditor(request):
    return render(request, 'registroAuditor.html')

def registroCorredor(request):
    return render(request, 'registroCorredor.html')

def visualizarTributaria(request):
    # Obtener parámetros de filtro
    mercado = request.GET.get('mercado', 'ACCIONES')
    origen = request.GET.get('origen', '')
    periodo = request.GET.get('periodo', '')
    calificacion_pendiente = request.GET.get('calificacionPendiente', '') == 'on'
    
    # Construir query con prefetch de factores
    calificaciones = Calificacion.objects.select_related('usuario_creador').prefetch_related('factor_set').all()
    
    # Aplicar filtros
    if mercado:
        calificaciones = calificaciones.filter(mercado=mercado)
    
    if origen:
        calificaciones = calificaciones.filter(origen=origen)
    
    if periodo:
        calificaciones = calificaciones.filter(ejercicio=periodo)
    
    if calificacion_pendiente:
        # Filtrar calificaciones pendientes (estado Pendiente o Borrador)
        calificaciones = calificaciones.filter(
            Q(estado='Pendiente') | Q(estado='Borrador')
        )
    
    # Ordenar por fecha de creación descendente
    calificaciones = calificaciones.order_by('-fecha_creacion')
    
    # Agregar factores a cada calificación
    calificaciones_con_factores = []
    for cal in calificaciones:
        # Obtener factores de la calificación
        factores_dict = {}
        for factor in cal.factor_set.all():
            # Extraer número del factor (ej: "Factor 29" -> 29)
            try:
                num_factor = int(factor.nombre.split()[-1])
                factores_dict[f'factor_{num_factor:02d}'] = factor.valor
            except (ValueError, IndexError):
                pass
        
        # Agregar factores como atributos del objeto
        for i in range(8, 38):
            setattr(cal, f'factor_{i:02d}', factores_dict.get(f'factor_{i:02d}', Decimal('0.00000000')))
        
        calificaciones_con_factores.append(cal)
    
    # Paginación
    paginator = Paginator(calificaciones_con_factores, 20)  # 20 registros por página
    page_number = request.GET.get('page', 1)
    
    # Validar número de página
    try:
        page_number = int(page_number)
        if page_number < 1:
            page_number = 1
    except (ValueError, TypeError):
        page_number = 1
    
    page_obj = paginator.get_page(page_number)
    
    context = {
        'calificaciones': page_obj,
        'mercado': mercado,
        'origen': origen,
        'periodo': periodo,
        'calificacion_pendiente': calificacion_pendiente,
        'total_registros': paginator.count,
    }
    
    return render(request, 'Prototipo/visualizacionTributaria.html', context)

def modificarClasificaciones(request):
    from django.core.cache import cache
    
    # Obtener parámetros de búsqueda y filtros
    query = request.GET.get('q', '').strip()
    mercado = request.GET.get('mercado', '')
    estado = request.GET.get('estado', '')
    ejercicio = request.GET.get('ejercicio', '')
    
    # Intentar obtener estadísticas del caché
    cache_key = 'calificaciones_stats'
    stats = cache.get(cache_key)
    
    if stats is None:
        # Calcular estadísticas usando aggregate (más eficiente)
        from django.db.models import Count, Q
        stats_query = Calificacion.objects.aggregate(
            total=Count('id'),
            completas=Count('id', filter=Q(estado='Completa')),
            pendientes=Count('id', filter=Q(estado='Pendiente')),
            rechazadas=Count('id', filter=Q(estado='Rechazada'))
        )
        stats = {
            'completas': stats_query['completas'],
            'pendientes': stats_query['pendientes'],
            'rechazadas': stats_query['rechazadas'],
        }
        # Guardar en caché por 5 minutos
        cache.set(cache_key, stats, 300)
    
    # Obtener calificaciones con optimización
    calificaciones = Calificacion.objects.select_related(
        'usuario_creador'
    ).only(
        'id', 'instrumento', 'ejercicio', 'mercado', 'estado', 
        'fecha_pago', 'descripcion', 'secuencia', 'fecha_creacion',
        'usuario_creador__nombre', 'usuario_creador__email'
    )
    
    # Aplicar filtros de búsqueda
    if query:
        calificaciones = calificaciones.filter(
            Q(instrumento__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(ejercicio__icontains=query) |
            Q(secuencia__icontains=query)
        )
    
    if mercado:
        calificaciones = calificaciones.filter(mercado=mercado)
    
    if estado:
        calificaciones = calificaciones.filter(estado=estado)
    
    if ejercicio:
        try:
            calificaciones = calificaciones.filter(ejercicio=int(ejercicio))
        except ValueError:
            pass
    
    # Ordenar por fecha de creación descendente
    calificaciones = calificaciones.order_by('-fecha_creacion')
    
    # Paginación
    paginator = Paginator(calificaciones, 15)
    page_number = request.GET.get('page', 1)
    
    # Validar número de página
    try:
        page_number = int(page_number)
        if page_number < 1:
            page_number = 1
    except (ValueError, TypeError):
        page_number = 1
    
    page_obj = paginator.get_page(page_number)
    
    context = {
        'calificaciones': page_obj,
        'total_registros': paginator.count,
        'stats': stats,
    }
    
    return render(request, 'Prototipo/modificarClasificaciones.html', context)

def reportes(request):
    return render(request, 'Prototipo/reporte.html')

def formato_archivo(request):
    """Vista para mostrar el formato del archivo de carga"""
    return render(request, 'Prototipo/formato_archivo.html')




def inicioSesion(request):
    # Si el usuario ya está autenticado, redirigir al dashboard
    if request.user.is_authenticated:
        return redirect('Bienvenida') 
        
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')

            try:
                # 1. Buscar el usuario por email
                usuario = UsuarioFinal.objects.select_related('rol').get(email=email) 
            except UsuarioFinal.DoesNotExist:
                return render(request, 'inicioSesion.html', {
                    'form': form, 
                    'error_message': 'Usuario o contraseña incorrectos.'
                })
            
            # 2. Verificar la contraseña
            if check_password(password, usuario.password):
                # Esto establece la sesión y hace que request.user sea el objeto UsuarioFinal
                usuario.backend = 'django.contrib.auth.backends.ModelBackend' 
                login(request, usuario)
                
                # *** GENERAR LOG ***
                rol_nombre = usuario.rol.nombre if usuario.rol else 'Sin Rol'
                Log.objects.create(
                    usuario=usuario,
                    accion='Inicio de Sesión Exitoso',
                    detalle_cambio=f'Usuario {usuario.nombre} ({rol_nombre}) ha iniciado sesión.'
                )

                # 3. Redirección basada en el Rol
                if rol_nombre == 'Administrador':
                    return redirect('PanelAdministrador')
                elif rol_nombre == 'Auditor':
                    return redirect('PanelAuditor') 
                elif rol_nombre == 'Corredor':
                    return redirect('PanelCorredor') 
                else:
                    return redirect('Clasificacion') 
            else:
                # Contraseña incorrecta
                return render(request, 'inicioSesion.html', {
                    'form': form, 
                    'error_message': 'Usuario o contraseña incorrectos.'
                })

        return render(request, 'inicioSesion.html', {'form': form})
    
    else:
        form = LoginForm()
        return render(request, 'inicioSesion.html', {'form': form})

# ----------------- Funcionalidad de Logout -----------------

@login_required 
def cerrarSesion(request):
    Log.objects.create(
        usuario=request.user, 
        accion='Cierre de Sesión Exitoso',
        detalle_cambio=f'El usuario {request.user.nombre} ha cerrado sesión.'
    )
    
    logout(request)
    return redirect('Bienvenida')


@role_required(allowed_roles=['Administrador'])
def panel_administrador(request):
    # Ahora request.user está disponible y es el objeto UsuarioFinal
    usuarios = UsuarioFinal.objects.all().order_by('rol__nombre', 'nombre')
    context = {'usuarios': usuarios}
    return render(request, 'Prototipo/panel_administrador.html', context)

@role_required(allowed_roles=['Auditor'])
def panel_auditor(request):
   
    TIPO_SOCIEDAD_PENDIENTE = 'S.A.' 
    TIPO_SOCIEDAD_APROBADA = 'LTDA.' 
    # ----------------------------------------------------------------------

    # 1. Obtener Calificaciones Pendientes Recientes (Top 10)
    # Se usa tipo_sociedad para simular el filtro de estado='Pendiente'
    calificaciones_pendientes = Calificacion.objects.select_related('usuario_creador').filter(
        tipo_sociedad=TIPO_SOCIEDAD_PENDIENTE
    ).order_by('-fecha_creacion')[:10]
    
    # 2. Obtener Logs Recientes (Top 10)
    logs_recientes = Log.objects.select_related('usuario').order_by('-fecha_hora')[:10]

    # 3. Obtener Contadores para el Dashboard
    
    # Contador de Calificaciones por Revisar (simulando estado='Pendiente')
    calificaciones_por_revisar_count = Calificacion.objects.filter(
        tipo_sociedad=TIPO_SOCIEDAD_PENDIENTE
    ).count()
    
    # Contador de Calificaciones Aprobadas (simulando estado='Aprobada')
    calificaciones_aprobadas_count = Calificacion.objects.filter(
        tipo_sociedad=TIPO_SOCIEDAD_APROBADA
    ).count()
    
    logs_count = Log.objects.count()

    # 4. Contexto
    context = {
        'calificaciones_pendientes': calificaciones_pendientes,
        'logs_recientes': logs_recientes,
        'calificaciones_por_revisar_count': calificaciones_por_revisar_count,
        'calificaciones_aprobadas_count': calificaciones_aprobadas_count,
        'logs_count': logs_count,
    }

    # 5. Renderizar
    return render(request, 'Prototipo/panel_auditor.html', context)

@role_required(['Corredor', 'Administrador'])
def panel_corredor(request):
    """Panel para el Corredor y Administrador con filtros y paginación"""
    calificaciones_list = Calificacion.objects.filter(
        usuario_creador=request.user
    ).order_by('-fecha_creacion')
    
    # Aplicar filtros GET
    mercado = request.GET.get('mercado')
    ejercicio = request.GET.get('ejercicio')
    estado = request.GET.get('estado')
    query = request.GET.get('q')
    
    if mercado:
        calificaciones_list = calificaciones_list.filter(mercado=mercado)
    if ejercicio:
        calificaciones_list = calificaciones_list.filter(ejercicio=ejercicio)
    if estado:
        calificaciones_list = calificaciones_list.filter(estado=estado)
    if query:
        calificaciones_list = calificaciones_list.filter(
            Q(instrumento__icontains=query) | Q(descripcion__icontains=query)
        )
    
    # Contar pendientes
    total_pendientes = Calificacion.objects.filter(
        usuario_creador=request.user,
        estado='Pendiente'
    ).count()
    
    # Paginación
    paginator = Paginator(calificaciones_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'object_list': page_obj.object_list,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'años_ejercicio': range(2020, 2031),
        'total_pendientes': total_pendientes,
    }
    
    return render(request, 'Prototipo/panel_corredor.html', context)
    

#----------------- Funcionalidad de Administrador: Gestión de Usuarios -----------------
@role_required(allowed_roles=['Administrador'])
def usuario_crear(request):
    if request.method == 'POST':
        form = AdministradorUsuarioForm(request.POST)
        if form.is_valid():
            nuevo_usuario = form.save()
            
            # Log de Creación
            Log.objects.create(
                usuario=request.user, # Usamos request.user (el Admin logueado)
                accion='Creación de Usuario',
                detalle_cambio=f'Admin creó al usuario: {nuevo_usuario.nombre} ({nuevo_usuario.email}).'
            )
            return redirect('PanelAdministrador')
    else:
        form = AdministradorUsuarioForm()
        
    context = {'form': form, 'titulo': 'Crear Nuevo Usuario'}
    return render(request, 'Prototipo/usuario_form.html', context)

# Listar todos los usuarios
@role_required(allowed_roles=['Administrador'])
def panel_administrador(request):
    # 1. Base del QuerySet
    usuarios = UsuarioFinal.objects.all()
    # 2. Lógica de Filtros
    # --- Filtro por Rol ---
    filtro_rol = request.GET.get('rol')
    if filtro_rol and filtro_rol != 'Todos':
        usuarios = usuarios.filter(rol__nombre=filtro_rol) 

    # --- Filtro por Nombre/Email (Búsqueda de Texto) ---
    busqueda_texto = request.GET.get('q') 
    if busqueda_texto:
        usuarios = usuarios.filter(
            Q(nombre__icontains=busqueda_texto) | Q(email__icontains=busqueda_texto)
        )
    # 3. Ordenamiento (Se aplica al final)
    usuarios = usuarios.order_by('rol__nombre', 'nombre') 
    # 4. Contexto
    context = {
        'usuarios': usuarios,
        'roles_disponibles': ['Administrador', 'Corredor', 'Auditor'],
        'filtro_rol_activo': filtro_rol,
        'busqueda_texto_activo': busqueda_texto or '', 
    }
    return render(request, 'Prototipo/panel_administrador.html', context)

# Editar un usuario existente
@role_required(allowed_roles=['Administrador'])
def usuario_editar(request, id_usuario):
    # El campo PK en Django es 'id' por defecto, pero si usaste id_usuario, lo mantenemos por ahora
    usuario = get_object_or_404(UsuarioFinal, pk=id_usuario) 
    
    if request.method == 'POST':
        form = AdministradorUsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            
            Log.objects.create(
                usuario=request.user, # Usamos request.user
                accion='Edición de Usuario',
                detalle_cambio=f'Admin editó al usuario: {usuario.nombre} ({id_usuario}).'
            )
            return redirect('PanelAdministrador')
    else:
        form = AdministradorUsuarioForm(instance=usuario)
        
    context = {'form': form, 'titulo': f'Editar Usuario: {usuario.nombre}'}
    return render(request, 'Prototipo/usuario_form.html', context)

# Eliminar un usuario
@role_required(allowed_roles=['Administrador'])
def usuario_eliminar(request, id_usuario):
    if request.method == 'POST':
        usuario = get_object_or_404(UsuarioFinal, pk=id_usuario)
        
        # Validación: No permitir que el Admin se elimine a sí mismo
        if usuario.pk == request.user.pk:
            return redirect('PanelAdministrador') 

        usuario_nombre = usuario.nombre 
        usuario.delete()
        
        # Log de Eliminación
        Log.objects.create(
            usuario=request.user, # Usamos request.user
            accion='Eliminación de Usuario',
            detalle_cambio=f'Admin eliminó al usuario: {usuario_nombre} ({id_usuario}).'
        )
        return redirect('PanelAdministrador')
    return redirect('PanelAdministrador')



#----------------- Funcionalidad de Corredor y Administrador: Gestión de calificacion -----------------
@role_required(['Corredor', 'Administrador'])
def calificacion_crear_paso1(request):
    """
    Paso 1: Crea el registro inicial de Calificacion con datos básicos.
    """
    copiar_id = request.GET.get('copiar_id')
    initial_data = {}

    if copiar_id:
        try:
            calificacion_original = get_object_or_404(
                Calificacion, 
                pk=copiar_id, 
                usuario_creador=request.user
            )
            
            initial_data = {
                'mercado': calificacion_original.mercado,
                'instrumento': calificacion_original.instrumento,
                'descripcion': calificacion_original.descripcion,
                'fecha_pago': calificacion_original.fecha_pago,
                'secuencia': calificacion_original.secuencia,
                'dividendo': calificacion_original.dividendo,
                'valor_historico': calificacion_original.valor_historico,
                'factor_actualizacion': calificacion_original.factor_actualizacion,
                'ejercicio': calificacion_original.ejercicio,
                'aplica_isfut': calificacion_original.aplica_isfut,
                'tipo_sociedad': calificacion_original.tipo_sociedad,
                'origen': calificacion_original.origen,
                'observacion': calificacion_original.observacion,
            }
            messages.info(request, f"Copiando datos de la Calificación ID {copiar_id}")
            
        except Exception as e:
            logger.error(f"Error al copiar: {e}")
            messages.error(request, "El registro a copiar no existe o no le pertenece.")
            return redirect('PanelCorredor')

    if request.method == 'POST':
        print("=" * 50)
        print("POST DATA:", request.POST)
        print("=" * 50)
        
        form = CalificacionForm(request.POST)
        
        if form.is_valid():
            print("✓ Formulario válido")
            
            try:
                with transaction.atomic():
                    calificacion = form.save(commit=False)
                    calificacion.usuario_creador = request.user
                    calificacion.estado = 'Pendiente'
                    
                    print(f"Guardando calificación para usuario: {request.user.email}")
                    calificacion.save()
                    print(f"✓ Calificación guardada con ID: {calificacion.pk}")
                    
                    print("Inicializando 30 factores...")
                    inicializar_factores(calificacion)
                    print("✓ 30 factores creados")
                    
                    Log.objects.create(
                        usuario=request.user,
                        accion='Creación de Calificación (Paso 1)',
                        detalle_cambio=f'Calificación ID {calificacion.pk} - Instrumento: {calificacion.instrumento}'
                    )
                    print("✓ Log creado")
                    
                    messages.success(
                        request, 
                        f"✓ Calificación #{calificacion.pk} creada exitosamente. Continúe con el ingreso de factores."
                    )
                    
                    print(f"🚀 Redirigiendo a paso 2 con PK={calificacion.pk}")
                    print("=" * 50)
                    
                    return redirect('calificacion_crear_paso2', pk=calificacion.pk)
                    
            except IntegrityError as e:
                logger.error(f"Error de integridad: {e}")
                print(f"❌ ERROR DE INTEGRIDAD: {e}")
                messages.error(
                    request, 
                    "Ya existe una calificación con estos datos. Verifique Instrumento/Ejercicio/Secuencia."
                )
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ ERROR: {error_msg}")
                import traceback
                traceback.print_exc()
                print("=" * 50)
                
                logger.error(f"Error al crear calificación: {e}", exc_info=True)
                messages.error(request, f"Error al crear la calificación: {error_msg}")
        else:
            print("❌ Formulario inválido")
            print("Errores:", form.errors)
            print("=" * 50)
            
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            
            messages.error(request, "Por favor corrija los errores del formulario")
        
        calificacion_form = form
    else:
        calificacion_form = CalificacionForm(initial=initial_data)
    
    context = {
        'titulo': 'Nueva Calificación Tributaria - Paso 1/2',
        'calificacion_form': calificacion_form,
    }
    
    return render(request, 'Prototipo/calificacion_paso1.html', context)



# --------------------------------------------------------------------------------------------------

@role_required(['Corredor', 'Administrador'])
def calificacion_crear_paso2(request, pk):
    """
    Paso 2: Ingreso de los 30 factores tributarios.
    """
    print("=" * 50)
    print(f"PASO 2 - Calificación ID: {pk}")
    print(f"Método: {request.method}")
    print("=" * 50)
    
    # Obtener la calificación
    calificacion = get_object_or_404(
        Calificacion, 
        pk=pk, 
        usuario_creador=request.user
    )
    
    print(f"✓ Calificación encontrada: {calificacion.instrumento}")
    print(f"Estado actual: {calificacion.estado}")
    
    # Obtener los factores existentes
    queryset_factores = Factor.objects.filter(
        calificacion=calificacion
    ).order_by('id')
    
    total_factores = queryset_factores.count()
    print(f"✓ Factores encontrados: {total_factores}")
    
    if total_factores != 30:
        messages.error(
            request, 
            f"Error: Se esperaban 30 factores pero se encontraron {total_factores}"
        )
        return redirect('PanelCorredor')
    
    # Procesar POST
    if request.method == 'POST':
        print("POST recibido en Paso 2")
        
        # Crear el formset con los datos POST
        # IMPORTANTE: Con inlineformset_factory solo usa 'instance', NO 'queryset'
        formset = FactorFormSet(
            request.POST, 
            instance=calificacion
        )
        
        print(f"Formset is_valid: {formset.is_valid()}")
        
        if formset.is_valid():
            print("✓ Formset válido")
            
            try:
                with transaction.atomic():
                    print("Guardando factores...")
                    formset.save()
                    print("✓ Factores guardados")
                    
                    # Cambiar estado de la calificación
                    calificacion.estado = 'Completa'
                    calificacion.save()
                    print(f"✓ Estado cambiado a: {calificacion.estado}")
                    
                    # Registrar log
                    Log.objects.create(
                        usuario=request.user,
                        accion='Finalización de Calificación',
                        detalle_cambio=(
                            f'Calificación ID {calificacion.pk} completada. '
                            f'Instrumento: {calificacion.instrumento}, '
                            f'Ejercicio: {calificacion.ejercicio}'
                        )
                    )
                    print("✓ Log creado")
                    
                    messages.success(
                        request, 
                        f"✓ Calificación #{calificacion.pk} guardada exitosamente"
                    )
                    
                    print(f"🚀 Redirigiendo a Panel Corredor")
                    print("=" * 50)
                    
                    return redirect('PanelCorredor')
                    
            except Exception as e:
                print(f"❌ ERROR: {e}")
                import traceback
                traceback.print_exc()
                print("=" * 50)
                
                logger.error(f"Error al guardar factores: {e}", exc_info=True)
                messages.error(request, f"Error al guardar: {str(e)}")
        else:
            print("❌ Formset inválido")
            
            # Mostrar errores globales
            if formset.non_form_errors():
                print(f"Errores globales: {formset.non_form_errors()}")
                for error in formset.non_form_errors():
                    messages.error(request, str(error))
            
            # Mostrar errores por formulario
            for i, form in enumerate(formset):
                if form.errors:
                    print(f"Errores en form {i}: {form.errors}")
                    for field, errors in form.errors.items():
                        for error in errors:
                            messages.error(
                                request, 
                                f"Factor {i+8}: {field} - {error}"
                            )
            
            print("=" * 50)
        
        factor_formset = formset
    
    # Procesar GET
    else:
        print("GET request - Creando formset inicial")
        # IMPORTANTE: Con inlineformset_factory solo usa 'instance', NO 'queryset'
        factor_formset = FactorFormSet(
            instance=calificacion
        )
        print(f"✓ Formset creado con {len(factor_formset)} formularios")
        print("=" * 50)
    
    # Calcular suma actual de factores críticos (8-19)
    suma_actual = Decimal('0')
    for i, factor in enumerate(queryset_factores):
        if i < 12:  # Primeros 12 factores (8-19)
            suma_actual += factor.valor
    
    # Contexto para el template
    context = {
        'titulo': f'Ingreso de Factores - Calificación #{calificacion.pk}',
        'calificacion': calificacion,
        'factor_formset': factor_formset,
        'formset': factor_formset,
        'suma_actual': suma_actual,
        'suma_maxima': Decimal('1.0'),
        'factores_validados': range(8, 20),
        'es_edicion': False,
    }
    
    return render(request, 'Prototipo/calificacion_paso2_mejorado.html', context)

@role_required(['Corredor', 'Administrador'])
def calificacion_editar(request, pk):
    """
    Permite editar una calificación existente.
    Solo se puede editar si está en estado 'Pendiente' o 'Rechazada'.
    """
    calificacion = get_object_or_404(
        Calificacion,
        pk=pk,
        usuario_creador=request.user
    )
    
    # Validar que se puede editar
    if calificacion.estado not in ['Pendiente', 'Rechazada']:
        messages.error(
            request,
            f"No puede editar una calificación con estado '{calificacion.estado}'."
        )
        return redirect('PanelCorredor')
    
    if request.method == 'POST':
        # Editar datos básicos (Paso 1)
        form = CalificacionForm(request.POST, instance=calificacion)
        
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                    
                    # Si está rechazada, cambiar a pendiente
                    if calificacion.estado == 'Rechazada':
                        calificacion.estado = 'Pendiente'
                        calificacion.save()
                    
                    # Log
                    Log.objects.create(
                        usuario=request.user,
                        accion='Edición de Calificación (Paso 1)',
                        detalle_cambio=(
                            f'Calificación ID {calificacion.pk} '
                            f'({calificacion.instrumento}) editada.'
                        )
                    )
                    
                    messages.success(
                        request, 
                        f"✓ Calificación #{calificacion.pk} actualizada. Ahora puede editar los factores."
                    )
                    
                    # Redirigir a editar factores (Paso 2)
                    return redirect('calificacion_editar_paso2', pk=calificacion.pk)
                    
            except Exception as e:
                logger.error(f"Error al editar: {e}", exc_info=True)
                messages.error(request, f"Error al guardar: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = CalificacionForm(instance=calificacion)
    
    context = {
        'titulo': f'Editar Calificación: {calificacion.instrumento}',
        'calificacion_form': form,
        'calificacion': calificacion,
        'es_edicion': True,
    }
    
    return render(request, 'Prototipo/calificacion_paso1.html', context)


@role_required(['Corredor', 'Administrador'])
def calificacion_editar_paso2(request, pk):
    """
    Editar los factores de una calificación existente.
    """
    calificacion = get_object_or_404(
        Calificacion,
        pk=pk,
        usuario_creador=request.user
    )
    
    # Validar que se puede editar
    if calificacion.estado not in ['Pendiente', 'Rechazada']:
        messages.error(
            request,
            f"No puede editar una calificación con estado '{calificacion.estado}'."
        )
        return redirect('PanelCorredor')
    
    if request.method == 'POST':
        formset = FactorFormSet(request.POST, instance=calificacion)
        
        if formset.is_valid():
            try:
                with transaction.atomic():
                    formset.save()
                    
                    # Cambiar estado a Completa
                    calificacion.estado = 'Completa'
                    calificacion.save()
                    
                    # Log
                    Log.objects.create(
                        usuario=request.user,
                        accion='Edición de Calificación (Completa)',
                        detalle_cambio=(
                            f'Calificación ID {calificacion.pk} editada completamente. '
                            f'Instrumento: {calificacion.instrumento}'
                        )
                    )
                    
                    messages.success(
                        request, 
                        f"✓ Calificación #{calificacion.pk} actualizada exitosamente"
                    )
                    
                    return redirect('PanelCorredor')
                    
            except Exception as e:
                logger.error(f"Error al guardar factores: {e}", exc_info=True)
                messages.error(request, f"Error al guardar: {str(e)}")
        else:
            if formset.non_form_errors():
                for error in formset.non_form_errors():
                    messages.error(request, str(error))
            
            for i, form in enumerate(formset):
                if form.errors:
                    for field, errors in form.errors.items():
                        for error in errors:
                            messages.error(request, f"Factor {i+8}: {field} - {error}")
        
        factor_formset = formset
    else:
        factor_formset = FactorFormSet(instance=calificacion)
    
    # Calcular suma actual
    factores = Factor.objects.filter(calificacion=calificacion).order_by('id')
    suma_actual = sum(f.valor for i, f in enumerate(factores) if i < 12)
    
    context = {
        'titulo': f'Editar Factores - Calificación #{calificacion.pk}',
        'calificacion': calificacion,
        'factor_formset': factor_formset,
        'suma_actual': suma_actual,
        'suma_maxima': Decimal('1.0'),
        'factores_validados': range(8, 20),
        'es_edicion': True,
    }
    
    return render(request, 'Prototipo/calificacion_paso2.html', context)


@role_required(['Corredor', 'Administrador'])
def calificacion_editar_factores_f8_f13(request, pk):
    """
    Nueva vista para editar específicamente los factores F8-F13 de una calificación.
    Estos son campos directos del modelo Calificacion, no del modelo Factor.
    """
    calificacion = get_object_or_404(
        Calificacion,
        pk=pk,
        usuario_creador=request.user
    )
    
    # Validar que se puede editar
    if calificacion.estado not in ['Pendiente', 'Rechazada']:
        messages.error(
            request,
            f"No puede editar una calificación con estado '{calificacion.estado}'."
        )
        return redirect('ModificarClasificaciones')
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Actualizar campos F8-F13 directamente
                calificacion.f8_monto = Decimal(request.POST.get('f8_monto', '0') or '0')
                calificacion.f9_monto = Decimal(request.POST.get('f9_monto', '0') or '0')
                calificacion.f10_monto = Decimal(request.POST.get('f10_monto', '0') or '0')
                calificacion.f11_monto = Decimal(request.POST.get('f11_monto', '0') or '0')
                calificacion.f12_rex = Decimal(request.POST.get('f12_rex', '0') or '0')
                calificacion.f13_rex = Decimal(request.POST.get('f13_rex', '0') or '0')
                
                # Calcular suma total para logging
                suma_total = (calificacion.f8_monto + calificacion.f9_monto + 
                             calificacion.f10_monto + calificacion.f11_monto + 
                             calificacion.f12_rex + calificacion.f13_rex)
                
                # Cambiar estado a Completa si todos los campos están llenos
                if suma_total > 0:
                    calificacion.estado = 'Completa'
                
                calificacion.save()
                
                # Log de la acción
                Log.objects.create(
                    usuario=request.user,
                    accion='Edición Factores F8-F13',
                    detalle_cambio=(
                        f'Calificación ID {calificacion.pk} - Factores F8-F13 actualizados. '
                        f'Suma total: {suma_total}. '
                        f'F8: {calificacion.f8_monto}, F9: {calificacion.f9_monto}, '
                        f'F10: {calificacion.f10_monto}, F11: {calificacion.f11_monto}, '
                        f'F12: {calificacion.f12_rex}, F13: {calificacion.f13_rex}'
                    )
                )
                
                messages.success(
                    request,
                    f"✅ Factores F8-F13 actualizados exitosamente. Suma total: {suma_total}"
                )
                
                return redirect('ModificarClasificaciones')
                
        except (ValueError, InvalidOperation) as e:
            logger.error(f"Error de conversión en factores F8-F13: {e}")
            messages.error(request, "Error: Verifique que todos los valores sean números válidos.")
            
        except Exception as e:
            logger.error(f"Error al guardar factores F8-F13: {e}", exc_info=True)
            messages.error(request, f"Error al guardar los factores: {str(e)}")
    
    # Calcular suma actual para mostrar en el template
    suma_actual = (calificacion.f8_monto + calificacion.f9_monto + 
                   calificacion.f10_monto + calificacion.f11_monto + 
                   calificacion.f12_rex + calificacion.f13_rex)
    
    context = {
        'calificacion': calificacion,
        'suma_actual': suma_actual,
        'titulo': f'Editar Factores F8-F13 - Calificación #{calificacion.pk}',
    }
    
    return render(request, 'Prototipo/calificacion_editar_factores.html', context)

#----------------- Funcionalidad de Corredor y Administrador: Eliminación de calificacion -----------------
@role_required(['Corredor', 'Administrador'])
def calificacion_eliminar(request, pk):
    """Elimina una calificación (solo si está Pendiente o Rechazada)"""
    if request.method == 'POST':
        calificacion = get_object_or_404(Calificacion, pk=pk)
        
        # Verificar permisos: Corredor solo puede eliminar las suyas, Administrador puede eliminar todas
        if request.user.rol.nombre == 'Corredor' and calificacion.usuario_creador != request.user:
            messages.error(request, "No tiene permisos para eliminar esta calificación.")
            return redirect('ModificarClasificaciones')
        
        if calificacion.estado in ['Pendiente', 'Rechazada']:
            instrumento = calificacion.instrumento
            calificacion.delete()
            
            Log.objects.create(
                usuario=request.user,
                accion='Eliminación de Calificación',
                detalle_cambio=f'Calificación ID {pk} ({instrumento}) eliminada'
            )
            
            messages.success(request, f"Calificación #{pk} eliminada exitosamente")
        else:
            messages.error(
                request, 
                f"No se puede eliminar una calificación con estado '{calificacion.estado}'"
            )
        
        return redirect('ModificarClasificaciones')
    
    return redirect('ModificarClasificaciones')

# ----------------- Funcionalidad de Corredor y Administrador: Continuar calificacion -----------------
@role_required(['Corredor', 'Administrador'])
def calificacion_continuar(request, pk):
    """Permite continuar una calificación pendiente"""
    calificacion = get_object_or_404(
        Calificacion,
        pk=pk,
        usuario_creador=request.user,
        estado='Pendiente'
    )
    
    total_factores = Factor.objects.filter(calificacion=calificacion).count()
    
    print(f"🔍 Calificación #{pk} tiene {total_factores} factores")
    
    if total_factores != 30:
        print(f"⚠️ Corrigiendo factores para calificación #{pk}")
        
        Factor.objects.filter(calificacion=calificacion).delete()
        inicializar_factores(calificacion)
        
        messages.warning(
            request, 
            f"Los factores de la calificación #{pk} fueron reiniciados a 30 factores. Complete los valores nuevamente."
        )
    else:
        messages.info(request, f"Continuando calificación #{pk}. Complete los factores.")
    
    return redirect('calificacion_crear_paso2', pk=pk)

    #----------------- Funcionalidad de Auditor: Revisión de calificacion -----------------

@role_required(allowed_roles=['Auditor'])
def calificacion_revisar(request, pk):
    """
    Permite al Auditor revisar la Calificación y sus Factores.
    No permite la edición de factores, solo la visualización y un posible cambio de estado (Aprobar/Rechazar).
    """
    # Usamos get_object_or_404 para la Calificacion
    calificacion = get_object_or_404(Calificacion.objects.select_related('usuario_creador'), pk=pk)
    
    # Obtener los 29 Factores relacionados
    factores_qs = Factor.objects.filter(calificacion=calificacion).order_by('nombre')
    
    # 1. Preparar el Formulario de Estado/Aprobación (si lo necesitaras en el futuro)
    # Por ahora, solo usamos el modelo de calificación.
    
    # 2. Crear un Formset DE SOLO LECTURA para los factores
    # Reutilizaremos el FormSet, pero haremos que los campos no sean editables
    FactorReadOnlyFormSet = modelformset_factory(
        Factor,
        form=FactorForm, 
        extra=0, 
        can_delete=False
    )
    
    # Instanciamos con los datos del QS.
    formset = FactorReadOnlyFormSet(queryset=factores_qs)

    # Marcamos el formset como solo lectura
    for form in formset:
        for field in form.fields.values():
            field.widget.attrs['readonly'] = True
            field.widget.attrs['disabled'] = True # Deshabilita el campo para que no se envíe en el POST

    # Lógica de Aprobación/Rechazo (POST)
    if request.method == 'POST':
        estado_nuevo = request.POST.get('nuevo_estado')
        
        if estado_nuevo in ['Aprobada', 'Rechazada']:
            calificacion.estado = estado_nuevo
            calificacion.save()
            
            Log.objects.create(
                usuario=request.user,
                accion=f'Revisión de Calificación ({estado_nuevo})',
                detalle_cambio=f'Auditor {request.user.nombre} cambió el estado de {calificacion.instrumento} ({calificacion.pk}) a {estado_nuevo}.'
            )
            messages.success(request, f"Calificación marcada como '{estado_nuevo}'.")
            return redirect('PanelAuditor')
        else:
            messages.error(request, "Estado de revisión no válido.")


    
    context = {
        'calificacion': calificacion, 
        'formset': formset,
        'titulo': f'Revisión de Calificación: {calificacion.instrumento}',
        'readonly': True # Indicador para el template
    }
    return render(request, 'Prototipo/calificacion_revisar.html', context)

#----------------- Funcionalidad de Auditor: Reportes -----------------
@role_required(allowed_roles=['Auditor'])
def panel_reportes(request):
    """
    Panel donde el Auditor puede seleccionar el tipo de reporte a generar.
    """
    context = {
        'titulo': 'Generación de Reportes de Auditoría',
    }
    return render(request, 'Prototipo/panel_reportes.html', context)


@role_required(allowed_roles=['Auditor'])
def generar_reporte_calificaciones_csv(request):
    """Genera reporte CSV de todas las calificaciones"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="reporte_calificaciones.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'ID', 'Instrumento', 'Descripción', 'Mercado', 
        'Ejercicio', 'Secuencia', 'Valor Histórico', 
        'Estado', 'Fecha Creación', 'Usuario'
    ])

    calificaciones = Calificacion.objects.select_related('usuario_creador').all()
    
    for cal in calificaciones:
        writer.writerow([
            cal.pk,
            cal.instrumento,
            cal.descripcion,
            cal.get_mercado_display(),
            cal.ejercicio,
            cal.secuencia,
            cal.valor_historico,
            cal.estado,
            cal.fecha_creacion.strftime('%Y-%m-%d %H:%M:%S'),
            cal.usuario_creador.email,
        ])

    Log.objects.create(
        usuario=request.user,
        accion='Generación de Reporte',
        detalle_cambio='Auditor generó el Reporte CSV de Calificaciones.'
    )
    
    return response



@role_required(allowed_roles=['Auditor'])
def generar_reporte_logs_csv(request):
    """
    Genera un reporte de todos los Logs de actividad en formato CSV.
    """
    # 1. Configurar la respuesta HTTP para CSV
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="reporte_logs_actividad.csv"'

    # 2. Crear el escritor CSV
    writer = csv.writer(response)

    # 3. Encabezados del CSV
    writer.writerow([
        'ID Log', 
        'Fecha y Hora', 
        'Accion', 
        'Usuario ID', 
        'Usuario Email', 
        'Detalle del Cambio'
    ])

    # 4. Obtener los datos y escribirlos
    # Usamos select_related para obtener el usuario que realizó la acción
    logs = Log.objects.select_related('usuario').all().order_by('-fecha_hora')
    
    for log in logs:
        # Manejar el caso donde el usuario es NULL (por models.SET_NULL)
        usuario_id = log.usuario.pk if log.usuario else 'N/A'
        usuario_email = log.usuario.email if log.usuario else 'Sistema'
        
        writer.writerow([
            log.pk,
            log.fecha_hora.strftime('%Y-%m-%d %H:%M:%S'),
            log.accion,
            usuario_id,
            usuario_email,
            # Limpiar saltos de línea en el detalle para evitar problemas en el CSV
            log.detalle_cambio.replace('\n', ' ').replace('\r', ' ') 
        ])

    # 5. Registrar la acción en el log del sistema
    Log.objects.create(
        usuario=request.user,
        accion='Generación de Reporte',
        detalle_cambio=f'Auditor generó el Reporte CSV de Logs de Actividad.'
    )
    
    return response






# =============================================================================

@role_required(['Corredor', 'Administrador'])
def validar_suma_ajax(request):
    """
    Valida la suma de factores 8-19 vía AJAX mientras el usuario escribe.
    """
    try:
        suma = Decimal('0')
        
        # Extraer valores del POST
        for i in range(8, 20):
            valor_str = request.POST.get(f'factor_{i}_valor', '0')
            try:
                suma += Decimal(valor_str)
            except (InvalidOperation, ValueError):
                pass
        
        es_valido = suma <= Decimal('1.0')
        diferencia = suma - Decimal('1.0')
        
        return JsonResponse({
            'valido': es_valido,
            'suma': str(suma),
            'diferencia': str(diferencia) if not es_valido else '0',
            'mensaje': (
                '✓ Suma válida' if es_valido 
                else f'⚠ Suma excede en {diferencia:.8f}'
            )
        })
        
    except Exception as e:
        logger.error(f"Error en validación AJAX: {e}")
        return JsonResponse({'error': str(e)}, status=400)



@role_required(['Corredor', 'Administrador'])
def guardar_borrador_ajax(request):
    """
    Guarda un borrador de calificación sin validación completa.
    Útil para no perder datos si el usuario sale de la página.
    """
    try:
        # Lógica similar a paso 1 pero retorna JSON
        # ... implementación ...
        
        return JsonResponse({
            'success': True,
            'mensaje': 'Borrador guardado',
            'calificacion_id': 123  # ID generado
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


# =============================================================================
# FUNCIONES AUXILIARES
# =============================================================================

def _inicializar_factores(calificacion):
    """
    Crea los 29 factores iniciales para una calificación.
    """
    factores_a_crear = [
        Factor(
            calificacion=calificacion,
            nombre=nombre,
            valor=Decimal('0.00000000')
        )
        for nombre in NOMBRES_FACTORES
    ]
    Factor.objects.bulk_create(factores_a_crear)


def _validar_suma_factores_8_19(formset):
    """
    Valida que la suma de factores 8-19 no exceda 1.0.
    Retorna mensaje de error o None si es válido.
    """
    suma = Decimal('0.00000000')
    
    for form in formset:
        if not form.cleaned_data:
            continue
            
        nombre = form.cleaned_data.get('nombre', '')
        valor = form.cleaned_data.get('valor')
        
        if nombre and valor is not None:
            try:
                # Extraer número del factor
                factor_num = int(nombre.replace('Factor ', ''))
                
                # Sumar solo factores 8-19
                if 8 <= factor_num <= 19:
                    suma += valor
            except (ValueError, AttributeError):
                continue
    
    # Validar límite
    if suma > Decimal('1.00000000'):
        return (
            f"❌ La suma de los Factores 8 al 19 excede el límite. "
            f"Suma actual: {suma.normalize()} (máximo: 1.0)"
        )
    
    return None


def _obtener_info_factores():
    """
    Retorna información sobre qué representan los factores.
    Útil para mostrar tooltips o ayuda contextual.
    """
    return {
        'factores_8_19': {
            'titulo': 'Factores de Distribución',
            'descripcion': 'La suma de estos factores no puede exceder 1.0',
            'rango': range(8, 20)
        },
        'factores_20_37': {
            'titulo': 'Factores Complementarios',
            'descripcion': 'Sin restricciones de suma',
            'rango': range(20, 38)
        }
    }

@role_required(['Corredor', 'Administrador'])
def calificacion_factores_ajax(request, pk):
    """
    Retorna los factores de una calificación en formato JSON para cargar via AJAX.
    """
    calificacion = get_object_or_404(
        Calificacion,
        pk=pk,
        usuario_creador=request.user
    )
    
    # Obtener factores ordenados
    factores = Factor.objects.filter(
        calificacion=calificacion
    ).order_by('id')
    
    # Separar críticos y complementarios
    factores_criticos = []
    factores_complementarios = []
    suma_criticos = Decimal('0')
    suma_total = Decimal('0')
    
    for i, factor in enumerate(factores):
        factor_data = {
            'nombre': factor.nombre,
            'valor': str(factor.valor)
        }
        
        if i < 12:  # Factores 8-19
            factores_criticos.append(factor_data)
            suma_criticos += factor.valor
        else:  # Factores 20-37
            factores_complementarios.append(factor_data)
        
        suma_total += factor.valor
    
    # Validar si cumple restricción
    es_valido = suma_criticos <= Decimal('1.0')
    
    return JsonResponse({
        'factores_criticos': factores_criticos,
        'factores_complementarios': factores_complementarios,
        'suma_criticos': str(suma_criticos),
        'suma_total': str(suma_total),
        'es_valido': es_valido
    })


# =============================================================================
# EDICION DE CALIFICACIONES EN 2 PASOS
# =============================================================================

@role_required(['Corredor', 'Administrador'])
def calificacion_editar(request, pk):
    """
    Paso 1 de Edición: Edita los datos básicos de la calificación.
    Similar a calificacion_crear_paso1 pero con datos existentes.
    """
    # Obtener la calificación existente
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    # Verificar permisos: Corredor solo puede editar las suyas, Administrador puede editar todas
    if request.user.rol.nombre == 'Corredor' and calificacion.usuario_creador != request.user:
        messages.error(request, "No tiene permisos para editar esta calificación.")
        return redirect('ModificarClasificaciones')
    
    if request.method == 'POST':
        form = CalificacionForm(request.POST, instance=calificacion)
        
        if form.is_valid():
            try:
                with transaction.atomic():
                    calificacion = form.save(commit=False)
                    calificacion.usuario_creador = request.user
                    calificacion.save()
                    
                    # Log de edición
                    Log.objects.create(
                        usuario=request.user,
                        accion='Edición de Calificación (Paso 1)',
                        detalle_cambio=f'Calificación ID {calificacion.pk} - Instrumento: {calificacion.instrumento}'
                    )
                    
                    messages.success(
                        request, 
                        f"✓ Calificación #{calificacion.pk} actualizada. Continúe con la edición de factores."
                    )
                    
                    return redirect('calificacion_editar_paso2', pk=calificacion.pk)
                    
            except IntegrityError as e:
                logger.error(f"Error de integridad: {e}")
                messages.error(
                    request, 
                    "Ya existe una calificación con estos datos. Verifique Instrumento/Ejercicio/Secuencia."
                )
                
            except Exception as e:
                logger.error(f"Error al editar calificación: {e}", exc_info=True)
                messages.error(request, f"Error al editar la calificación: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            
            messages.error(request, "Por favor corrija los errores del formulario")
        
        calificacion_form = form
    else:
        calificacion_form = CalificacionForm(instance=calificacion)
    
    context = {
        'titulo': f'Editar Calificación #{pk} - Paso 1/2',
        'calificacion_form': calificacion_form,
        'calificacion': calificacion,
        'es_edicion': True,
    }
    
    return render(request, 'Prototipo/calificacion_paso1.html', context)


@role_required(['Corredor', 'Administrador'])
def calificacion_editar_paso2(request, pk):
    """
    Paso 2 de Edición: Edita los 30 factores tributarios.
    Similar a calificacion_crear_paso2 pero con datos existentes.
    """
    # Obtener la calificación
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    # Verificar permisos: Corredor solo puede editar las suyas, Administrador puede editar todas
    if request.user.rol.nombre == 'Corredor' and calificacion.usuario_creador != request.user:
        messages.error(request, "No tiene permisos para editar esta calificación.")
        return redirect('ModificarClasificaciones')
    
    # Obtener los factores existentes
    queryset_factores = Factor.objects.filter(
        calificacion=calificacion
    ).order_by('id')
    
    total_factores = queryset_factores.count()
    
    if total_factores != 30:
        messages.error(
            request, 
            f"Error: Se esperaban 30 factores pero se encontraron {total_factores}"
        )
        return redirect('PanelCorredor')
    
    # Procesar POST
    if request.method == 'POST':
        # Crear el formset con los datos POST
        FactorFormSet = modelformset_factory(
            Factor,
            form=FactorForm,
            extra=0,
            can_delete=False
        )
        
        formset = FactorFormSet(
            request.POST,
            queryset=queryset_factores
        )
        
        if formset.is_valid():
            # Validar suma de factores 8-19
            suma_factores = Decimal('0.00')
            for form in formset.forms:
                factor_obj = form.instance
                if 8 <= factor_obj.id <= 19:
                    suma_factores += form.cleaned_data.get('valor', Decimal('0.00'))
            
            if suma_factores > Decimal('1.0'):
                messages.error(
                    request,
                    f"La suma de factores 8-19 ({suma_factores}) excede 1.0. Por favor ajuste los valores."
                )
            else:
                try:
                    with transaction.atomic():
                        # Guardar todos los factores
                        formset.save()
                        
                        # Actualizar estado de la calificación
                        calificacion.estado = 'Completada'
                        calificacion.save()
                        
                        # Log de edición
                        Log.objects.create(
                            usuario=request.user,
                            accion='Edición de Calificación (Paso 2 - Factores)',
                            detalle_cambio=f'Calificación ID {calificacion.pk} - Factores actualizados'
                        )
                        
                        messages.success(
                            request,
                            f"✓ Calificación #{calificacion.pk} actualizada exitosamente con todos sus factores."
                        )
                        
                        return redirect('PanelCorredor')
                        
                except Exception as e:
                    logger.error(f"Error al guardar factores: {e}", exc_info=True)
                    messages.error(request, f"Error al guardar los factores: {str(e)}")
        else:
            messages.error(request, "Hay errores en el formulario de factores. Por favor revise.")
            for form_errors in formset.errors:
                for field, errors in form_errors.items():
                    for error in errors:
                        messages.error(request, f"{field}: {error}")
    else:
        # GET: Crear formset con datos existentes
        FactorFormSet = modelformset_factory(
            Factor,
            form=FactorForm,
            extra=0,
            can_delete=False
        )
        
        formset = FactorFormSet(queryset=queryset_factores)
    
    # Preparar contexto
    factores_con_forms = []
    for i, form in enumerate(formset.forms):
        factor = form.instance
        factores_con_forms.append({
            'form': form,
            'nombre': factor.nombre,
            'numero': i + 8,
        })
    
    context = {
        'titulo': f'Editar Calificación #{pk} - Paso 2/2: Factores',
        'calificacion': calificacion,
        'formset': formset,
        'factores_con_forms': factores_con_forms,
        'es_edicion': True,
    }
    
    return render(request, 'Prototipo/calificacion_paso2_mejorado.html', context)


# =============================================================================
# VISTA DE DETALLE DE CALIFICACION
# =============================================================================

@role_required(['Corredor', 'Administrador', 'Auditor'])
def calificacion_detalle(request, pk):
    """
    Muestra el detalle completo de una calificación incluyendo todos sus factores.
    Accesible para Corredor (propietario), Administrador y Auditor.
    """
    # Obtener la calificación
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    # Verificar permisos: Corredor solo ve las suyas, Auditor y Admin ven todas
    if request.user.rol.nombre == 'Corredor':
        if calificacion.usuario_creador != request.user:
            messages.error(request, "No tiene permisos para ver esta calificación.")
            return redirect('PanelCorredor')
    
    # Obtener los factores asociados
    factores = Factor.objects.filter(calificacion=calificacion).order_by('id')
    
    # Calcular suma de factores críticos (8-19)
    suma_factores_criticos = sum(
        factor.valor for factor in factores 
        if 8 <= factores.filter(id__lte=factor.id).count() <= 19
    )
    
    # Preparar factores agrupados
    factores_list = []
    for i, factor in enumerate(factores, start=8):
        # Calcular porcentaje para la barra de progreso
        porcentaje = float(factor.valor) * 100
        factores_list.append({
            'numero': i,
            'nombre': factor.nombre,
            'valor': factor.valor,
            'porcentaje': porcentaje,
            'es_critico': 8 <= i <= 19,
        })
    
    context = {
        'calificacion': calificacion,
        'factores': factores_list,
        'suma_factores_criticos': suma_factores_criticos,
        'es_valida': suma_factores_criticos <= 1.0,
    }
    
    return render(request, 'Prototipo/calificacion_detalle.html', context)


# =============================================================================
# CARGA MASIVA POR MONTO
# =============================================================================

@role_required(['Corredor', 'Administrador'])
def carga_por_monto(request):
    """
    Vista para carga masiva de calificaciones especificando montos.
    Los montos se convierten automaticamente a factores.
    """
    if request.method == 'POST':
        archivo = request.FILES.get('archivo')
        validar_solo = request.POST.get('validar_solo') == 'on'
        actualizar_existentes = request.POST.get('actualizar_existentes') == 'on'
        
        if not archivo:
            messages.error(request, "Por favor seleccione un archivo")
            return render(request, 'Prototipo/cargaMonto.html')
        
        if not archivo.name.endswith('.csv'):
            messages.error(request, "El archivo debe ser formato CSV")
            return render(request, 'Prototipo/cargaMonto.html')
        
        try:
            # Leer archivo CSV
            import io
            from datetime import datetime
            
            archivo_contenido = archivo.read().decode('utf-8')
            csv_reader = csv.DictReader(io.StringIO(archivo_contenido))
            
            # Validar columnas requeridas
            columnas_requeridas = ['EJERCICIO', 'INSTRUMENTO', 'MONTO', 'FECHA_PAGO']
            columnas_archivo = [col.upper().strip() for col in csv_reader.fieldnames]
            
            columnas_faltantes = [col for col in columnas_requeridas if col not in columnas_archivo]
            if columnas_faltantes:
                messages.error(
                    request, 
                    f"Faltan columnas requeridas: {', '.join(columnas_faltantes)}"
                )
                return render(request, 'Prototipo/cargaMonto.html')
            
            registros_procesados = 0
            registros_creados = 0
            registros_actualizados = 0
            errores = []
            
            with transaction.atomic():
                for fila_num, fila in enumerate(csv_reader, start=2):
                    try:
                        # Limpiar datos
                        ejercicio = fila.get('EJERCICIO', '').strip()
                        instrumento = fila.get('INSTRUMENTO', '').strip().upper()
                        monto_str = fila.get('MONTO', '').strip()
                        fecha_pago_str = fila.get('FECHA_PAGO', '').strip()
                        descripcion = fila.get('DESCRIPCION', '').strip()
                        
                        # Validar datos basicos
                        if not all([ejercicio, instrumento, monto_str, fecha_pago_str]):
                            errores.append(f"Fila {fila_num}: Faltan datos requeridos")
                            continue
                        
                        # Convertir monto
                        try:
                            monto = Decimal(monto_str.replace(',', '').replace('$', ''))
                        except (InvalidOperation, ValueError):
                            errores.append(f"Fila {fila_num}: Monto invalido '{monto_str}'")
                            continue
                        
                        # Convertir fecha
                        try:
                            if '/' in fecha_pago_str:
                                fecha_pago = datetime.strptime(fecha_pago_str, '%d/%m/%Y').date()
                            elif '-' in fecha_pago_str:
                                if fecha_pago_str.count('-') == 2:
                                    partes = fecha_pago_str.split('-')
                                    if len(partes[0]) == 4:  # YYYY-MM-DD
                                        fecha_pago = datetime.strptime(fecha_pago_str, '%Y-%m-%d').date()
                                    else:  # DD-MM-YYYY
                                        fecha_pago = datetime.strptime(fecha_pago_str, '%d-%m-%Y').date()
                                else:
                                    raise ValueError("Formato de fecha invalido")
                            else:
                                raise ValueError("Formato de fecha no reconocido")
                        except ValueError:
                            errores.append(f"Fila {fila_num}: Fecha invalida '{fecha_pago_str}'. Use DD-MM-YYYY o YYYY-MM-DD")
                            continue
                        
                        # Calcular factores basados en monto (ejemplo simplificado)
                        # En un caso real, aqui irian los calculos tributarios especificos
                        factor_base = min(monto / Decimal('1000000'), Decimal('1.0'))  # Ejemplo: monto/1M limitado a 1.0
                        
                        if not validar_solo:
                            # Buscar calificacion existente
                            calificacion_existente = Calificacion.objects.filter(
                                ejercicio=ejercicio,
                                instrumento=instrumento
                            ).first()
                            
                            if calificacion_existente and actualizar_existentes:
                                # Actualizar existente
                                calificacion_existente.fecha_pago = fecha_pago
                                calificacion_existente.descripcion = descripcion or calificacion_existente.descripcion
                                calificacion_existente.valor_historico = monto
                                calificacion_existente.save()
                                
                                # Actualizar factor principal (ejemplo: factor 8)
                                factor_obj = Factor.objects.filter(
                                    calificacion=calificacion_existente,
                                    nombre='Factor 8'
                                ).first()
                                if factor_obj:
                                    factor_obj.valor = factor_base
                                    factor_obj.save()
                                
                                registros_actualizados += 1
                                
                            elif not calificacion_existente:
                                # Crear nueva calificacion
                                calificacion = Calificacion.objects.create(
                                    ejercicio=ejercicio,
                                    instrumento=instrumento,
                                    descripcion=descripcion or f"Carga masiva - {instrumento}",
                                    mercado='ACCIONES',  # Default
                                    tipo_sociedad='ANONIMA',  # Default
                                    fecha_pago=fecha_pago,
                                    secuencia=1,
                                    dividendo=monto,
                                    valor_historico=monto,
                                    factor_actualizacion=Decimal('1.0'),
                                    acogido_isfut=False,
                                    origen='ARCHIVO',
                                    estado='Pendiente',
                                    usuario_creador=request.user
                                )
                                
                                # Crear factores (ejemplo simplificado)
                                for i in range(8, 38):  # Factores 8-37
                                    valor_factor = factor_base if i == 8 else Decimal('0.0')
                                    Factor.objects.create(
                                        calificacion=calificacion,
                                        nombre=f'Factor {i}',
                                        valor=valor_factor
                                    )
                                
                                registros_creados += 1
                        
                        registros_procesados += 1
                        
                    except Exception as e:
                        errores.append(f"Fila {fila_num}: Error procesando - {str(e)}")
                        continue
                
                # Si es solo validacion, hacer rollback
                if validar_solo:
                    transaction.set_rollback(True)
            
            # Mostrar resultados
            if validar_solo:
                messages.info(
                    request,
                    f"Validacion completada: {registros_procesados} registros validos encontrados"
                )
            else:
                messages.success(
                    request,
                    f"Carga completada: {registros_creados} creados, {registros_actualizados} actualizados"
                )
            
            if errores:
                for error in errores[:10]:  # Mostrar solo primeros 10 errores
                    messages.warning(request, error)
                if len(errores) > 10:
                    messages.warning(request, f"... y {len(errores) - 10} errores mas")
            
            # Log de la accion
            Log.objects.create(
                usuario=request.user,
                accion='Carga Masiva por Monto',
                detalle_cambio=f"Procesados: {registros_procesados}, Creados: {registros_creados}, Actualizados: {registros_actualizados}, Errores: {len(errores)}"
            )
            
        except Exception as e:
            logger.error(f"Error en carga por monto: {e}", exc_info=True)
            messages.error(request, f"Error procesando archivo: {str(e)}")
    
    return render(request, 'Prototipo/cargaMonto.html')


# =============================================================================
# INGRESO MANUAL POR MONTO
# =============================================================================

@role_required(['Corredor', 'Administrador'])
def ingreso_manual_monto(request):
    """
    Vista para ingreso manual de calificaciones especificando monto.
    El monto se convierte automáticamente a factores.
    """
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            ejercicio = request.POST.get('ejercicio', '').strip()
            instrumento = request.POST.get('instrumento', '').strip().upper()
            monto_str = request.POST.get('monto', '').strip()
            fecha_pago_str = request.POST.get('fecha_pago', '').strip()
            mercado = request.POST.get('mercado', '').strip()
            tipo_sociedad = request.POST.get('tipo_sociedad', '').strip()
            descripcion = request.POST.get('descripcion', '').strip()
            acogido_isfut = request.POST.get('acogido_isfut') == 'on'
            secuencia = request.POST.get('secuencia', '1').strip()
            
            # Debug: verificar valores recibidos
            logger.info(f"Valores recibidos - mercado: '{mercado}' (len={len(mercado)}), tipo_sociedad: '{tipo_sociedad}' (len={len(tipo_sociedad)})")
            
            # Validar y ajustar longitud de campos
            if len(mercado) > 2:
                # Si el valor es largo, intentar mapear a código corto
                mercado_map = {
                    'ACCIONES': 'RV',
                    'RENTA_FIJA': 'RF',
                    'DERIVADOS': 'OT',
                    'RENTA VARIABLE': 'RV',
                    'RENTA FIJA': 'RF',
                    'OTROS': 'OT'
                }
                mercado = mercado_map.get(mercado.upper(), mercado[:2])
            
            if len(tipo_sociedad) > 1:
                # Si el valor es largo, intentar mapear a código corto
                tipo_map = {
                    'ANONIMA': 'A',
                    'LIMITADA': 'L',
                    'OTRA': 'O',
                    'ANÓNIMA': 'A'
                }
                tipo_sociedad = tipo_map.get(tipo_sociedad.upper(), tipo_sociedad[0])
            
            # Validar datos requeridos
            if not all([ejercicio, instrumento, monto_str, fecha_pago_str, mercado, tipo_sociedad]):
                messages.error(request, "Por favor complete todos los campos requeridos")
                return render(request, 'Prototipo/ingresoManualMonto.html')
            
            # Convertir monto
            try:
                monto = Decimal(monto_str)
                if monto <= 0:
                    messages.error(request, "El monto debe ser mayor a 0")
                    return render(request, 'Prototipo/ingresoManualMonto.html')
            except (InvalidOperation, ValueError):
                messages.error(request, f"Monto inválido: '{monto_str}'")
                return render(request, 'Prototipo/ingresoManualMonto.html')
            
            # Convertir fecha
            from datetime import datetime
            try:
                fecha_pago = datetime.strptime(fecha_pago_str, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, "Formato de fecha inválido")
                return render(request, 'Prototipo/ingresoManualMonto.html')
            
            # Convertir secuencia
            try:
                secuencia_num = int(secuencia)
            except ValueError:
                secuencia_num = 1
            
            # Verificar si ya existe
            calificacion_existente = Calificacion.objects.filter(
                ejercicio=ejercicio,
                instrumento=instrumento,
                secuencia=secuencia_num
            ).first()
            
            if calificacion_existente:
                messages.warning(
                    request,
                    f"Ya existe una calificación para {instrumento} en el ejercicio {ejercicio} con secuencia {secuencia_num}"
                )
                return render(request, 'Prototipo/ingresoManualMonto.html')
            
            # Calcular factor base (ejemplo simplificado)
            factor_base = min(monto / Decimal('1000000'), Decimal('1.0'))
            
            with transaction.atomic():
                # Crear calificación
                calificacion = Calificacion.objects.create(
                    ejercicio=ejercicio,
                    instrumento=instrumento,
                    descripcion=descripcion or f"Ingreso manual - {instrumento}",
                    mercado=mercado,
                    tipo_sociedad=tipo_sociedad,
                    fecha_pago=fecha_pago,
                    secuencia=secuencia_num,
                    dividendo=monto,
                    valor_historico=monto,
                    factor_actualizacion=Decimal('1.0'),
                    aplica_isfut=acogido_isfut,
                    origen='MANUAL',
                    estado='Pendiente',
                    usuario_creador=request.user
                )
                
                # Crear factores (8-37)
                for i in range(8, 38):
                    valor_factor = factor_base if i == 8 else Decimal('0.0')
                    Factor.objects.create(
                        calificacion=calificacion,
                        nombre=f'Factor {i}',
                        valor=valor_factor
                    )
                
                # Log de la acción
                Log.objects.create(
                    usuario=request.user,
                    accion='Ingreso Manual por Monto',
                    detalle_cambio=f"Calificación creada: {instrumento} - Ejercicio {ejercicio} - Monto: ${monto}"
                )
            
            messages.success(
                request,
                f"Calificación creada exitosamente para {instrumento}. Puede editarla para ajustar los factores."
            )
            
            # Redirigir a la vista de detalle
            return redirect('calificacion_detalle', pk=calificacion.id)
            
        except Exception as e:
            logger.error(f"Error en ingreso manual por monto: {e}", exc_info=True)
            messages.error(request, f"Error al crear la calificación: {str(e)}")
    
    return render(request, 'Prototipo/ingresoManualMonto.html')


# ==========================================
# VISTA DE DETALLE DE CALIFICACIÓN
# ==========================================

@login_required
def calificacion_detalle(request, pk):
    """
    Vista para mostrar el detalle completo de una calificación.
    Muestra información básica, factores tributarios y opciones de acción.
    """
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    # Obtener factores
    factores = calificacion.factor_set.all().order_by('nombre')
    
    # Separar factores en obligatorios y opcionales
    factores_obligatorios = []
    factores_opcionales = []
    
    for factor in factores:
        if factor.nombre in ['ISFUT', 'FUT', 'FUR', 'FUNT', 'CAPITAL']:
            factores_obligatorios.append(factor)
        else:
            factores_opcionales.append(factor)
    
    # Calcular suma de factores
    suma_factores = sum(f.valor for f in factores)
    
    # Verificar si el usuario puede editar
    puede_editar = False
    if request.user.is_authenticated:
        if calificacion.estado in ['Pendiente', 'Rechazada']:
            if request.user.rol.nombre == 'Administrador' or calificacion.usuario_creador == request.user:
                puede_editar = True
    
    # Verificar si el usuario puede revisar (Auditor)
    puede_revisar = False
    if request.user.is_authenticated and request.user.rol.nombre == 'Auditor':
        if calificacion.estado == 'Pendiente':
            puede_revisar = True
    
    context = {
        'calificacion': calificacion,
        'factores_obligatorios': factores_obligatorios,
        'factores_opcionales': factores_opcionales,
        'suma_factores': suma_factores,
        'puede_editar': puede_editar,
        'puede_revisar': puede_revisar,
    }
    
    return render(request, 'Prototipo/calificacion_detalle.html', context)


# ==========================================
# VISTAS DE EDICIÓN DE CALIFICACIONES
# ==========================================

@login_required
@role_required(['Administrador', 'Corredor'])
def calificacion_editar(request, pk):
    """
    Vista para editar la información básica de una calificación (Paso 1).
    Solo permite editar calificaciones en estado Pendiente o Rechazada.
    """
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    # Verificar permisos
    if calificacion.estado not in ['Pendiente', 'Rechazada']:
        messages.error(request, 'Solo se pueden editar calificaciones en estado Pendiente o Rechazada.')
        return redirect('ModificarClasificaciones')
    
    # Verificar que el usuario sea el creador o administrador
    if request.user.rol.nombre != 'Administrador' and calificacion.usuario_creador != request.user:
        messages.error(request, 'No tienes permiso para editar esta calificación.')
        return redirect('ModificarClasificaciones')
    
    if request.method == 'POST':
        try:
            # Actualizar campos básicos
            calificacion.ejercicio = int(request.POST.get('ejercicio'))
            calificacion.instrumento = request.POST.get('instrumento', '').strip().upper()
            calificacion.fecha_pago = request.POST.get('fecha_pago')
            calificacion.descripcion = request.POST.get('descripcion', '').strip()
            calificacion.secuencia = int(request.POST.get('secuencia', 1))
            calificacion.mercado = request.POST.get('mercado')
            calificacion.tipo_sociedad = request.POST.get('tipo_sociedad', 'A')
            calificacion.aplica_isfut = request.POST.get('aplica_isfut') == 'on'
            calificacion.evento_capital = request.POST.get('evento_capital', '').strip()
            calificacion.observacion = request.POST.get('observacion', '').strip()
            
            calificacion.save()
            
            messages.success(request, 'Información básica actualizada correctamente.')
            
            # Registrar en log
            Log.objects.create(
                usuario=request.user,
                accion='EDITAR_CALIFICACION_PASO1',
                detalle_cambio=f'Editó información básica de calificación {calificacion.instrumento}'
            )
            
            # Redirigir al paso 2 si el usuario quiere continuar
            if 'continuar' in request.POST:
                return redirect('calificacion_editar_paso2', pk=calificacion.pk)
            else:
                return redirect('ModificarClasificaciones')
                
        except Exception as e:
            logger.error(f"Error al editar calificación: {str(e)}")
            messages.error(request, f'Error al actualizar la calificación: {str(e)}')
    
    context = {
        'calificacion': calificacion,
        'es_edicion': True,
    }
    return render(request, 'Prototipo/calificacion_editar.html', context)


@login_required
@role_required(['Administrador', 'Corredor'])
def calificacion_editar_paso2(request, pk):
    """
    Vista para editar los factores tributarios de una calificación (Paso 2).
    Solo permite editar calificaciones en estado Pendiente o Rechazada.
    """
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    # Verificar permisos
    if calificacion.estado not in ['Pendiente', 'Rechazada']:
        messages.error(request, 'Solo se pueden editar calificaciones en estado Pendiente o Rechazada.')
        return redirect('ModificarClasificaciones')
    
    # Verificar que el usuario sea el creador o administrador
    if request.user.rol.nombre != 'Administrador' and calificacion.usuario_creador != request.user:
        messages.error(request, 'No tienes permiso para editar esta calificación.')
        return redirect('ModificarClasificaciones')
    
    # Obtener factores existentes
    factores_existentes = calificacion.factor_set.all()
    
    # Si no hay factores, inicializarlos
    if not factores_existentes.exists():
        inicializar_factores(calificacion)
        factores_existentes = calificacion.factor_set.all()
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Actualizar cada factor
                for factor in factores_existentes:
                    campo_nombre = f'factor_{factor.nombre}'
                    if campo_nombre in request.POST:
                        valor_str = request.POST.get(campo_nombre, '0').strip()
                        try:
                            factor.valor = Decimal(valor_str) if valor_str else Decimal('0')
                            factor.save()
                        except (ValueError, InvalidOperation):
                            factor.valor = Decimal('0')
                            factor.save()
                
                # Validar suma de factores
                suma_factores = sum(f.valor for f in calificacion.factor_set.all())
                if abs(suma_factores - Decimal('1.0')) > Decimal('0.0001'):
                    messages.warning(
                        request,
                        f'Advertencia: La suma de factores es {suma_factores:.4f}. Debería ser 1.0000'
                    )
                
                # Actualizar estado si se marca como completa
                if 'marcar_completa' in request.POST:
                    calificacion.estado = 'Completa'
                    calificacion.save()
                    messages.success(request, 'Calificación actualizada y marcada como Completa.')
                else:
                    messages.success(request, 'Factores actualizados correctamente.')
                
                # Registrar en log
                Log.objects.create(
                    usuario=request.user,
                    accion='EDITAR_CALIFICACION_PASO2',
                    detalle_cambio=f'Editó factores de calificación {calificacion.instrumento}'
                )
                
                return redirect('ModificarClasificaciones')
                
        except Exception as e:
            logger.error(f"Error al editar factores: {str(e)}")
            messages.error(request, f'Error al actualizar los factores: {str(e)}')
    
    # Separar factores obligatorios (8-19) y opcionales (20-37)
    factores_obligatorios = []
    factores_opcionales = []
    
    for factor in factores_existentes:
        # Extraer el número del nombre del factor (ej: "Factor 08" -> 8)
        try:
            # Intentar extraer número del final del nombre
            numero_str = ''.join(filter(str.isdigit, factor.nombre))
            if numero_str:
                numero = int(numero_str)
                if 8 <= numero <= 19:
                    factores_obligatorios.append(factor)
                elif 20 <= numero <= 37:
                    factores_opcionales.append(factor)
        except (ValueError, AttributeError):
            # Si no se puede extraer número, agregar a opcionales
            factores_opcionales.append(factor)
    
    # Ordenar por número
    factores_obligatorios.sort(key=lambda f: int(''.join(filter(str.isdigit, f.nombre))))
    factores_opcionales.sort(key=lambda f: int(''.join(filter(str.isdigit, f.nombre))) if any(c.isdigit() for c in f.nombre) else 999)
    
    context = {
        'calificacion': calificacion,
        'factores_obligatorios': factores_obligatorios,
        'factores_opcionales': factores_opcionales,
        'es_edicion': True,
    }
    return render(request, 'Prototipo/calificacion_paso2_mejorado.html', context)


# ==========================================
# VISTA DE PRUEBA DE BOTONES
# ==========================================

@login_required
def test_botones(request):
    """
    Vista de prueba para verificar que los botones funcionen correctamente.
    """
    calificaciones = Calificacion.objects.all()[:3]  # Solo las primeras 3
    
    context = {
        'calificaciones': calificaciones,
    }
    
    return render(request, 'Prototipo/test_botones.html', context)


# ==========================================
# VISTAS DE CARGA POR MONTO
# ==========================================

@login_required
@role_required(['Corredor', 'Administrador'])
def carga_por_monto(request):
    """
    Vista para carga masiva de calificaciones especificando montos en lugar de factores.
    El sistema convierte automáticamente los montos a factores tributarios.
    """
    if request.method == 'POST' and request.FILES.get('archivo'):
        try:
            archivo = request.FILES['archivo']
            validar_solo = request.POST.get('validar_solo') == 'on'
            
            # Leer archivo CSV
            import csv
            from io import TextIOWrapper
            
            archivo_texto = TextIOWrapper(archivo.file, encoding='utf-8')
            reader = csv.DictReader(archivo_texto)
            
            registros_procesados = 0
            registros_error = 0
            errores = []
            
            for row_num, row in enumerate(reader, start=2):
                try:
                    # Extraer datos
                    ejercicio = int(row.get('EJERCICIO', '').strip())
                    instrumento = row.get('INSTRUMENTO', '').strip().upper()
                    monto_str = row.get('MONTO', '').strip()
                    fecha_pago_str = row.get('FECHA_PAGO', '').strip()
                    mercado = row.get('MERCADO', 'RV').strip()
                    descripcion = row.get('DESCRIPCION', '').strip()
                    
                    # Validar monto
                    monto = Decimal(monto_str)
                    if monto <= 0:
                        raise ValueError("Monto debe ser mayor a 0")
                    
                    # Convertir fecha
                    from datetime import datetime
                    try:
                        if '-' in fecha_pago_str:
                            parts = fecha_pago_str.split('-')
                            if len(parts[0]) == 4:  # YYYY-MM-DD
                                fecha_pago = datetime.strptime(fecha_pago_str, '%Y-%m-%d').date()
                            else:  # DD-MM-YYYY
                                fecha_pago = datetime.strptime(fecha_pago_str, '%d-%m-%Y').date()
                        else:
                            raise ValueError("Formato de fecha inválido")
                    except ValueError:
                        raise ValueError(f"Fecha inválida: {fecha_pago_str}")
                    
                    if not validar_solo:
                        # Calcular factor base
                        factor_base = min(monto / Decimal('1000000'), Decimal('1.0'))
                        
                        with transaction.atomic():
                            # Crear calificación
                            calificacion = Calificacion.objects.create(
                                ejercicio=ejercicio,
                                instrumento=instrumento,
                                descripcion=descripcion or f"Carga por monto - {instrumento}",
                                mercado=mercado,
                                fecha_pago=fecha_pago,
                                secuencia=1,
                                dividendo=monto,
                                valor_historico=monto,
                                factor_actualizacion=Decimal('1.0'),
                                origen='ARCHIVO',
                                estado='Pendiente',
                                usuario_creador=request.user
                            )
                            
                            # Crear factores (8-37)
                            for i in range(8, 38):
                                valor_factor = factor_base if i == 8 else Decimal('0.0')
                                Factor.objects.create(
                                    calificacion=calificacion,
                                    nombre=f'Factor {i:02d}',
                                    valor=valor_factor
                                )
                    
                    registros_procesados += 1
                    
                except Exception as e:
                    registros_error += 1
                    errores.append(f"Fila {row_num}: {str(e)}")
            
            # Mensajes de resultado
            if validar_solo:
                messages.info(request, f'Validación completada: {registros_procesados} registros válidos, {registros_error} con errores')
            else:
                messages.success(request, f'Carga completada: {registros_procesados} registros creados')
                
                # Log
                Log.objects.create(
                    usuario=request.user,
                    accion='CARGA_MASIVA_MONTO',
                    detalle_cambio=f'Cargó {registros_procesados} calificaciones por monto'
                )
            
            if errores:
                for error in errores[:10]:  # Mostrar solo los primeros 10 errores
                    messages.warning(request, error)
                    
        except Exception as e:
            logger.error(f"Error en carga por monto: {e}", exc_info=True)
            messages.error(request, f"Error al procesar el archivo: {str(e)}")
    
    return render(request, 'Prototipo/cargaMonto.html')


@login_required
@role_required(['Corredor', 'Administrador'])
def ingreso_manual_monto(request):
    """
    Vista para ingreso manual de una calificación especificando monto.
    El monto se convierte automáticamente a factores.
    """
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            ejercicio = int(request.POST.get('ejercicio', '').strip())
            instrumento = request.POST.get('instrumento', '').strip().upper()
            monto_str = request.POST.get('monto', '').strip()
            fecha_pago_str = request.POST.get('fecha_pago', '').strip()
            mercado = request.POST.get('mercado', 'RV').strip()
            tipo_sociedad = request.POST.get('tipo_sociedad', 'A').strip()
            descripcion = request.POST.get('descripcion', '').strip()
            acogido_isfut = request.POST.get('acogido_isfut') == 'on'
            secuencia = int(request.POST.get('secuencia', '1').strip())
            
            # Validar monto
            try:
                monto = Decimal(monto_str)
                if monto <= 0:
                    messages.error(request, "El monto debe ser mayor a 0")
                    return render(request, 'Prototipo/ingresoManualMonto.html')
            except (InvalidOperation, ValueError):
                messages.error(request, f"Monto inválido: '{monto_str}'")
                return render(request, 'Prototipo/ingresoManualMonto.html')
            
            # Convertir fecha
            from datetime import datetime
            try:
                fecha_pago = datetime.strptime(fecha_pago_str, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, "Formato de fecha inválido")
                return render(request, 'Prototipo/ingresoManualMonto.html')
            
            # Verificar si ya existe
            calificacion_existente = Calificacion.objects.filter(
                ejercicio=ejercicio,
                instrumento=instrumento,
                secuencia=secuencia
            ).first()
            
            if calificacion_existente:
                messages.warning(
                    request,
                    f"Ya existe una calificación para {instrumento} en el ejercicio {ejercicio} con secuencia {secuencia}"
                )
                return render(request, 'Prototipo/ingresoManualMonto.html')
            
            # Calcular factor base
            factor_base = min(monto / Decimal('1000000'), Decimal('1.0'))
            
            with transaction.atomic():
                # Crear calificación
                calificacion = Calificacion.objects.create(
                    ejercicio=ejercicio,
                    instrumento=instrumento,
                    descripcion=descripcion or f"Ingreso manual - {instrumento}",
                    mercado=mercado,
                    tipo_sociedad=tipo_sociedad,
                    fecha_pago=fecha_pago,
                    secuencia=secuencia,
                    dividendo=monto,
                    valor_historico=monto,
                    factor_actualizacion=Decimal('1.0'),
                    aplica_isfut=acogido_isfut,
                    origen='MANUAL',
                    estado='Pendiente',
                    usuario_creador=request.user,
                    ingreso_por_montos=True
                )
                
                # Crear factores (8-37)
                for i in range(8, 38):
                    valor_factor = factor_base if i == 8 else Decimal('0.0')
                    Factor.objects.create(
                        calificacion=calificacion,
                        nombre=f'Factor {i:02d}',
                        valor=valor_factor
                    )
                
                # Log
                Log.objects.create(
                    usuario=request.user,
                    accion='INGRESO_MANUAL_MONTO',
                    detalle_cambio=f'Creó calificación por monto: {instrumento} - ${monto}'
                )
            
            messages.success(
                request,
                f"Calificación creada exitosamente para {instrumento}. Factor calculado: {factor_base:.8f}"
            )
            
            return redirect('calificacion_detalle', pk=calificacion.pk)
            
        except Exception as e:
            logger.error(f"Error en ingreso manual por monto: {e}", exc_info=True)
            messages.error(request, f"Error al crear la calificación: {str(e)}")
    
    return render(request, 'Prototipo/ingresoManualMonto.html')
