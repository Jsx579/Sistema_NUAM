"""
Middleware de Seguridad Personalizado para NUAM
Implementa protecciones adicionales contra ataques comunes
"""
import time
import logging
from datetime import datetime, timedelta
from django.core.cache import cache
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import render
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
from .monitoring import log_security_event

logger = logging.getLogger('security')


class SecurityMiddleware(MiddlewareMixin):
    """Middleware de seguridad para protección contra ataques"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.rate_limit_window = 300  # 5 minutos
        self.max_requests_per_window = 100
        self.max_login_attempts = 5
        self.login_lockout_time = 900  # 15 minutos
        # Compatibilidad con Django async
        self.async_mode = False
        
    def process_request(self, request):
        """Procesar request entrante"""
        client_ip = self.get_client_ip(request)
        
        # Verificar si la IP está bloqueada
        if self.is_ip_blocked(client_ip):
            log_security_event(
                'IP_BLOCKED_ACCESS_ATTEMPT',
                f'Intento de acceso desde IP bloqueada',
                ip_address=client_ip
            )
            return HttpResponseForbidden('Acceso denegado')
        
        # Rate limiting
        if self.is_rate_limited(client_ip):
            log_security_event(
                'RATE_LIMIT_EXCEEDED',
                f'Límite de requests excedido',
                ip_address=client_ip
            )
            return JsonResponse({
                'error': 'Demasiadas solicitudes. Intente más tarde.'
            }, status=429)
        
        # Detectar patrones sospechosos en la URL
        if self.detect_suspicious_patterns(request):
            log_security_event(
                'SUSPICIOUS_URL_PATTERN',
                f'Patrón sospechoso en URL: {request.path}',
                user=getattr(request, 'user', None),
                ip_address=client_ip
            )
            return HttpResponseForbidden('Solicitud no válida')
        
        return None
    
    def process_response(self, request, response):
        """Procesar response saliente"""
        # Agregar headers de seguridad adicionales
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Content Security Policy
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "img-src 'self' data: https:; "
            "font-src 'self' https://cdn.jsdelivr.net; "
            "connect-src 'self';"
        )
        response['Content-Security-Policy'] = csp
        
        return response
    
    def get_client_ip(self, request):
        """Obtener IP real del cliente"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def is_ip_blocked(self, ip):
        """Verificar si una IP está bloqueada"""
        blocked_key = f'blocked_ip_{ip}'
        return cache.get(blocked_key, False)
    
    def block_ip(self, ip, duration=3600):
        """Bloquear una IP por un tiempo determinado"""
        blocked_key = f'blocked_ip_{ip}'
        cache.set(blocked_key, True, duration)
        logger.warning(f'IP bloqueada: {ip} por {duration} segundos')
    
    def is_rate_limited(self, ip):
        """Verificar rate limiting por IP"""
        rate_key = f'rate_limit_{ip}'
        current_requests = cache.get(rate_key, 0)
        
        if current_requests >= self.max_requests_per_window:
            return True
        
        # Incrementar contador
        cache.set(rate_key, current_requests + 1, self.rate_limit_window)
        return False
    
    def detect_suspicious_patterns(self, request):
        """Detectar patrones sospechosos en requests"""
        suspicious_patterns = [
            # SQL Injection patterns
            r'(\bunion\b.*\bselect\b)',
            r'(\bor\b.*=.*\bor\b)',
            r'(--|#|/\*)',
            
            # XSS patterns
            r'<script[^>]*>',
            r'javascript:',
            r'on\w+\s*=',
            
            # Path traversal
            r'\.\./.*\.\.',
            r'\.\.\\.*\.\.',
            
            # Command injection
            r'[;&|`$]',
        ]
        
        # Verificar URL y parámetros
        full_path = request.get_full_path()
        
        import re
        for pattern in suspicious_patterns:
            if re.search(pattern, full_path, re.IGNORECASE):
                return True
        
        # Verificar POST data si existe
        if request.method == 'POST' and hasattr(request, 'POST'):
            for key, value in request.POST.items():
                for pattern in suspicious_patterns:
                    if re.search(pattern, str(value), re.IGNORECASE):
                        return True
        
        return False


