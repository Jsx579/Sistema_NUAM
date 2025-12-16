# Prototipo/jwt_auth_simple.py
"""
Sistema JWT simplificado para autenticación
Versión básica sin dependencias complejas
"""

import jwt
import json
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, Any
from django.conf import settings
from django.contrib.auth import get_user_model
User = get_user_model()
from django.core.cache import cache
from django.http import JsonResponse
from django.utils import timezone as django_timezone
from functools import wraps
import logging
import secrets

logger = logging.getLogger(__name__)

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

class SimpleJWTManager:
    """Gestor simplificado de tokens JWT"""
    
    def __init__(self):
        self.secret_key = getattr(settings, 'SECRET_KEY', 'default-secret-key')
        self.refresh_secret_key = self.secret_key + '_refresh'
        self.algorithm = 'HS256'
        self.access_token_lifetime = timedelta(minutes=15)
        self.refresh_token_lifetime = timedelta(days=7)
        self.issuer = 'NUAM-System'
        self.audience = 'NUAM-Users'
    
    def generate_token_pair(self, user: User) -> Dict[str, str]:
        """Genera un par de tokens para un usuario"""
        try:
            # Datos del usuario
            user_data = {
                'user_id': user.id,
                'email': user.email,
                'nombre': getattr(user, 'nombre', ''),
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
            }
            
            # Generar tokens
            access_token = self._generate_access_token(user_data)
            refresh_token = self._generate_refresh_token(user_data)
            
            return {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'token_type': 'Bearer',
                'expires_in': int(self.access_token_lifetime.total_seconds()),
                'refresh_expires_in': int(self.refresh_token_lifetime.total_seconds())
            }
            
        except Exception as e:
            logger.error(f"Error generando tokens: {str(e)}")
            raise JWTError(f"Error generando tokens: {str(e)}")
    
    def _generate_access_token(self, user_data: Dict) -> str:
        """Genera token de acceso"""
        now = datetime.now(timezone.utc)
        
        payload = {
            'user_id': user_data['user_id'],
            'email': user_data['email'],
            'nombre': user_data['nombre'],
            'is_staff': user_data['is_staff'],
            'is_superuser': user_data['is_superuser'],
            'iat': now,
            'exp': now + self.access_token_lifetime,
            'iss': self.issuer,
            'aud': self.audience,
            'type': 'access',
            'jti': secrets.token_urlsafe(16)
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def _generate_refresh_token(self, user_data: Dict) -> str:
        """Genera refresh token"""
        now = datetime.now(timezone.utc)
        
        payload = {
            'user_id': user_data['user_id'],
            'email': user_data['email'],
            'iat': now,
            'exp': now + self.refresh_token_lifetime,
            'iss': self.issuer,
            'aud': self.audience,
            'type': 'refresh',
            'jti': secrets.token_urlsafe(16)
        }
        
        return jwt.encode(payload, self.refresh_secret_key, algorithm=self.algorithm)
    
    def verify_access_token(self, token: str) -> Dict[str, Any]:
        """Verifica un access token"""
        try:
            # Verificar si está en blacklist
            if self._is_token_blacklisted(token):
                raise TokenBlacklistedError("Token está en blacklist")
            
            # Decodificar token
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
                audience=self.audience,
                issuer=self.issuer
            )
            
            # Verificar tipo
            if payload.get('type') != 'access':
                raise TokenInvalidError("Token no es de tipo access")
            
            return payload
            
        except jwt.ExpiredSignatureError:
            raise TokenExpiredError("Token expirado")
        except jwt.InvalidTokenError as e:
            raise TokenInvalidError(f"Token inválido: {str(e)}")
        except Exception as e:
            raise TokenInvalidError(f"Error verificando token: {str(e)}")
    
    def verify_refresh_token(self, token: str) -> Dict[str, Any]:
        """Verifica un refresh token"""
        try:
            # Verificar si está en blacklist
            if self._is_token_blacklisted(token):
                raise TokenBlacklistedError("Refresh token está en blacklist")
            
            # Decodificar token
            payload = jwt.decode(
                token,
                self.refresh_secret_key,
                algorithms=[self.algorithm],
                audience=self.audience,
                issuer=self.issuer
            )
            
            # Verificar tipo
            if payload.get('type') != 'refresh':
                raise TokenInvalidError("Token no es de tipo refresh")
            
            return payload
            
        except jwt.ExpiredSignatureError:
            raise TokenExpiredError("Refresh token expirado")
        except jwt.InvalidTokenError as e:
            raise TokenInvalidError(f"Refresh token inválido: {str(e)}")
        except Exception as e:
            raise TokenInvalidError(f"Error verificando refresh token: {str(e)}")
    
    def refresh_access_token(self, refresh_token: str) -> Dict[str, str]:
        """Genera nuevo access token usando refresh token"""
        try:
            # Verificar refresh token
            payload = self.verify_refresh_token(refresh_token)
            
            # Obtener usuario
            user = User.objects.get(id=payload['user_id'])
            
            # Generar nuevo access token
            user_data = {
                'user_id': user.id,
                'email': user.email,
                'nombre': getattr(user, 'nombre', ''),
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
            }
            
            new_access_token = self._generate_access_token(user_data)
            
            return {
                'access_token': new_access_token,
                'token_type': 'Bearer',
                'expires_in': int(self.access_token_lifetime.total_seconds())
            }
            
        except User.DoesNotExist:
            raise TokenInvalidError("Usuario no encontrado")
        except Exception as e:
            raise JWTError(f"Error renovando token: {str(e)}")
    
    def blacklist_token(self, token: str) -> bool:
        """Agrega token a blacklist"""
        try:
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            cache_key = f"jwt_blacklist_{token_hash}"
            cache.set(cache_key, True, timeout=86400 * 7)  # 7 días
            return True
        except Exception as e:
            logger.error(f"Error agregando token a blacklist: {str(e)}")
            return False
    
    def _is_token_blacklisted(self, token: str) -> bool:
        """Verifica si token está en blacklist"""
        try:
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            cache_key = f"jwt_blacklist_{token_hash}"
            return cache.get(cache_key, False)
        except Exception:
            return False
    
    def get_user_from_token(self, token: str) -> Optional[User]:
        """Obtiene usuario desde token"""
        try:
            payload = self.verify_access_token(token)
            return User.objects.get(id=payload['user_id'])
        except (JWTError, User.DoesNotExist):
            return None

