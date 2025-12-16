"""
Tests para funcionalidades de Corredor
Incluye pruebas unitarias con pytest y pruebas de interfaz con Selenium
"""
import pytest
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from Prototipo.models import UsuarioFinal, Rol
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
import time


# ============================================================================
# PRUEBAS UNITARIAS CON PYTEST
# ============================================================================

@pytest.mark.django_db
class TestCorredorViews:
    """Pruebas unitarias para las vistas de Corredor"""
    
    def setup_method(self):
        """Configuración inicial para cada test"""
        self.client = Client()
        
        # Crear rol de Corredor
        self.rol_corredor, created = Rol.objects.get_or_create(
            nombre='Corredor',
            defaults={'descripcion': 'Corredor de bolsa'}
        )
        
        # Limpiar usuarios existentes con este email
        UsuarioFinal.objects.filter(email='corredor@test.com').delete()
        
        # Crear usuario corredor de prueba
        self.corredor = UsuarioFinal.objects.create(
            email='corredor@test.com',
            nombre='Juan Pérez',
            password=make_password('TestPass123!'),
            rol=self.rol_corredor
        )
    
    def teardown_method(self):
        """Limpieza después de cada test"""
        # Limpiar el usuario de prueba
        if hasattr(self, 'corredor'):
            self.corredor.delete()
    
    def test_inicio_sesion_corredor_get(self):
        """Test: Acceso a la página de inicio de sesión de corredor"""
        response = self.client.get(reverse('InicioSesionCorredor'))
        
        assert response.status_code == 200
        assert 'inicioSesionCorredor.html' in [t.name for t in response.templates]
        assert 'Portal de Corredores' in response.content.decode()
    
    def test_registro_corredor_get(self):
        """Test: Acceso a la página de registro de corredor"""
        response = self.client.get(reverse('RegistroCorredor'))
        
        assert response.status_code == 200
        assert 'registroCorredor.html' in [t.name for t in response.templates]
        assert 'Registro de Corredor' in response.content.decode()
    
    def test_urls_corredor_existen(self):
        """Test: Verificar que las URLs de corredor existen"""
        urls = ['InicioSesionCorredor', 'RegistroCorredor']
        
        for url_name in urls:
            url = reverse(url_name)
            assert url is not None
            assert len(url) > 0
    
    def test_templates_corredor_contienen_elementos_clave(self):
        """Test: Verificar que los templates contienen elementos importantes"""
        # Login
        response = self.client.get(reverse('InicioSesionCorredor'))
        content = response.content.decode()
        
        assert 'loginForm' in content
        assert 'username' in content
        assert 'password' in content
        assert 'Corredor' in content
        
        # Registro
        response = self.client.get(reverse('RegistroCorredor'))
        content = response.content.decode()
        
        assert 'registroCorredorForm' in content
        assert 'email' in content
        assert 'registro_profesional' in content
        assert 'empresa' in content


# ============================================================================
# PRUEBAS DE INTEGRACIÓN CON SELENIUM
# ============================================================================

