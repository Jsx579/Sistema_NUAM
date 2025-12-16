"""
Sistema de Monitoreo y Métricas para NUAM
Implementa monitoreo de rendimiento, seguridad y salud del sistema
"""
import time
import logging
import psutil
from datetime import datetime, timedelta
from django.core.cache import cache
from django.db import connection
from django.conf import settings
from django.contrib.auth import get_user_model
from .models import Log, Calificacion

logger = logging.getLogger(__name__)
User = get_user_model()


class SystemMonitor:
    """Monitor del sistema para métricas de rendimiento y salud"""
    
    def __init__(self):
        self.cache_prefix = 'monitor_'
        self.cache_timeout = 300  # 5 minutos
    
    def get_system_metrics(self):
        """Obtener métricas del sistema"""
        cache_key = f'{self.cache_prefix}system_metrics'
        metrics = cache.get(cache_key)
        
        if not metrics:
            metrics = {
                'timestamp': datetime.now().isoformat(),
                'cpu_usage': psutil.cpu_percent(interval=1),
                'memory_usage': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent,
                'active_connections': self._get_db_connections(),
                'cache_hit_rate': self._get_cache_hit_rate(),
            }
            cache.set(cache_key, metrics, self.cache_timeout)
        
        return metrics
    
    def get_application_metrics(self):
        """Obtener métricas de la aplicación"""
        cache_key = f'{self.cache_prefix}app_metrics'
        metrics = cache.get(cache_key)
        
        if not metrics:
            now = datetime.now()
            last_24h = now - timedelta(hours=24)
            last_hour = now - timedelta(hours=1)
            
            metrics = {
                'timestamp': now.isoformat(),
                'total_users': User.objects.count(),
                'active_users_24h': self._get_active_users(last_24h),
                'active_users_1h': self._get_active_users(last_hour),
                'total_calificaciones': Calificacion.objects.count(),
                'calificaciones_24h': Calificacion.objects.filter(
                    fecha_creacion__gte=last_24h
                ).count(),
                'calificaciones_pendientes': Calificacion.objects.filter(
                    estado='Pendiente'
                ).count(),
                'logs_24h': Log.objects.filter(
                    fecha_hora__gte=last_24h
                ).count(),
                'error_rate_24h': self._get_error_rate(last_24h),
            }
            cache.set(cache_key, metrics, self.cache_timeout)
        
        return metrics
    
    def get_security_metrics(self):
        """Obtener métricas de seguridad"""
        cache_key = f'{self.cache_prefix}security_metrics'
        metrics = cache.get(cache_key)
        
        if not metrics:
            now = datetime.now()
            last_24h = now - timedelta(hours=24)
            
            # Contar intentos de login fallidos
            failed_logins = Log.objects.filter(
                fecha_hora__gte=last_24h,
                accion__icontains='login',
                detalle_cambio__icontains='incorrecto'
            ).count()
            
            # Contar accesos exitosos
            successful_logins = Log.objects.filter(
                fecha_hora__gte=last_24h,
                accion='Inicio de Sesión Exitoso'
            ).count()
            
            metrics = {
                'timestamp': now.isoformat(),
                'failed_logins_24h': failed_logins,
                'successful_logins_24h': successful_logins,
                'login_success_rate': (
                    successful_logins / (successful_logins + failed_logins) * 100
                    if (successful_logins + failed_logins) > 0 else 100
                ),
                'suspicious_activities': self._get_suspicious_activities(last_24h),
                'blocked_ips': self._get_blocked_ips(),
            }
            cache.set(cache_key, metrics, self.cache_timeout)
        
        return metrics
    
    def check_system_health(self):
        """Verificar salud general del sistema"""
        health_status = {
            'status': 'healthy',
            'checks': {},
            'timestamp': datetime.now().isoformat()
        }
        
        # Verificar base de datos
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            health_status['checks']['database'] = {'status': 'ok', 'response_time': 0}
        except Exception as e:
            health_status['checks']['database'] = {'status': 'error', 'error': str(e)}
            health_status['status'] = 'unhealthy'
        
        # Verificar caché
        try:
            cache.set('health_check', 'ok', 10)
            cache.get('health_check')
            health_status['checks']['cache'] = {'status': 'ok'}
        except Exception as e:
            health_status['checks']['cache'] = {'status': 'error', 'error': str(e)}
            health_status['status'] = 'degraded'
        
        # Verificar uso de recursos
        cpu_usage = psutil.cpu_percent()
        memory_usage = psutil.virtual_memory().percent
        
        if cpu_usage > 90:
            health_status['checks']['cpu'] = {'status': 'warning', 'usage': cpu_usage}
            health_status['status'] = 'degraded'
        else:
            health_status['checks']['cpu'] = {'status': 'ok', 'usage': cpu_usage}
        
        if memory_usage > 90:
            health_status['checks']['memory'] = {'status': 'warning', 'usage': memory_usage}
            health_status['status'] = 'degraded'
        else:
            health_status['checks']['memory'] = {'status': 'ok', 'usage': memory_usage}
        
        return health_status
    
    def _get_db_connections(self):
        """Obtener número de conexiones activas a la base de datos"""
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT count(*) FROM pg_stat_activity WHERE state = 'active'"
                )
                return cursor.fetchone()[0]
        except Exception:
            return 0
    
    def _get_cache_hit_rate(self):
        """Calcular tasa de aciertos del caché (simulado)"""
        # En un entorno real, esto se obtendría de las estadísticas del caché
        return 85.0  # Placeholder
    
    def _get_active_users(self, since):
        """Obtener usuarios activos desde una fecha"""
        return Log.objects.filter(
            fecha_hora__gte=since,
            accion='Inicio de Sesión Exitoso'
        ).values('usuario').distinct().count()
    
    def _get_error_rate(self, since):
        """Calcular tasa de errores"""
        total_logs = Log.objects.filter(fecha_hora__gte=since).count()
        error_logs = Log.objects.filter(
            fecha_hora__gte=since,
            detalle_cambio__icontains='error'
        ).count()
        
        return (error_logs / total_logs * 100) if total_logs > 0 else 0
    
    def _get_suspicious_activities(self, since):
        """Detectar actividades sospechosas"""
        suspicious_count = 0
        
        # Múltiples intentos de login fallidos del mismo usuario
        failed_attempts = Log.objects.filter(
            fecha_hora__gte=since,
            detalle_cambio__icontains='incorrecto'
        ).values('usuario').annotate(
            count=models.Count('id')
        ).filter(count__gte=5)
        
        suspicious_count += failed_attempts.count()
        
        return suspicious_count
    
    def _get_blocked_ips(self):
        """Obtener IPs bloqueadas (placeholder)"""
        # En un entorno real, esto se obtendría del firewall o sistema de seguridad
        return 0


