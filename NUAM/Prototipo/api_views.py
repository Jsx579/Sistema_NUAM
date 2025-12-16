# Prototipo/api_views.py
"""
ViewSets para API REST
Endpoints completos para todos los modelos + Autenticación JWT
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from django.http import JsonResponse
from datetime import timedelta
import logging

from .models import (
    Rol, UsuarioFinal, Calificacion, Factor,
    Log, Notificacion, ArchivoCarga
)
from .serializers import (
    RolSerializer, UsuarioFinalSerializer,
    CalificacionSerializer, CalificacionCreateSerializer,
    FactorSerializer, LogSerializer, NotificacionSerializer,
    ArchivoCargaSerializer, CargaMasivaSerializer
)
from .csv_processor import procesar_archivo_csv
from .jwt_auth_simple import (
    jwt_manager, create_jwt_response, logout_user,
    jwt_required, staff_required, JWTError, TokenExpiredError, TokenInvalidError
)
from django.contrib.auth import authenticate, get_user_model
User = get_user_model()
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json

logger = logging.getLogger(__name__)


class RolViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API para Roles (solo lectura)
    """
    queryset = Rol.objects.all()
    serializer_class = RolSerializer
    permission_classes = [IsAuthenticated]


class UsuarioFinalViewSet(viewsets.ModelViewSet):
    """
    API para Usuarios
    """
    queryset = UsuarioFinal.objects.all()
    serializer_class = UsuarioFinalSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['rol', 'is_active']
    search_fields = ['email', 'nombre', 'apellido', 'rut']
    
    def get_queryset(self):
        """Filtrar según rol del usuario"""
        user = self.request.user
        if user.rol and user.rol.nombre == 'Administrador':
            return UsuarioFinal.objects.all()
        return UsuarioFinal.objects.filter(id=user.id)


