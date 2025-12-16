// JavaScript para Login de Corredor
document.addEventListener('DOMContentLoaded', function() {
    
    // Referencias a elementos del DOM
    const loginForm = document.getElementById('loginForm');
    const usernameInput = document.querySelector('input[name="username"]');
    const passwordInput = document.querySelector('input[name="password"]');
    const togglePasswordBtn = document.getElementById('togglePassword');
    const passwordIcon = document.getElementById('passwordIcon');
    const rememberMeCheckbox = document.getElementById('rememberMe');
    
    // Inicialización
    init();

    function init() {
        setupEventListeners();
        cargarCredencialesGuardadas();
        setupValidation();
    }

    // Configurar event listeners
    function setupEventListeners() {
        // Toggle password visibility
        if (togglePasswordBtn) {
            togglePasswordBtn.addEventListener('click', togglePasswordVisibility);
        }
        
        // Validación en tiempo real
        if (usernameInput) {
            usernameInput.addEventListener('input', validarUsername);
            usernameInput.addEventListener('blur', validarUsername);
        }
        
        if (passwordInput) {
            passwordInput.addEventListener('input', validarPassword);
            passwordInput.addEventListener('blur', validarPassword);
        }
        
        // Submit del formulario
        if (loginForm) {
            loginForm.addEventListener('submit', handleSubmit);
        }
        
        // Enter key en campos
        [usernameInput, passwordInput].forEach(input => {
            if (input) {
                input.addEventListener('keypress', function(e) {
                    if (e.key === 'Enter') {
                        e.preventDefault();
                        if (input === usernameInput) {
                            passwordInput.focus();
                        } else {
                            loginForm.submit();
                        }
                    }
                });
            }
        });
    }

    // Toggle password visibility
    function togglePasswordVisibility() {
        if (passwordInput.type === 'password') {
            passwordInput.type = 'text';
            passwordIcon.textContent = '🙈';
        } else {
            passwordInput.type = 'password';
            passwordIcon.textContent = '👁️';
        }
    }

    // Validar username
    function validarUsername() {
        const valor = usernameInput.value.trim();
        
        if (valor.length === 0) {
            mostrarError(usernameInput, 'El usuario o email es obligatorio');
            return false;
        }
        
        if (valor.length < 3) {
            mostrarError(usernameInput, 'Debe tener al menos 3 caracteres');
            return false;
        }
        
        limpiarError(usernameInput);
        return true;
    }

    // Validar password
    function validarPassword() {
        const valor = passwordInput.value;
        
        if (valor.length === 0) {
            mostrarError(passwordInput, 'La contraseña es obligatoria');
            return false;
        }
        
        if (valor.length < 6) {
            mostrarError(passwordInput, 'La contraseña debe tener al menos 6 caracteres');
            return false;
        }
        
        limpiarError(passwordInput);
        return true;
    }

    // Configurar validación
    function setupValidation() {
        if (loginForm) {
            loginForm.addEventListener('submit', function(e) {
                if (!validarFormulario()) {
                    e.preventDefault();
                }
            });
        }
    }

    // Validar formulario completo
    function validarFormulario() {
        let esValido = true;
        
        if (!validarUsername()) {
            esValido = false;
        }
        
        if (!validarPassword()) {
            esValido = false;
        }
        
        return esValido;
    }

    // Handle submit
    function handleSubmit(e) {
        if (!validarFormulario()) {
            e.preventDefault();
            return false;
        }
        
        // Guardar credenciales si "recordar" está marcado
        if (rememberMeCheckbox && rememberMeCheckbox.checked) {
            guardarCredenciales();
        } else {
            limpiarCredencialesGuardadas();
        }
        
        // Mostrar loading
        mostrarLoading();
    }

    // Guardar credenciales
    function guardarCredenciales() {
        try {
            const credenciales = {
                username: usernameInput.value,
                remember: true,
                fecha: new Date().toISOString()
            };
            
            localStorage.setItem('corredorCredenciales', JSON.stringify(credenciales));
        } catch (e) {
            console.error('Error al guardar credenciales:', e);
        }
    }

    // Cargar credenciales guardadas
    function cargarCredencialesGuardadas() {
        try {
            const credencialesGuardadas = localStorage.getItem('corredorCredenciales');
            
            if (credencialesGuardadas) {
                const credenciales = JSON.parse(credencialesGuardadas);
                
                // Verificar que no sean muy antiguas (más de 30 días)
                const fechaGuardado = new Date(credenciales.fecha);
                const ahora = new Date();
                const diasTranscurridos = (ahora - fechaGuardado) / (1000 * 60 * 60 * 24);
                
                if (diasTranscurridos < 30 && credenciales.username) {
                    usernameInput.value = credenciales.username;
                    if (rememberMeCheckbox) {
                        rememberMeCheckbox.checked = true;
                    }
                } else {
                    limpiarCredencialesGuardadas();
                }
            }
        } catch (e) {
            console.error('Error al cargar credenciales:', e);
        }
    }

    // Limpiar credenciales guardadas
    function limpiarCredencialesGuardadas() {
        try {
            localStorage.removeItem('corredorCredenciales');
        } catch (e) {
            console.error('Error al limpiar credenciales:', e);
        }
    }

    // Mostrar loading
    function mostrarLoading() {
        const submitBtn = loginForm.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Iniciando sesión...';
        }
    }

    // Mostrar error en campo
    function mostrarError(campo, mensaje) {
        limpiarError(campo);
        
        campo.classList.add('is-invalid');
        
        const errorDiv = document.createElement('div');
        errorDiv.className = 'invalid-feedback';
        errorDiv.textContent = mensaje;
        
        campo.parentNode.appendChild(errorDiv);
    }

    // Limpiar error de campo
    function limpiarError(campo) {
        campo.classList.remove('is-invalid');
        
        const errorDiv = campo.parentNode.querySelector('.invalid-feedback');
        if (errorDiv) {
            errorDiv.remove();
        }
    }

    // Auto-focus en el primer campo vacío
    if (usernameInput && !usernameInput.value) {
        usernameInput.focus();
    } else if (passwordInput && !passwordInput.value) {
        passwordInput.focus();
    }

    // Prevenir múltiples envíos
    let formSubmitted = false;
    if (loginForm) {
        loginForm.addEventListener('submit', function() {
            if (formSubmitted) {
                return false;
            }
            formSubmitted = true;
        });
    }
});