class LoginSecurityMiddleware(MiddlewareMixin):
    """Middleware específico para seguridad de login"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.max_attempts = 5
        self.lockout_time = 900  # 15 minutos
        # Compatibilidad con Django async
        self.async_mode = False
    
    def process_request(self, request):
        """Procesar intentos de login"""
        if request.path == '/InicioSesion/' and request.method == 'POST':
            client_ip = self.get_client_ip(request)
            email = request.POST.get('email', '')
            
            # Verificar si el usuario/IP está bloqueado por intentos fallidos
            if self.is_login_blocked(email, client_ip):
                log_security_event(
                    'LOGIN_BLOCKED_ATTEMPT',
                    f'Intento de login bloqueado para {email}',
                    ip_address=client_ip
                )
                return render(request, 'inicioSesion.html', {
                    'error_message': 'Cuenta temporalmente bloqueada por múltiples intentos fallidos. Intente más tarde.',
                    'form': None
                })
        
        return None
    
    def process_response(self, request, response):
        """Procesar respuesta de login"""
        if request.path == '/InicioSesion/' and request.method == 'POST':
            client_ip = self.get_client_ip(request)
            email = request.POST.get('email', '')
            
            # Si hay error en la respuesta, incrementar contador de fallos
            if hasattr(response, 'context_data') and response.context_data:
                if 'error_message' in response.context_data:
                    self.record_failed_login(email, client_ip)
            elif 'error_message' in str(response.content):
                self.record_failed_login(email, client_ip)
        
        return response
    
    def get_client_ip(self, request):
        """Obtener IP del cliente"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def is_login_blocked(self, email, ip):
        """Verificar si login está bloqueado"""
        email_key = f'login_attempts_{email}'
        ip_key = f'login_attempts_ip_{ip}'
        
        email_attempts = cache.get(email_key, 0)
        ip_attempts = cache.get(ip_key, 0)
        
        return email_attempts >= self.max_attempts or ip_attempts >= self.max_attempts
    
    def record_failed_login(self, email, ip):
        """Registrar intento de login fallido"""
        email_key = f'login_attempts_{email}'
        ip_key = f'login_attempts_ip_{ip}'
        
        # Incrementar contadores
        email_attempts = cache.get(email_key, 0) + 1
        ip_attempts = cache.get(ip_key, 0) + 1
        
        cache.set(email_key, email_attempts, self.lockout_time)
        cache.set(ip_key, ip_attempts, self.lockout_time)
        
        # Log del intento fallido
        log_security_event(
            'FAILED_LOGIN_ATTEMPT',
            f'Intento fallido #{email_attempts} para {email}',
            ip_address=ip
        )
        
        # Bloquear si se alcanza el límite
        if email_attempts >= self.max_attempts:
            log_security_event(
                'LOGIN_ACCOUNT_LOCKED',
                f'Cuenta bloqueada por múltiples intentos: {email}',
                ip_address=ip
            )
        
        if ip_attempts >= self.max_attempts:
            log_security_event(
                'LOGIN_IP_LOCKED',
                f'IP bloqueada por múltiples intentos: {ip}',
                ip_address=ip
            )


class AuditMiddleware(MiddlewareMixin):
    """Middleware para auditoría de acciones críticas"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.critical_paths = [
            '/PanelAdministrador/',
            '/calificacion/crear/',
            '/calificacion/editar/',
            '/calificacion/eliminar/',
        ]
        # Compatibilidad con Django async
        self.async_mode = False
    
    def process_request(self, request):
        """Auditar requests a rutas críticas"""
        if any(request.path.startswith(path) for path in self.critical_paths):
            client_ip = self.get_client_ip(request)
            
            log_security_event(
                'CRITICAL_PATH_ACCESS',
                f'Acceso a ruta crítica: {request.path}',
                user=getattr(request, 'user', None),
                ip_address=client_ip
            )
        
        return None
    
    def get_client_ip(self, request):
        """Obtener IP del cliente"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class PerformanceMiddleware(MiddlewareMixin):
    """Middleware para monitoreo de rendimiento"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        # Compatibilidad con Django async
        self.async_mode = False
    
    def process_request(self, request):
        """Iniciar timer de request"""
        request._start_time = time.time()
    
    def process_response(self, request, response):
        """Calcular tiempo de respuesta"""
        if hasattr(request, '_start_time'):
            duration = time.time() - request._start_time
            
            # Log requests lentos
            if duration > 2.0:  # Más de 2 segundos
                logger.warning(
                    f'Request lento: {request.path} tomó {duration:.2f}s'
                )
            
            # Agregar header con tiempo de respuesta
            response['X-Response-Time'] = f'{duration:.3f}s'
        
        return response