class CalificacionViewSet(viewsets.ModelViewSet):
    """
    API para Calificaciones
    Incluye carga masiva (HUN-107, HUN-108)
    """
    queryset = Calificacion.objects.select_related('usuario_creador').all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['ejercicio', 'mercado', 'origen']
    search_fields = ['instrumento', 'descripcion']
    ordering_fields = ['ejercicio', 'fecha_creacion']
    ordering = ['-fecha_creacion']
    
    def get_serializer_class(self):
        """Usar serializer apropiado según acción"""
        if self.action == 'create':
            return CalificacionCreateSerializer
        return CalificacionSerializer
    
    def perform_create(self, serializer):
        """Asignar usuario al crear"""
        serializer.save(usuario_creador=self.request.user)
        
        # Crear log
        Log.objects.create(
            usuario=self.request.user,
            accion='CREAR_CALIFICACION',
            detalle_cambio=f'Creada calificación {serializer.instance.id}'
        )
    
    def perform_update(self, serializer):
        """Asignar usuario al actualizar"""
        serializer.save()
        
        # Crear log
        Log.objects.create(
            usuario=self.request.user,
            accion='ACTUALIZAR_CALIFICACION',
            detalle_cambio=f'Actualizada calificación {serializer.instance.id}'
        )
    
    def perform_destroy(self, instance):
        """Log al eliminar"""
        Log.objects.create(
            usuario=self.request.user,
            accion='ELIMINAR_CALIFICACION',
            detalle_cambio=f'Eliminada calificación {instance.id} - {instance.instrumento}'
        )
        instance.delete()
    
    @action(detail=False, methods=['post'], url_path='carga-masiva')
    def carga_masiva(self, request):
        """
        Endpoint para carga masiva de CSV
        HUN-107, HUN-108: Carga masiva con validaciones
        """
        serializer = CargaMasivaSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        archivo = serializer.validated_data['archivo']
        validar_solo = serializer.validated_data.get('validar_solo', False)
        
        try:
            # Procesar archivo
            resultado = procesar_archivo_csv(archivo, request.user, validar_solo)
            
            # Crear registro de ArchivoCarga
            if not validar_solo:
                ArchivoCarga.objects.create(
                    cargado_por=request.user,
                    nombre_archivo=archivo.name,
                    estado='COMPLETADO' if resultado['success'] else 'ERROR',
                    registros_procesados=resultado['registros_procesados'],
                    registros_exitosos=resultado['registros_exitosos'],
                    registros_fallidos=resultado['registros_fallidos'],
                    mensaje_error='\n'.join(resultado['errores'][:10]) if resultado['errores'] else None
                )
            
            return Response(resultado, status=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(f"Error en carga masiva: {str(e)}")
            return Response({
                'success': False,
                'mensaje': f'Error procesando archivo: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def estadisticas(self, request):
        """Estadísticas de calificaciones"""
        total = Calificacion.objects.count()
        por_mercado = {}
        por_origen = {}
        
        for cal in Calificacion.objects.values('mercado').distinct():
            mercado = cal['mercado']
            por_mercado[mercado] = Calificacion.objects.filter(mercado=mercado).count()
        
        for cal in Calificacion.objects.values('origen').distinct():
            origen = cal['origen']
            por_origen[origen] = Calificacion.objects.filter(origen=origen).count()
        
        return Response({
            'total': total,
            'por_mercado': por_mercado,
            'por_origen': por_origen
        })


class FactorViewSet(viewsets.ModelViewSet):
    """API para Factores"""
    queryset = Factor.objects.all()
    serializer_class = FactorSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['calificacion']


class LogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API para Logs (solo lectura)
    """
    queryset = Log.objects.select_related('usuario').all()
    serializer_class = LogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['usuario', 'accion']
    search_fields = ['detalle_cambio']
    ordering = ['-fecha_hora']
    
    def get_queryset(self):
        """Filtrar según rol"""
        user = self.request.user
        if user.rol and user.rol.nombre in ['Administrador', 'Auditor']:
            return Log.objects.all()
        return Log.objects.filter(usuario=user)


class NotificacionViewSet(viewsets.ModelViewSet):
    """API para Notificaciones"""
    queryset = Notificacion.objects.all()
    serializer_class = NotificacionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['leida', 'tipo']
    ordering = ['-fecha_envio']
    
    def get_queryset(self):
        """Solo notificaciones del usuario actual"""
        return Notificacion.objects.filter(usuario=self.request.user)
    
    @action(detail=True, methods=['post'])
    def marcar_leida(self, request, pk=None):
        """Marcar notificación como leída"""
        notificacion = self.get_object()
        notificacion.leida = True
        notificacion.save()
        return Response({'status': 'notificación marcada como leída'})
    
    @action(detail=False, methods=['post'])
    def marcar_todas_leidas(self, request):
        """Marcar todas como leídas"""
        Notificacion.objects.filter(usuario=request.user, leida=False).update(leida=True)
        return Response({'status': 'todas las notificaciones marcadas como leídas'})


class ArchivoCargaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API para histórico de Archivos Cargados (solo lectura)
    """
    queryset = ArchivoCarga.objects.select_related('cargado_por').all()
    serializer_class = ArchivoCargaSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['estado', 'cargado_por']
    ordering = ['-fecha_carga']
    
    def get_queryset(self):
        """Filtrar según rol"""
        user = self.request.user
        if user.rol and user.rol.nombre in ['Administrador', 'Auditor']:
            return ArchivoCarga.objects.all()
        return ArchivoCarga.objects.filter(cargado_por=user)


# ============================================================================
# ENDPOINTS JWT PARA AUTENTICACIÓN
# ============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def jwt_login(request):
    """
    Endpoint para login con JWT
    
    POST /api/auth/login/
    {
        "username": "usuario",
        "password": "contraseña"
    }
    
    Returns:
        - 200: Login exitoso con tokens JWT
        - 400: Datos inválidos
        - 401: Credenciales incorrectas
    """
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return JsonResponse({
                'success': False,
                'error': 'Datos incompletos',
                'message': 'Username y password son requeridos'
            }, status=400)
        
        # Autenticar usuario
        user = authenticate(username=username, password=password)
        
        if not user:
            logger.warning(f"Intento de login fallido para usuario: {username}")
            return JsonResponse({
                'success': False,
                'error': 'Credenciales inválidas',
                'message': 'Usuario o contraseña incorrectos'
            }, status=401)
        
        if not user.is_active:
            return JsonResponse({
                'success': False,
                'error': 'Usuario inactivo',
                'message': 'La cuenta está desactivada'
            }, status=401)
        
        # Actualizar último login
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        
        # Crear log de login
        Log.objects.create(
            usuario=user,
            accion='LOGIN',
            detalle_cambio=f'Login exitoso desde IP: {request.META.get("REMOTE_ADDR", "unknown")}'
        )
        
        # Generar respuesta con tokens
        return create_jwt_response(user, {
            'login_time': timezone.now().isoformat(),
            'ip_address': request.META.get('REMOTE_ADDR', 'unknown')
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'JSON inválido',
            'message': 'El cuerpo de la petición debe ser JSON válido'
        }, status=400)
    except Exception as e:
        logger.error(f"Error en login JWT: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error interno del servidor'
        }, status=500)


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def jwt_refresh(request):
    """
    Endpoint para renovar access token usando refresh token
    
    POST /api/auth/refresh/
    {
        "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
    }
    
    Returns:
        - 200: Nuevo access token
        - 400: Datos inválidos
        - 401: Refresh token inválido o expirado
    """
    try:
        data = json.loads(request.body)
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            return JsonResponse({
                'success': False,
                'error': 'Refresh token requerido',
                'message': 'Debe proporcionar un refresh token'
            }, status=400)
        
        # Renovar access token
        new_tokens = jwt_manager.refresh_access_token(refresh_token)
        
        return JsonResponse({
            'success': True,
            'message': 'Token renovado exitosamente',
            'tokens': new_tokens
        })
        
    except TokenExpiredError:
        return JsonResponse({
            'success': False,
            'error': 'Refresh token expirado',
            'message': 'El refresh token ha expirado, debe hacer login nuevamente'
        }, status=401)
    except TokenInvalidError:
        return JsonResponse({
            'success': False,
            'error': 'Refresh token inválido',
            'message': 'El refresh token proporcionado no es válido'
        }, status=401)
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'JSON inválido',
            'message': 'El cuerpo de la petición debe ser JSON válido'
        }, status=400)
    except Exception as e:
        logger.error(f"Error renovando token: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error interno del servidor'
        }, status=500)


