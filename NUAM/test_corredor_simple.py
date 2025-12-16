"""
Pruebas simplificadas para funcionalidades de Corredor
"""
import pytest
from django.test import Client
from django.urls import reverse


@pytest.mark.django_db
class TestCorredorBasico:
    """Pruebas básicas para Corredor"""
    
    def test_url_inicio_sesion_corredor_existe(self):
        """Test: URL de inicio de sesión existe"""
        url = reverse('InicioSesionCorredor')
        assert url == '/InicioSesionCorredor/'
    
    def test_url_registro_corredor_existe(self):
        """Test: URL de registro existe"""
        url = reverse('RegistroCorredor')
        assert url == '/RegistroCorredor/'
    
    def test_vista_inicio_sesion_corredor_responde(self):
        """Test: Vista de inicio de sesión responde correctamente"""
        client = Client()
        response = client.get('/InicioSesionCorredor/')
        assert response.status_code == 200
    
    def test_vista_registro_corredor_responde(self):
        """Test: Vista de registro responde correctamente"""
        client = Client()
        response = client.get('/RegistroCorredor/')
        assert response.status_code == 200
    
    def test_template_login_contiene_formulario(self):
        """Test: Template de login contiene el formulario"""
        client = Client()
        response = client.get('/InicioSesionCorredor/')
        content = response.content.decode()
        
        assert 'loginForm' in content
        assert 'username' in content
        assert 'password' in content
    
    def test_template_registro_contiene_campos(self):
        """Test: Template de registro contiene los campos necesarios"""
        client = Client()
        response = client.get('/RegistroCorredor/')
        content = response.content.decode()
        
        assert 'registroCorredorForm' in content
        assert 'email' in content
        assert 'registro_profesional' in content
        assert 'empresa' in content
    
    def test_javascript_login_cargado(self):
        """Test: JavaScript de login está referenciado"""
        client = Client()
        response = client.get('/InicioSesionCorredor/')
        content = response.content.decode()
        
        assert 'loginCorredor.js' in content
    
    def test_javascript_registro_cargado(self):
        """Test: JavaScript de registro está referenciado"""
        client = Client()
        response = client.get('/RegistroCorredor/')
        content = response.content.decode()
        
        assert 'registroCorredor.js' in content
    
    def test_navegacion_desde_bienvenida(self):
        """Test: Enlace a corredor existe en bienvenida"""
        client = Client()
        response = client.get('/Bienvenida/')
        content = response.content.decode()
        
        assert 'InicioSesionCorredor' in content
        assert 'Corredor' in content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
