# Prototipo/jwt_auth.py
"""
Sistema JWT personalizado para autenticación y autorización
Implementa tokens JWT seguros con refresh tokens y validaciones avanzadas
"""

import jwt
import json
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, Any, Tuple
from django.conf import settings
from django.contrib.auth.models import User
from django.core.cache import cache
from django.http import JsonResponse
from django.utils import timezone as django_timezone
from functools import wraps
import logging
import secrets
import base64

logger = logging.getLogger(__name__)

class JWTConfig:
    """Configuración centralizada para JWT"""
    
    # Claves secretas (en producción deben estar en variables de entorno)
    SECRET_KEY = getattr(settings, 'JWT_SECRET_KEY', settings.SECRET_KEY)
    REFRESH_SECRET_KEY = getattr(settings, 'JWT_REFRESH_SECRET_KEY', f"{settings.SECRET_KEY}_refresh")
    
    # Tiempos de expiración
    ACCESS_TOKEN_LIFETIME = timedelta(minutes=15)  # Token de acceso corto
    REFRESH_TOKEN_LIFETIME = timedelta(days=7)     # Refresh token más largo
    
    # Algoritmo de encriptación
    ALGORITHM = 'HS256'
    
    # Configuraciones de seguridad
    ISSUER = 'NUAM-System'
    AUDIENCE = 'NUAM-Users'
    
    # Blacklist settings
    BLACKLIST_CACHE_PREFIX = 'jwt_blacklist_'
    BLACKLIST_CACHE_TIMEOUT = int(REFRESH_TOKEN_LIFETIME.total_seconds())

class JWTError(Exception):
    """Excepción base para errores JWT"""
    pass

class TokenExpiredError(JWTError):
    """Token expirado"""
    pass

class TokenInvalidError(JWTError):
    """Token inválido"""
    pass

class TokenBlacklistedError(JWTError):
    """Token en blacklist"""
    pass