@api_view(['POST'])
@permission_classes([AllowAny])
def jwt_logout(request):
    """
    Endpoint para logout con JWT
    Agrega el token actual a la blacklist
    
    POST /api/auth/logout/
    Headers: Authorization: Bearer <access_token>
    
    Returns:
        - 200: Logout exitoso
        - 401: Token inválido
    """
    try:
        # Validar token y crear log de logout
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token requerido',
                'message': 'Debe proporcionar un token de autorización'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        payload = jwt_manager.verify_access_token(token)
        user_id = payload.get('user_id')
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                Log.objects.create(
                    usuario=user,
                    accion='LOGOUT',
                    detalle_cambio=f'Logout desde IP: {request.META.get("REMOTE_ADDR", "unknown")}'
                )
            except User.DoesNotExist:
                pass
        
        return logout_user(request)
        
    except Exception as e:
        logger.error(f"Error en logout JWT: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error interno del servidor'
        }, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])  # Permitir acceso, validaremos manualmente
def jwt_verify(request):
    """
    Endpoint para verificar si un token JWT es válido
    
    GET /api/auth/verify/
    Headers: Authorization: Bearer <access_token>
    
    Returns:
        - 200: Token válido con información del usuario
        - 401: Token inválido
    """
    try:
        # Validar token manualmente
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token requerido',
                'message': 'Debe proporcionar un token de autorización'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        payload = jwt_manager.verify_access_token(token)
        user_id = payload.get('user_id')
        
        # Obtener información actualizada del usuario
        user = User.objects.get(id=user_id)
        
        return JsonResponse({
            'success': True,
            'message': 'Token válido',
            'user': {
                'id': user.id,
                'email': user.email,
                'nombre': getattr(user, 'nombre', ''),
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
                'is_active': user.is_active,
                'fecha_reg': user.fecha_reg.isoformat() if hasattr(user, 'fecha_reg') else None,
                'last_login': user.last_login.isoformat() if user.last_login else None
            },
            'token_info': {
                'issued_at': payload.get('iat'),
                'expires_at': payload.get('exp'),
                'issuer': payload.get('iss'),
                'audience': payload.get('aud'),
                'token_type': payload.get('type')
            }
        })
        
    except TokenExpiredError:
        return JsonResponse({
            'success': False,
            'error': 'Token expirado',
            'message': 'El token ha expirado, debe renovarlo'
        }, status=401)
    except TokenInvalidError:
        return JsonResponse({
            'success': False,
            'error': 'Token inválido',
            'message': 'El token proporcionado no es válido'
        }, status=401)
    except User.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Usuario no encontrado',
            'message': 'El usuario asociado al token no existe'
        }, status=404)
    except Exception as e:
        logger.error(f"Error verificando token: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error interno del servidor'
        }, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def jwt_user_profile(request):
    """
    Endpoint para obtener el perfil del usuario autenticado
    
    GET /api/auth/profile/
    Headers: Authorization: Bearer <access_token>
    
    Returns:
        - 200: Información completa del perfil del usuario
        - 401: Token inválido
        - 404: Usuario no encontrado
    """
    try:
        # Validar token manualmente
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token requerido',
                'message': 'Debe proporcionar un token de autorización'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        payload = jwt_manager.verify_access_token(token)
        user_id = payload.get('user_id')
        user = User.objects.get(id=user_id)
        
        # El usuario ya ES un UsuarioFinal, no necesitamos buscar información adicional
        additional_info = {}
        
        return JsonResponse({
            'success': True,
            'user': {
                'id': user.id,
                'email': user.email,
                'nombre': getattr(user, 'nombre', ''),
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
                'is_active': user.is_active,
                'fecha_reg': user.fecha_reg.isoformat() if hasattr(user, 'fecha_reg') else None,
                'last_login': user.last_login.isoformat() if user.last_login else None,
                'groups': list(user.groups.values_list('name', flat=True)),
                'permissions': list(user.user_permissions.values_list('codename', flat=True)),
                'rol': user.rol.nombre if hasattr(user, 'rol') and user.rol else None,
            }
        })
        
    except TokenExpiredError:
        return JsonResponse({
            'success': False,
            'error': 'Token expirado',
            'message': 'El token ha expirado, debe renovarlo'
        }, status=401)
    except TokenInvalidError:
        return JsonResponse({
            'success': False,
            'error': 'Token inválido',
            'message': 'El token proporcionado no es válido'
        }, status=401)
    except User.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Usuario no encontrado',
            'message': 'El usuario asociado al token no existe'
        }, status=404)
    except Exception as e:
        logger.error(f"Error obteniendo perfil: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error interno del servidor'
        }, status=500)


