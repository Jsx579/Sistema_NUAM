# Prototipo/api_urls.py
"""
URLs para API REST
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import (
    RolViewSet, UsuarioFinalViewSet, CalificacionViewSet,
    FactorViewSet, LogViewSet, NotificacionViewSet, ArchivoCargaViewSet,
    # Endpoints JWT
    jwt_login, jwt_refresh, jwt_logout, jwt_verify,
    jwt_user_profile, jwt_change_password, jwt_admin_stats
)

# Router para endpoints estándar
router = DefaultRouter()
router.register(r'roles', RolViewSet, basename='rol')
router.register(r'usuarios', UsuarioFinalViewSet, basename='usuario')
router.register(r'calificaciones', CalificacionViewSet, basename='calificacion')
router.register(r'factores', FactorViewSet, basename='factor')
router.register(r'logs', LogViewSet, basename='log')
router.register(r'notificaciones', NotificacionViewSet, basename='notificacion')
router.register(r'archivos', ArchivoCargaViewSet, basename='archivo')

urlpatterns = [
    # Endpoints estándar de ViewSets
    path('', include(router.urls)),
    
    # Endpoints JWT para autenticación
    path('auth/login/', jwt_login, name='jwt_login'),
    path('auth/refresh/', jwt_refresh, name='jwt_refresh'),
    path('auth/logout/', jwt_logout, name='jwt_logout'),
    path('auth/verify/', jwt_verify, name='jwt_verify'),
    path('auth/profile/', jwt_user_profile, name='jwt_user_profile'),
    path('auth/change-password/', jwt_change_password, name='jwt_change_password'),
    path('auth/admin/stats/', jwt_admin_stats, name='jwt_admin_stats'),
]
