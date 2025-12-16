"""
Test de Verificación Completa del Sistema NUAM
Valida que todos los componentes principales estén funcionando correctamente
"""
import pytest
from django.test import Client
from django.urls import reverse, resolve
from django.contrib.auth.hashers import make_password
from Prototipo.models import Rol, UsuarioFinal, Calificacion
from datetime import date
from decimal import Decimal


@pytest.mark.django_db
class TestVerificacionSistema:
    """Suite de tests para verificar el sistema completo"""
    
    def setup_method(self):
        """Configuración inicial para cada test"""
        self.client = Client()
        
        # Crear roles necesarios
        self.rol_admin, _ = Rol.objects.get_or_create(
            nombre='Administrador',
            defaults={'descripcion': 'Administrador del sistema'}
        )
        self.rol_auditor, _ = Rol.objects.get_or_create(
            nombre='Auditor',
            defaults={'descripcion': 'Auditor del sistema'}
        )
        self.rol_corredor, _ = Rol.objects.get_or_create(
            nombre='Corredor',
            defaults={'descripcion': 'Corredor de bolsa'}
        )
    
    # ========================================================================
    # TESTS DE URLS Y VISTAS
    # ========================================================================
    
    def test_urls_principales_existen(self):
        """Verificar que todas las URLs principales estén configuradas"""
        urls_principales = [
            'Bienvenida',
            'InicioSesion',
            'InicioSesionAuditor',
            'InicioSesionCorredor',
            'RegistroUsuario',
            'RegistroAuditor',
            'RegistroCorredor',
            'ClasificacionesTributarias',
            'CargaArchivo',
            'Reportes',
        ]
        
        for url_name in urls_principales:
            url = reverse(url_name)
            assert url is not None, f"URL {url_name} no existe"
            assert len(url) > 0, f"URL {url_name} está vacía"
    
    def test_vistas_principales_responden(self):
        """Verificar que las vistas principales respondan correctamente"""
        vistas_publicas = [
            'Bienvenida',
            'InicioSesion',
            'InicioSesionAuditor',
            'InicioSesionCorredor',
            'RegistroUsuario',
            'RegistroAuditor',
            'RegistroCorredor',
        ]
        
        for vista in vistas_publicas:
            url = reverse(vista)
            response = self.client.get(url)
            assert response.status_code in [200, 302], \
                f"Vista {vista} no responde correctamente (status: {response.status_code})"
    
    def test_urls_paneles_existen(self):
        """Verificar que las URLs de paneles estén configuradas"""
        paneles = [
            'PanelAdministrador',
            'PanelAuditor',
            'PanelCorredor',
        ]
        
        for panel in paneles:
            url = reverse(panel)
            assert url is not None, f"Panel {panel} no existe"
    
    # ========================================================================
    # TESTS DE MODELOS
    # ========================================================================
    
    def test_modelo_rol_funciona(self):
        """Verificar que el modelo Rol funciona correctamente"""
        rol = Rol.objects.create(
            nombre='Test Rol',
            descripcion='Rol de prueba'
        )
        
        assert rol.id is not None
        assert rol.nombre == 'Test Rol'
        assert str(rol) == 'Test Rol'
        
        # Limpiar
        rol.delete()
    
    def test_modelo_usuario_funciona(self):
        """Verificar que el modelo UsuarioFinal funciona correctamente"""
        # Limpiar usuarios existentes
        UsuarioFinal.objects.filter(email='test@verificacion.com').delete()
        
        usuario = UsuarioFinal.objects.create(
            email='test@verificacion.com',
            nombre='Usuario Test',
            password=make_password('TestPass123!'),
            rol=self.rol_admin
        )
        
        assert usuario.id is not None
        assert usuario.email == 'test@verificacion.com'
        assert usuario.rol == self.rol_admin
        assert usuario.is_active is True
        
        # Limpiar
        usuario.delete()
    
    def test_modelo_calificacion_funciona(self):
        """Verificar que el modelo Calificacion funciona correctamente"""
        # Crear usuario para la calificación
        UsuarioFinal.objects.filter(email='test@calificacion.com').delete()
        usuario = UsuarioFinal.objects.create(
            email='test@calificacion.com',
            nombre='Usuario Calificacion',
            password=make_password('TestPass123!'),
            rol=self.rol_corredor
        )
        
        calificacion = Calificacion.objects.create(
            ejercicio=2024,
            instrumento='TEST_VERIF',
            fecha_pago=date(2024, 12, 31),
            descripcion='Test Verificación',
            secuencia=10001,
            mercado='RF',
            dividendo=Decimal('100.00'),
            valor_historico=Decimal('1000000.00'),
            tipo_sociedad='A',
            origen='MANUAL',
            usuario_creador=usuario
        )
        
        assert calificacion.id is not None
        assert calificacion.ejercicio == 2024
        assert calificacion.instrumento == 'TEST_VERIF'
        assert calificacion.usuario_creador == usuario
        
        # Limpiar
        calificacion.delete()
        usuario.delete()
    
    # ========================================================================
    # TESTS DE AUTENTICACIÓN
    # ========================================================================
    
    def test_sistema_autenticacion_usuario(self):
        """Verificar que el sistema de autenticación funciona"""
        # Limpiar usuarios existentes
        UsuarioFinal.objects.filter(email='auth@test.com').delete()
        
        # Crear usuario
        usuario = UsuarioFinal.objects.create_user(
            email='auth@test.com',
            nombre='Auth Test',
            password='TestPass123!',
            rol=self.rol_admin
        )
        
        # Intentar login
        login_exitoso = self.client.login(
            username='auth@test.com',
            password='TestPass123!'
        )
        
        assert login_exitoso, "El login debería ser exitoso"
        
        # Limpiar
        self.client.logout()
        usuario.delete()
    
    def test_roles_estan_configurados(self):
        """Verificar que todos los roles necesarios existen"""
        roles_requeridos = ['Administrador', 'Auditor', 'Corredor']
        
        for rol_nombre in roles_requeridos:
            rol = Rol.objects.filter(nombre=rol_nombre).first()
            assert rol is not None, f"Rol {rol_nombre} no existe"
            assert rol.nombre == rol_nombre
    
    # ========================================================================
    # TESTS DE TEMPLATES
    # ========================================================================
    
    def test_templates_corredor_existen(self):
        """Verificar que los templates de corredor existen y funcionan"""
        urls_corredor = [
            'InicioSesionCorredor',
            'RegistroCorredor',
        ]
        
        for url_name in urls_corredor:
            url = reverse(url_name)
            response = self.client.get(url)
            
            assert response.status_code == 200, \
                f"Template {url_name} no responde (status: {response.status_code})"
            
            # Verificar que el template se renderiza
            assert len(response.content) > 0, \
                f"Template {url_name} está vacío"
    
    def test_templates_auditor_existen(self):
        """Verificar que los templates de auditor existen"""
        url = reverse('InicioSesionAuditor')
        response = self.client.get(url)
        
        assert response.status_code == 200
        assert len(response.content) > 0
    
    def test_template_bienvenida_funciona(self):
        """Verificar que el template de bienvenida funciona"""
        url = reverse('Bienvenida')
        response = self.client.get(url)
        
        assert response.status_code == 200
        assert b'NUAM' in response.content or b'Bienvenida' in response.content
    
    # ========================================================================
    # TESTS DE API
    # ========================================================================
    
    def test_api_urls_configuradas(self):
        """Verificar que las URLs de API están configuradas"""
        from rest_framework.test import APIClient
        
        api_client = APIClient()
        
        # Intentar acceder a la API (sin autenticación debería dar 401 o 403)
        response = api_client.get('/api/calificaciones/')
        
        # Si da 401/403 significa que la API está configurada
        # Si da 404 significa que no existe
        assert response.status_code in [401, 403], \
            f"API no está configurada correctamente (status: {response.status_code})"
    
    # ========================================================================
    # TESTS DE INTEGRIDAD
    # ========================================================================
    
    def test_base_datos_conectada(self):
        """Verificar que la base de datos está conectada"""
        # Si podemos contar roles, la BD está conectada
        count = Rol.objects.count()
        assert count >= 0, "No se puede conectar a la base de datos"
    
    def test_migraciones_aplicadas(self):
        """Verificar que las migraciones están aplicadas"""
        # Si podemos crear un rol, las migraciones están aplicadas
        try:
            rol_test = Rol.objects.create(
                nombre='Test Migraciones',
                descripcion='Test'
            )
            rol_test.delete()
            migraciones_ok = True
        except Exception:
            migraciones_ok = False
        
        assert migraciones_ok, "Las migraciones no están aplicadas correctamente"
    
    def test_relaciones_modelos_funcionan(self):
        """Verificar que las relaciones entre modelos funcionan"""
        # Limpiar
        UsuarioFinal.objects.filter(email='relacion@test.com').delete()
        
        # Crear usuario con rol
        usuario = UsuarioFinal.objects.create(
            email='relacion@test.com',
            nombre='Test Relacion',
            password=make_password('TestPass123!'),
            rol=self.rol_admin
        )
        
        # Verificar relación
        assert usuario.rol is not None
        assert usuario.rol.nombre == 'Administrador'
        
        # Verificar relación inversa
        usuarios_admin = UsuarioFinal.objects.filter(rol=self.rol_admin)
        assert usuarios_admin.count() >= 1
        
        # Limpiar
        usuario.delete()
    
    # ========================================================================
    # TESTS DE FUNCIONALIDADES CLAVE
    # ========================================================================
    
    def test_crud_calificacion_completo(self):
        """Verificar que el CRUD de calificaciones funciona"""
        # Limpiar
        UsuarioFinal.objects.filter(email='crud@test.com').delete()
        
        # Crear usuario
        usuario = UsuarioFinal.objects.create(
            email='crud@test.com',
            nombre='CRUD Test',
            password=make_password('TestPass123!'),
            rol=self.rol_corredor
        )
        
        # CREATE
        calificacion = Calificacion.objects.create(
            ejercicio=2024,
            instrumento='CRUD_TEST',
            fecha_pago=date(2024, 12, 31),
            descripcion='Test CRUD',
            secuencia=10002,
            mercado='RV',
            usuario_creador=usuario
        )
        assert calificacion.id is not None
        
        # READ
        cal_leida = Calificacion.objects.get(id=calificacion.id)
        assert cal_leida.instrumento == 'CRUD_TEST'
        
        # UPDATE
        cal_leida.descripcion = 'Test CRUD Actualizado'
        cal_leida.save()
        cal_actualizada = Calificacion.objects.get(id=calificacion.id)
        assert cal_actualizada.descripcion == 'Test CRUD Actualizado'
        
        # DELETE
        cal_id = calificacion.id
        calificacion.delete()
        assert Calificacion.objects.filter(id=cal_id).count() == 0
        
        # Limpiar
        usuario.delete()
    
    def test_sistema_permisos_basico(self):
        """Verificar que el sistema de permisos básico funciona"""
        # Limpiar
        UsuarioFinal.objects.filter(email='permisos@test.com').delete()
        
        # Crear usuario sin permisos especiales
        usuario = UsuarioFinal.objects.create(
            email='permisos@test.com',
            nombre='Permisos Test',
            password=make_password('TestPass123!'),
            rol=self.rol_corredor,
            is_staff=False,
            is_superuser=False
        )
        
        assert usuario.is_staff is False
        assert usuario.is_superuser is False
        assert usuario.is_active is True
        
        # Limpiar
        usuario.delete()