@api_view(['POST'])
@jwt_required
def jwt_change_password(request):
    """
    Endpoint para cambiar contraseña del usuario autenticado
    
    POST /api/auth/change-password/
    Headers: Authorization: Bearer <access_token>
    {
        "current_password": "contraseña_actual",
        "new_password": "nueva_contraseña"
    }
    
    Returns:
        - 200: Contraseña cambiada exitosamente
        - 400: Datos inválidos
        - 401: Contraseña actual incorrecta
    """
    try:
        data = json.loads(request.body)
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if not current_password or not new_password:
            return JsonResponse({
                'success': False,
                'error': 'Datos incompletos',
                'message': 'Contraseña actual y nueva son requeridas'
            }, status=400)
        
        # Validar longitud mínima
        if len(new_password) < 8:
            return JsonResponse({
                'success': False,
                'error': 'Contraseña débil',
                'message': 'La nueva contraseña debe tener al menos 8 caracteres'
            }, status=400)
        
        user_id = request.jwt_payload.get('user_id')
        user = User.objects.get(id=user_id)
        
        # Verificar contraseña actual
        if not user.check_password(current_password):
            return JsonResponse({
                'success': False,
                'error': 'Contraseña incorrecta',
                'message': 'La contraseña actual es incorrecta'
            }, status=401)
        
        # Cambiar contraseña
        user.set_password(new_password)
        user.save()
        
        # Crear log
        Log.objects.create(
            usuario=user,
            accion='CAMBIO_PASSWORD',
            detalle_cambio='Contraseña cambiada exitosamente'
        )
        
        logger.info(f"Contraseña cambiada para usuario: {user.username}")
        
        return JsonResponse({
            'success': True,
            'message': 'Contraseña cambiada exitosamente'
        })
        
    except User.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Usuario no encontrado',
            'message': 'El usuario asociado al token no existe'
        }, status=404)
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'JSON inválido',
            'message': 'El cuerpo de la petición debe ser JSON válido'
        }, status=400)
    except Exception as e:
        logger.error(f"Error cambiando contraseña: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error interno del servidor'
        }, status=500)


@api_view(['GET'])
@staff_required
def jwt_admin_stats(request):
    """
    Endpoint para estadísticas administrativas (solo staff)
    
    GET /api/auth/admin/stats/
    Headers: Authorization: Bearer <access_token>
    
    Returns:
        - 200: Estadísticas del sistema
        - 403: Sin permisos de staff
    """
    try:
        from django.contrib.auth.models import User
        from .models import Calificacion, Log, UsuarioFinal
        
        # Estadísticas de usuarios
        total_users = User.objects.count()
        active_users = User.objects.filter(is_active=True).count()
        staff_users = User.objects.filter(is_staff=True).count()
        
        # Estadísticas de calificaciones
        total_calificaciones = Calificacion.objects.count()
        calificaciones_hoy = Calificacion.objects.filter(
            fecha_creacion__date=timezone.now().date()
        ).count()
        
        # Estadísticas de logs
        total_logs = Log.objects.count()
        logs_hoy = Log.objects.filter(
            fecha_hora__date=timezone.now().date()
        ).count()
        
        # Actividad reciente
        recent_logins = Log.objects.filter(
            accion='LOGIN',
            fecha_hora__gte=timezone.now() - timedelta(hours=24)
        ).count()
        
        return JsonResponse({
            'success': True,
            'stats': {
                'usuarios': {
                    'total': total_users,
                    'activos': active_users,
                    'staff': staff_users
                },
                'calificaciones': {
                    'total': total_calificaciones,
                    'hoy': calificaciones_hoy
                },
                'logs': {
                    'total': total_logs,
                    'hoy': logs_hoy
                },
                'actividad': {
                    'logins_24h': recent_logins
                }
            },
            'timestamp': timezone.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error interno del servidor'
        }, status=500)