class JWTManager:
    """Gestor principal de tokens JWT"""
    
    def __init__(self):
        self.config = JWTConfig()
    
    def generate_token_pair(self, user: User) -> Dict[str, str]:
        """
        Genera un par de tokens (access + refresh) para un usuario
        
        Args:
            user: Usuario de Django
            
        Returns:
            Dict con access_token y refresh_token
        """
        try:
            # Datos del usuario para el payload
            user_data = {
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
                'groups': list(user.groups.values_list('name', flat=True)),
                'permissions': list(user.user_permissions.values_list('codename', flat=True))
            }
            
            # Generar access token
            access_token = self._generate_access_token(user_data)
            
            # Generar refresh token
            refresh_token = self._generate_refresh_token(user_data)
            
            # Log de generación exitosa
            logger.info(f"Tokens generados exitosamente para usuario: {user.username}")
            
            return {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'token_type': 'Bearer',
                'expires_in': int(self.config.ACCESS_TOKEN_LIFETIME.total_seconds()),
                'refresh_expires_in': int(self.config.REFRESH_TOKEN_LIFETIME.total_seconds())
            }
            
        except Exception as e:
            logger.error(f"Error generando tokens para {user.username}: {str(e)}")
            raise JWTError(f"Error generando tokens: {str(e)}")
    
    def _generate_access_token(self, user_data: Dict) -> str:
        """Genera token de acceso"""
        now = datetime.now(timezone.utc)
        
        payload = {
            'user_id': user_data['user_id'],
            'username': user_data['username'],
            'email': user_data['email'],
            'is_staff': user_data['is_staff'],
            'is_superuser': user_data['is_superuser'],
            'groups': user_data['groups'],
            'permissions': user_data['permissions'],
            'iat': now,
            'exp': now + self.config.ACCESS_TOKEN_LIFETIME,
            'iss': self.config.ISSUER,
            'aud': self.config.AUDIENCE,
            'type': 'access',
            'jti': self._generate_jti()  # JWT ID único
        }
        
        return jwt.encode(payload, self.config.SECRET_KEY, algorithm=self.config.ALGORITHM)
    
    def _generate_refresh_token(self, user_data: Dict) -> str:
        """Genera refresh token"""
        now = datetime.now(timezone.utc)
        
        payload = {
            'user_id': user_data['user_id'],
            'username': user_data['username'],
            'iat': now,
            'exp': now + self.config.REFRESH_TOKEN_LIFETIME,
            'iss': self.config.ISSUER,
            'aud': self.config.AUDIENCE,
            'type': 'refresh',
            'jti': self._generate_jti()
        }
        
        return jwt.encode(payload, self.config.REFRESH_SECRET_KEY, algorithm=self.config.ALGORITHM)
    
    def _generate_jti(self) -> str:
        """Genera un JWT ID único"""
        return secrets.token_urlsafe(32)
    
    def verify_access_token(self, token: str) -> Dict[str, Any]:
        """
        Verifica y decodifica un access token
        
        Args:
            token: Token JWT a verificar
            
        Returns:
            Payload decodificado del token
            
        Raises:
            TokenExpiredError: Si el token está expirado
            TokenInvalidError: Si el token es inválido
            TokenBlacklistedError: Si el token está en blacklist
        """
        try:
            # Verificar si el token está en blacklist
            if self._is_token_blacklisted(token):
                raise TokenBlacklistedError("Token está en blacklist")
            
            # Decodificar y verificar token
            payload = jwt.decode(
                token,
                self.config.SECRET_KEY,
                algorithms=[self.config.ALGORITHM],
                audience=self.config.AUDIENCE,
                issuer=self.config.ISSUER
            )
            
            # Verificar que sea un access token
            if payload.get('type') != 'access':
                raise TokenInvalidError("Token no es de tipo access")
            
            return payload
            
        except jwt.ExpiredSignatureError:
            raise TokenExpiredError("Token expirado")
        except jwt.InvalidTokenError as e:
            raise TokenInvalidError(f"Token inválido: {str(e)}")
        except Exception as e:
            logger.error(f"Error verificando access token: {str(e)}")
            raise TokenInvalidError(f"Error verificando token: {str(e)}")
    
    def verify_refresh_token(self, token: str) -> Dict[str, Any]:
        """
        Verifica y decodifica un refresh token
        
        Args:
            token: Refresh token a verificar
            
        Returns:
            Payload decodificado del token
        """
        try:
            # Verificar si el token está en blacklist
            if self._is_token_blacklisted(token):
                raise TokenBlacklistedError("Refresh token está en blacklist")
            
            # Decodificar y verificar token
            payload = jwt.decode(
                token,
                self.config.REFRESH_SECRET_KEY,
                algorithms=[self.config.ALGORITHM],
                audience=self.config.AUDIENCE,
                issuer=self.config.ISSUER
            )
            
            # Verificar que sea un refresh token
            if payload.get('type') != 'refresh':
                raise TokenInvalidError("Token no es de tipo refresh")
            
            return payload
            
        except jwt.ExpiredSignatureError:
            raise TokenExpiredError("Refresh token expirado")
        except jwt.InvalidTokenError as e:
            raise TokenInvalidError(f"Refresh token inválido: {str(e)}")
        except Exception as e:
            logger.error(f"Error verificando refresh token: {str(e)}")
            raise TokenInvalidError(f"Error verificando refresh token: {str(e)}")
    
    def refresh_access_token(self, refresh_token: str) -> Dict[str, str]:
        """
        Genera un nuevo access token usando un refresh token válido
        
        Args:
            refresh_token: Refresh token válido
            
        Returns:
            Nuevo access token
        """
        try:
            # Verificar refresh token
            payload = self.verify_refresh_token(refresh_token)
            
            # Obtener usuario
            user = User.objects.get(id=payload['user_id'])
            
            # Generar nuevo access token
            user_data = {
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
                'groups': list(user.groups.values_list('name', flat=True)),
                'permissions': list(user.user_permissions.values_list('codename', flat=True))
            }
            
            new_access_token = self._generate_access_token(user_data)
            
            logger.info(f"Access token renovado para usuario: {user.username}")
            
            return {
                'access_token': new_access_token,
                'token_type': 'Bearer',
                'expires_in': int(self.config.ACCESS_TOKEN_LIFETIME.total_seconds())
            }
            
        except User.DoesNotExist:
            raise TokenInvalidError("Usuario no encontrado")
        except Exception as e:
            logger.error(f"Error renovando access token: {str(e)}")
            raise JWTError(f"Error renovando token: {str(e)}")
    
    def blacklist_token(self, token: str) -> bool:
        """
        Agrega un token a la blacklist
        
        Args:
            token: Token a agregar a blacklist
            
        Returns:
            True si se agregó exitosamente
        """
        try:
            # Generar hash del token para usar como clave
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            cache_key = f"{self.config.BLACKLIST_CACHE_PREFIX}{token_hash}"
            
            # Agregar a cache con timeout
            cache.set(cache_key, True, self.config.BLACKLIST_CACHE_TIMEOUT)
            
            logger.info(f"Token agregado a blacklist: {token_hash[:16]}...")
            return True
            
        except Exception as e:
            logger.error(f"Error agregando token a blacklist: {str(e)}")
            return False
    
    def _is_token_blacklisted(self, token: str) -> bool:
        """Verifica si un token está en blacklist"""
        try:
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            cache_key = f"{self.config.BLACKLIST_CACHE_PREFIX}{token_hash}"
            return cache.get(cache_key, False)
        except Exception:
            return False
    
    def get_user_from_token(self, token: str) -> Optional[User]:
        """
        Obtiene el usuario asociado a un token válido
        
        Args:
            token: Token JWT
            
        Returns:
            Usuario de Django o None si no es válido
        """
        try:
            payload = self.verify_access_token(token)
            return User.objects.get(id=payload['user_id'])
        except (JWTError, User.DoesNotExist):
            return None