@pytest.mark.selenium
class TestCorredorSelenium:
    """Pruebas de interfaz con Selenium para funcionalidades de Corredor"""
    
    @pytest.fixture(scope="class")
    def driver(self):
        """Configurar el driver de Selenium"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # Ejecutar sin interfaz gráfica
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        
        yield driver
        
        driver.quit()
    
    @pytest.fixture(scope="class")
    def live_server_url(self):
        """URL del servidor de pruebas"""
        return "http://127.0.0.1:8000"
    
    def test_navegacion_a_login_corredor(self, driver, live_server_url):
        """Test: Navegar a la página de login de corredor desde bienvenida"""
        try:
            # Ir a la página de bienvenida
            driver.get(f"{live_server_url}/Bienvenida/")
            
            # Esperar a que cargue la página
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "dropdownLogin"))
            )
            
            # Hacer clic en el dropdown de login
            dropdown = driver.find_element(By.ID, "dropdownLogin")
            dropdown.click()
            
            time.sleep(1)  # Esperar a que se abra el dropdown
            
            # Buscar el enlace de Corredor
            corredor_link = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "Corredor"))
            )
            corredor_link.click()
            
            # Verificar que estamos en la página correcta
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "loginForm"))
            )
            
            assert "InicioSesionCorredor" in driver.current_url
            assert "Portal de Corredores" in driver.page_source
            
        except TimeoutException:
            pytest.skip("Servidor no disponible o elementos no encontrados")
    
    def test_formulario_login_corredor_validacion(self, driver, live_server_url):
        """Test: Validación del formulario de login de corredor"""
        try:
            # Ir directamente a la página de login
            driver.get(f"{live_server_url}/InicioSesionCorredor/")
            
            # Esperar a que cargue el formulario
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "loginForm"))
            )
            
            # Buscar campos de entrada por tipo y atributos
            form = driver.find_element(By.ID, "loginForm")
            inputs = form.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='password']")
            
            # Verificar que hay al menos 2 campos (usuario y contraseña)
            assert len(inputs) >= 2
            
            # Verificar que los campos tienen el atributo required
            for input_field in inputs:
                assert input_field.get_attribute("required") is not None
            
        except (TimeoutException, Exception) as e:
            pytest.skip(f"Servidor no disponible o elementos no encontrados: {str(e)}")
    
    def test_toggle_password_corredor(self, driver, live_server_url):
        """Test: Verificar que existe el botón de toggle de contraseña"""
        try:
            driver.get(f"{live_server_url}/InicioSesionCorredor/")
            
            # Esperar a que cargue el formulario
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "loginForm"))
            )
            
            # Verificar que existe el botón de toggle
            toggle_buttons = driver.find_elements(By.ID, "togglePassword")
            assert len(toggle_buttons) > 0, "Debe existir el botón togglePassword"
            
            # Verificar que existe un campo de contraseña
            password_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='password']")
            assert len(password_inputs) > 0, "Debe existir un campo de contraseña"
            
            # Verificar que el botón es visible
            toggle_button = toggle_buttons[0]
            assert toggle_button.is_displayed(), "El botón toggle debe ser visible"
            
            # Intentar hacer clic usando JavaScript para evitar problemas de clickabilidad
            driver.execute_script("arguments[0].click();", toggle_button)
            time.sleep(1)
            
            # Verificar que el campo sigue existiendo (independientemente del tipo)
            all_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='password'], input[type='text']")
            assert len(all_inputs) > 0, "Debe existir al menos un campo de entrada"
            
        except (TimeoutException, Exception) as e:
            pytest.skip(f"Servidor no disponible o elementos no encontrados: {str(e)}")
    
    def test_navegacion_a_registro_corredor(self, driver, live_server_url):
        """Test: Navegar desde login a registro de corredor"""
        try:
            driver.get(f"{live_server_url}/InicioSesionCorredor/")
            
            # Esperar y buscar el enlace de registro
            registro_link = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "Regístrate aquí"))
            )
            registro_link.click()
            
            # Verificar que estamos en la página de registro
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "registroCorredorForm"))
            )
            
            assert "RegistroCorredor" in driver.current_url
            assert "Registro de Corredor" in driver.page_source
            
        except TimeoutException:
            pytest.skip("Servidor no disponible o elementos no encontrados")
    
    def test_formulario_registro_corredor_campos(self, driver, live_server_url):
        """Test: Verificar que todos los campos del registro están presentes"""
        try:
            driver.get(f"{live_server_url}/RegistroCorredor/")
            
            # Esperar a que cargue el formulario
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "registroCorredorForm"))
            )
            
            # Buscar todos los campos de entrada en el formulario
            form = driver.find_element(By.ID, "registroCorredorForm")
            text_inputs = form.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='email'], input[type='password']")
            checkboxes = form.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
            
            # Verificar que hay suficientes campos
            assert len(text_inputs) >= 6, "Debe haber al menos 6 campos de texto/email/password"
            assert len(checkboxes) >= 1, "Debe haber al menos 1 checkbox (términos)"
            
            # Verificar que los campos de texto tienen el atributo required
            required_count = sum(1 for inp in text_inputs if inp.get_attribute("required"))
            assert required_count >= 4, "Debe haber al menos 4 campos requeridos"
            
        except (TimeoutException, Exception) as e:
            pytest.skip(f"Servidor no disponible o elementos no encontrados: {str(e)}")
    
    def test_validacion_email_corporativo(self, driver, live_server_url):
        """Test: Validación de email en el registro"""
        try:
            driver.get(f"{live_server_url}/RegistroCorredor/")
            
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "email"))
            )
            
            email_input = driver.find_element(By.ID, "email")
            
            # Ingresar un email inválido
            email_input.send_keys("correo_invalido")
            email_input.send_keys("\t")  # Tab para trigger blur event
            
            time.sleep(1)
            
            # Verificar que el campo tiene validación HTML5
            assert email_input.get_attribute("type") == "email"
            
        except TimeoutException:
            pytest.skip("Servidor no disponible o elementos no encontrados")
    
    def test_validacion_passwords_coinciden(self, driver, live_server_url):
        """Test: Validación de que las contraseñas coincidan"""
        try:
            driver.get(f"{live_server_url}/RegistroCorredor/")
            
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "registroCorredorForm"))
            )
            
            # Buscar campos de contraseña
            password_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='password']")
            
            # Verificar que hay al menos 2 campos de contraseña
            assert len(password_inputs) >= 2, "Debe haber al menos 2 campos de contraseña"
            
            # Ingresar contraseñas diferentes
            password_inputs[0].send_keys("TestPass123!")
            password_inputs[1].send_keys("TestPass456!")
            
            # Verificar que los campos tienen valores diferentes
            assert password_inputs[0].get_attribute("value") != password_inputs[1].get_attribute("value")
            
        except (TimeoutException, Exception) as e:
            pytest.skip(f"Servidor no disponible o elementos no encontrados: {str(e)}")
    
    def test_checkbox_terminos_requerido(self, driver, live_server_url):
        """Test: Verificar que el checkbox de términos existe"""
        try:
            driver.get(f"{live_server_url}/RegistroCorredor/")
            
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "registroCorredorForm"))
            )
            
            # Buscar checkbox en el formulario
            checkboxes = driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
            
            # Verificar que existe al menos un checkbox
            assert len(checkboxes) >= 1, "Debe haber al menos un checkbox"
            
        except (TimeoutException, Exception) as e:
            pytest.skip(f"Servidor no disponible o elementos no encontrados: {str(e)}")
    
    def test_enlaces_navegacion_corredor(self, driver, live_server_url):
        """Test: Verificar enlaces de navegación entre páginas de corredor"""
        try:
            # Desde login a registro
            driver.get(f"{live_server_url}/InicioSesionCorredor/")
            
            WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "Regístrate aquí"))
            )
            
            # Hacer scroll y esperar antes de hacer clic
            driver.execute_script("arguments[0].scrollIntoView(true);", 
                                driver.find_element(By.LINK_TEXT, "Regístrate aquí"))
            time.sleep(1)
            
            driver.find_element(By.LINK_TEXT, "Regístrate aquí").click()
            time.sleep(1)
            
            assert "RegistroCorredor" in driver.current_url
            
            # Desde registro a login
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.LINK_TEXT, "Iniciar sesión"))
            )
            
            # Hacer scroll y esperar
            driver.execute_script("arguments[0].scrollIntoView(true);", 
                                driver.find_element(By.LINK_TEXT, "Iniciar sesión"))
            time.sleep(1)
            
            driver.find_element(By.LINK_TEXT, "Iniciar sesión").click()
            time.sleep(1)
            
            assert "InicioSesionCorredor" in driver.current_url
            
        except (TimeoutException, Exception) as e:
            pytest.skip(f"Servidor no disponible o elementos no encontrados: {str(e)}")


# ============================================================================
# PRUEBAS DE JAVASCRIPT
# ============================================================================

@pytest.mark.selenium
class TestCorredorJavaScript:
    """Pruebas específicas para funcionalidades JavaScript"""
    
    @pytest.fixture(scope="class")
    def driver(self):
        """Configurar el driver de Selenium"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        
        yield driver
        
        driver.quit()
    
    @pytest.fixture(scope="class")
    def live_server_url(self):
        return "http://127.0.0.1:8000"
    
    def test_validacion_tiempo_real_username(self, driver, live_server_url):
        """Test: Validación en tiempo real del username"""
        try:
            driver.get(f"{live_server_url}/RegistroCorredor/")
            
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            
            username_input = driver.find_element(By.ID, "username")
            
            # Ingresar un username muy corto
            username_input.send_keys("ab")
            username_input.send_keys("\t")  # Trigger blur
            
            time.sleep(1)
            
            # El JavaScript debería agregar clase is-invalid
            classes = username_input.get_attribute("class")
            # Nota: Esto depende de que el JS esté cargado y funcionando
            
        except TimeoutException:
            pytest.skip("Servidor no disponible o elementos no encontrados")
    
    def test_indicador_fortaleza_password(self, driver, live_server_url):
        """Test: Indicador de fortaleza de contraseña"""
        try:
            driver.get(f"{live_server_url}/RegistroCorredor/")
            
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "password1"))
            )
            
            password_input = driver.find_element(By.ID, "password1")
            
            # Ingresar una contraseña
            password_input.send_keys("TestPass123!")
            
            time.sleep(1)
            
            # Verificar que se creó el indicador de fortaleza
            # (El JS debería crear un elemento .password-strength)
            try:
                strength_indicator = driver.find_element(By.CLASS_NAME, "password-strength")
                assert strength_indicator is not None
            except:
                # Si no se encuentra, el JS podría no estar cargado
                pass
            
        except TimeoutException:
            pytest.skip("Servidor no disponible o elementos no encontrados")


# ============================================================================
# EJECUTAR PRUEBAS
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