@pytest.mark.django_db
class TestVerificacionAvanzada:
    """Tests avanzados de verificación del sistema"""
    
    def test_multiples_usuarios_diferentes_roles(self):
        """Verificar que se pueden crear usuarios con diferentes roles"""
        # Limpiar
        UsuarioFinal.objects.filter(email__contains='multi@test.com').delete()
        
        # Crear roles
        rol_admin, _ = Rol.objects.get_or_create(
            nombre='Administrador',
            defaults={'descripcion': 'Admin'}
        )
        rol_auditor, _ = Rol.objects.get_or_create(
            nombre='Auditor',
            defaults={'descripcion': 'Auditor'}
        )
        rol_corredor, _ = Rol.objects.get_or_create(
            nombre='Corredor',
            defaults={'descripcion': 'Corredor'}
        )
        
        # Crear usuarios
        admin = UsuarioFinal.objects.create(
            email='admin_multi@test.com',
            nombre='Admin',
            password=make_password('Pass123!'),
            rol=rol_admin
        )
        
        auditor = UsuarioFinal.objects.create(
            email='auditor_multi@test.com',
            nombre='Auditor',
            password=make_password('Pass123!'),
            rol=rol_auditor
        )
        
        corredor = UsuarioFinal.objects.create(
            email='corredor_multi@test.com',
            nombre='Corredor',
            password=make_password('Pass123!'),
            rol=rol_corredor
        )
        
        # Verificar
        assert admin.rol.nombre == 'Administrador'
        assert auditor.rol.nombre == 'Auditor'
        assert corredor.rol.nombre == 'Corredor'
        
        # Limpiar
        admin.delete()
        auditor.delete()
        corredor.delete()
    
    def test_calificaciones_por_usuario(self):
        """Verificar que se pueden filtrar calificaciones por usuario"""
        # Limpiar
        UsuarioFinal.objects.filter(email='filtro@test.com').delete()
        
        rol_corredor, _ = Rol.objects.get_or_create(
            nombre='Corredor',
            defaults={'descripcion': 'Corredor'}
        )
        
        usuario = UsuarioFinal.objects.create(
            email='filtro@test.com',
            nombre='Filtro Test',
            password=make_password('Pass123!'),
            rol=rol_corredor
        )
        
        # Crear calificaciones
        cal1 = Calificacion.objects.create(
            ejercicio=2024,
            instrumento='FILTRO1',
            fecha_pago=date(2024, 12, 31),
            secuencia=10003,
            mercado='RF',
            usuario_creador=usuario
        )
        
        cal2 = Calificacion.objects.create(
            ejercicio=2024,
            instrumento='FILTRO2',
            fecha_pago=date(2024, 12, 31),
            secuencia=10004,
            mercado='RV',
            usuario_creador=usuario
        )
        
        # Filtrar
        calificaciones = Calificacion.objects.filter(usuario_creador=usuario)
        assert calificaciones.count() >= 2
        
        # Limpiar
        cal1.delete()
        cal2.delete()
        usuario.delete()


# ============================================================================
# FUNCIÓN PARA EJECUTAR TODOS LOS TESTS
# ============================================================================

def ejecutar_verificacion_completa():
    """
    Función auxiliar para ejecutar todos los tests de verificación
    Uso: python -m pytest test_verificacion_sistema.py -v
    """
    pass


if __name__ == "__main__":
    print("Ejecutar con: python -m pytest test_verificacion_sistema.py -v")