# Instancia global del gestor JWT
jwt_manager = JWTManager()

# Decoradores para autenticación y autorización

def jwt_required(view_func):
    """
    Decorador que requiere un token JWT válido
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        try:
            # Obtener token del header Authorization
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            
            if not auth_header.startswith('Bearer '):
                return JsonResponse({
                    'error': 'Token requerido',
                    'message': 'Debe proporcionar un token de autorización'
                }, status=401)
            
            token = auth_header.split(' ')[1]
            
            # Verificar token
            payload = jwt_manager.verify_access_token(token)
            
            # Agregar información del usuario al request
            request.jwt_payload = payload
            request.jwt_user_id = payload['user_id']
            
            return view_func(request, *args, **kwargs)
            
        except TokenExpiredError:
            return JsonResponse({
                'error': 'Token expirado',
                'message': 'El token ha expirado, debe renovarlo'
            }, status=401)
        except TokenBlacklistedError:
            return JsonResponse({
                'error': 'Token inválido',
                'message': 'El token ha sido revocado'
            }, status=401)
        except (TokenInvalidError, JWTError):
            return JsonResponse({
                'error': 'Token inválido',
                'message': 'El token proporcionado no es válido'
            }, status=401)
        except Exception as e:
            logger.error(f"Error en jwt_required: {str(e)}")
            return JsonResponse({
                'error': 'Error de autenticación',
                'message': 'Error interno del servidor'
            }, status=500)
    
    return wrapper

def staff_required(view_func):
    """
    Decorador que requiere que el usuario sea staff
    """
    @wraps(view_func)
    @jwt_required
    def wrapper(request, *args, **kwargs):
        if not request.jwt_payload.get('is_staff', False):
            return JsonResponse({
                'error': 'Acceso denegado',
                'message': 'Requiere permisos de staff'
            }, status=403)
        
        return view_func(request, *args, **kwargs)
    
    return wrapper

def superuser_required(view_func):
    """
    Decorador que requiere que el usuario sea superuser
    """
    @wraps(view_func)
    @jwt_required
    def wrapper(request, *args, **kwargs):
        if not request.jwt_payload.get('is_superuser', False):
            return JsonResponse({
                'error': 'Acceso denegado',
                'message': 'Requiere permisos de superusuario'
            }, status=403)
        
        return view_func(request, *args, **kwargs)
    
    return wrapper

def permission_required(permission_name: str):
    """
    Decorador que requiere un permiso específico
    
    Args:
        permission_name: Nombre del permiso requerido
    """
    def decorator(view_func):
        @wraps(view_func)
        @jwt_required
        def wrapper(request, *args, **kwargs):
            user_permissions = request.jwt_payload.get('permissions', [])
            
            if permission_name not in user_permissions:
                return JsonResponse({
                    'error': 'Acceso denegado',
                    'message': f'Requiere el permiso: {permission_name}'
                }, status=403)
            
            return view_func(request, *args, **kwargs)
        
        return wrapper
    return decorator

def group_required(group_name: str):
    """
    Decorador que requiere pertenencia a un grupo específico
    
    Args:
        group_name: Nombre del grupo requerido
    """
    def decorator(view_func):
        @wraps(view_func)
        @jwt_required
        def wrapper(request, *args, **kwargs):
            user_groups = request.jwt_payload.get('groups', [])
            
            if group_name not in user_groups:
                return JsonResponse({
                    'error': 'Acceso denegado',
                    'message': f'Requiere pertenencia al grupo: {group_name}'
                }, status=403)
            
            return view_func(request, *args, **kwargs)
        
        return wrapper
    return decorator

# Funciones de utilidad

def extract_token_from_request(request) -> Optional[str]:
    """
    Extrae el token JWT del request
    
    Args:
        request: Request de Django
        
    Returns:
        Token JWT o None si no se encuentra
    """
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    
    if auth_header.startswith('Bearer '):
        return auth_header.split(' ')[1]
    
    # También buscar en cookies como fallback
    return request.COOKIES.get('access_token')

def create_jwt_response(user: User, additional_data: Dict = None) -> JsonResponse:
    """
    Crea una respuesta JSON con tokens JWT
    
    Args:
        user: Usuario de Django
        additional_data: Datos adicionales para incluir en la respuesta
        
    Returns:
        JsonResponse con tokens y datos del usuario
    """
    try:
        tokens = jwt_manager.generate_token_pair(user)
        
        response_data = {
            'success': True,
            'message': 'Autenticación exitosa',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
                'date_joined': user.date_joined.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None
            },
            'tokens': tokens
        }
        
        if additional_data:
            response_data.update(additional_data)
        
        response = JsonResponse(response_data)
        
        # Configurar cookies seguras para los tokens (opcional)
        if getattr(settings, 'JWT_USE_COOKIES', False):
            response.set_cookie(
                'access_token',
                tokens['access_token'],
                max_age=int(JWTConfig.ACCESS_TOKEN_LIFETIME.total_seconds()),
                httponly=True,
                secure=getattr(settings, 'JWT_COOKIE_SECURE', False),
                samesite='Lax'
            )
            
            response.set_cookie(
                'refresh_token',
                tokens['refresh_token'],
                max_age=int(JWTConfig.REFRESH_TOKEN_LIFETIME.total_seconds()),
                httponly=True,
                secure=getattr(settings, 'JWT_COOKIE_SECURE', False),
                samesite='Lax'
            )
        
        return response
        
    except Exception as e:
        logger.error(f"Error creando respuesta JWT: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error generando tokens de autenticación'
        }, status=500)

def logout_user(request) -> JsonResponse:
    """
    Cierra sesión del usuario agregando su token a blacklist
    
    Args:
        request: Request de Django
        
    Returns:
        JsonResponse confirmando el logout
    """
    try:
        token = extract_token_from_request(request)
        
        if token:
            jwt_manager.blacklist_token(token)
        
        response = JsonResponse({
            'success': True,
            'message': 'Sesión cerrada exitosamente'
        })
        
        # Limpiar cookies si se usan
        if getattr(settings, 'JWT_USE_COOKIES', False):
            response.delete_cookie('access_token')
            response.delete_cookie('refresh_token')
        
        return response
        
    except Exception as e:
        logger.error(f"Error en logout: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error cerrando sesión'
        }, status=500)

# Middleware personalizado para JWT

class JWTAuthenticationMiddleware:
    """
    Middleware que agrega automáticamente información JWT al request
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Intentar obtener información del usuario desde el token
        token = extract_token_from_request(request)
        
        if token:
            try:
                payload = jwt_manager.verify_access_token(token)
                request.jwt_payload = payload
                request.jwt_user_id = payload['user_id']
                request.jwt_authenticated = True
            except JWTError:
                request.jwt_authenticated = False
        else:
            request.jwt_authenticated = False
        
        response = self.get_response(request)
        return response