# Instancia global
jwt_manager = SimpleJWTManager()

# Decorador básico
def jwt_required(view_func):
    """Decorador que requiere token JWT válido"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        try:
            # Obtener token
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            
            if not auth_header.startswith('Bearer '):
                return JsonResponse({
                    'error': 'Token requerido',
                    'message': 'Debe proporcionar un token de autorización'
                }, status=401)
            
            token = auth_header.split(' ')[1]
            
            # Verificar token
            payload = jwt_manager.verify_access_token(token)
            
            # Agregar info al request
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
    """Decorador que requiere permisos de staff"""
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

def extract_token_from_request(request) -> Optional[str]:
    """Extrae token del request"""
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    
    if auth_header.startswith('Bearer '):
        return auth_header.split(' ')[1]
    
    return request.COOKIES.get('access_token')

def create_jwt_response(user: User, additional_data: Dict = None) -> JsonResponse:
    """Crea respuesta JSON con tokens JWT"""
    try:
        tokens = jwt_manager.generate_token_pair(user)
        
        response_data = {
            'success': True,
            'message': 'Autenticación exitosa',
            'user': {
                'id': user.id,
                'email': user.email,
                'nombre': getattr(user, 'nombre', ''),
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
                'fecha_reg': user.fecha_reg.isoformat() if hasattr(user, 'fecha_reg') else None,
                'last_login': user.last_login.isoformat() if user.last_login else None
            },
            'tokens': tokens
        }
        
        if additional_data:
            response_data.update(additional_data)
        
        return JsonResponse(response_data)
        
    except Exception as e:
        logger.error(f"Error creando respuesta JWT: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error generando tokens de autenticación'
        }, status=500)

def logout_user(request) -> JsonResponse:
    """Cierra sesión agregando token a blacklist"""
    try:
        token = extract_token_from_request(request)
        
        if token:
            jwt_manager.blacklist_token(token)
        
        return JsonResponse({
            'success': True,
            'message': 'Sesión cerrada exitosamente'
        })
        
    except Exception as e:
        logger.error(f"Error en logout: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno',
            'message': 'Error cerrando sesión'
        }, status=500)