class PerformanceMonitor:
    """Monitor de rendimiento para operaciones críticas"""
    
    def __init__(self):
        self.metrics = {}
    
    def start_timer(self, operation_name):
        """Iniciar timer para una operación"""
        self.metrics[operation_name] = {
            'start_time': time.time(),
            'operation': operation_name
        }
    
    def end_timer(self, operation_name):
        """Finalizar timer y registrar métrica"""
        if operation_name in self.metrics:
            end_time = time.time()
            duration = end_time - self.metrics[operation_name]['start_time']
            
            # Registrar en caché para análisis posterior
            cache_key = f'perf_{operation_name}_{int(end_time)}'
            cache.set(cache_key, {
                'duration': duration,
                'timestamp': datetime.now().isoformat(),
                'operation': operation_name
            }, 3600)  # 1 hora
            
            # Log si la operación es lenta
            if duration > 5.0:  # Más de 5 segundos
                logger.warning(
                    f'Operación lenta detectada: {operation_name} tomó {duration:.2f}s'
                )
            
            del self.metrics[operation_name]
            return duration
        
        return None
    
    def get_performance_summary(self, hours=24):
        """Obtener resumen de rendimiento"""
        # En un entorno real, esto consultaría métricas almacenadas
        return {
            'avg_response_time': 0.5,
            'slow_operations': 2,
            'total_operations': 150,
            'period_hours': hours
        }


# Instancias globales
system_monitor = SystemMonitor()
performance_monitor = PerformanceMonitor()


def log_security_event(event_type, details, user=None, ip_address=None):
    """Registrar evento de seguridad"""
    logger.warning(
        f'Evento de seguridad: {event_type} - {details} - Usuario: {user} - IP: {ip_address}'
    )
    
    # Crear log en base de datos
    Log.objects.create(
        usuario=user,
        accion=f'SEGURIDAD: {event_type}',
        detalle_cambio=f'{details} - IP: {ip_address}'
    )


def monitor_decorator(operation_name):
    """Decorador para monitorear rendimiento de funciones"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            performance_monitor.start_timer(operation_name)
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                performance_monitor.end_timer(operation_name)
        return wrapper
    return decorator