# Funciones de validación adicionales

def validate_token_structure(token: str) -> bool:
    """
    Valida la estructura básica de un token JWT sin verificar la firma
    
    Args:
        token: Token a validar
        
    Returns:
        True si la estructura es válida
    """
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return False
        
        # Intentar decodificar el header y payload (sin verificar firma)
        header = jwt.get_unverified_header(token)
        payload = jwt.decode(token, options={"verify_signature": False})
        
        # Verificar campos requeridos
        required_fields = ['user_id', 'username', 'iat', 'exp', 'iss', 'aud', 'type']
        
        return all(field in payload for field in required_fields)
        
    except Exception:
        return False

def get_token_expiry(token: str) -> Optional[datetime]:
    """
    Obtiene la fecha de expiración de un token sin verificar la firma
    
    Args:
        token: Token JWT
        
    Returns:
        Fecha de expiración o None si no se puede obtener
    """
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        exp_timestamp = payload.get('exp')
        
        if exp_timestamp:
            return datetime.fromtimestamp(exp_timestamp, tz=timezone.utc)
        
        return None
        
    except Exception:
        return None

def is_token_expired(token: str) -> bool:
    """
    Verifica si un token está expirado sin validar la firma
    
    Args:
        token: Token JWT
        
    Returns:
        True si está expirado
    """
    try:
        expiry = get_token_expiry(token)
        if expiry:
            return datetime.now(timezone.utc) > expiry
        return True
    except Exception:
        return True