// JavaScript para Registro de Corredor
document.addEventListener('DOMContentLoaded', function() {
    
    // Referencias a elementos del DOM
    const registroForm = document.getElementById('registroCorredorForm');
    const usernameInput = document.getElementById('username');
    const emailInput = document.getElementById('email');
    const firstNameInput = document.getElementById('first_name');
    const lastNameInput = document.getElementById('last_name');
    const registroProfesionalInput = document.getElementById('registro_profesional');
    const empresaInput = document.getElementById('empresa');
    const telefonoInput = document.getElementById('telefono');
    const password1Input = document.getElementById('password1');
    const password2Input = document.getElementById('password2');
    const terminosCheckbox = document.getElementById('terminos');
    
    // Inicialización
    init();

    function init() {
        setupEventListeners();
        setupValidation();
        setupPasswordStrength();
    }

    // Configurar event listeners
    function setupEventListeners() {
        // Validación en tiempo real
        if (usernameInput) {
            usernameInput.addEventListener('input', validarUsername);
            usernameInput.addEventListener('blur', validarUsername);
        }
        
        if (emailInput) {
            emailInput.addEventListener('input', validarEmail);
            emailInput.addEventListener('blur', validarEmail);
        }
        
        if (registroProfesionalInput) {
            registroProfesionalInput.addEventListener('input', validarRegistroProfesional);
            registroProfesionalInput.addEventListener('blur', validarRegistroProfesional);
        }
        
        if (password1Input) {
            password1Input.addEventListener('input', validarPassword1);
            password1Input.addEventListener('blur', validarPassword1);
        }
        
        if (password2Input) {
            password2Input.addEventListener('input', validarPassword2);
            password2Input.addEventListener('blur', validarPassword2);
        }
        
        if (telefonoInput) {
            telefonoInput.addEventListener('input', formatearTelefono);
        }
        
        // Submit del formulario
        if (registroForm) {
            registroForm.addEventListener('submit', handleSubmit);
        }
    }

    // Validar username
    function validarUsername() {
        const valor = usernameInput.value.trim();
        
        if (valor.length === 0) {
            mostrarError(usernameInput, 'El nombre de usuario es obligatorio');
            return false;
        }
        
        if (valor.length < 4) {
            mostrarError(usernameInput, 'Debe tener al menos 4 caracteres');
            return false;
        }
        
        if (!/^[a-zA-Z0-9_]+$/.test(valor)) {
            mostrarError(usernameInput, 'Solo puede contener letras, números y guión bajo');
            return false;
        }
        
        limpiarError(usernameInput);
        return true;
    }

    // Validar email
    function validarEmail() {
        const valor = emailInput.value.trim();
        
        if (valor.length === 0) {
            mostrarError(emailInput, 'El correo electrónico es obligatorio');
            return false;
        }
        
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(valor)) {
            mostrarError(emailInput, 'El formato del correo no es válido');
            return false;
        }
        
        // Validar que sea corporativo (opcional)
        const dominiosPublicos = ['gmail.com', 'hotmail.com', 'yahoo.com', 'outlook.com'];
        const dominio = valor.split('@')[1];
        
        if (dominiosPublicos.includes(dominio)) {
            mostrarAdvertencia(emailInput, 'Se recomienda usar un correo corporativo');
        } else {
            limpiarError(emailInput);
        }
        
        return true;
    }

    // Validar registro profesional
    function validarRegistroProfesional() {
        const valor = registroProfesionalInput.value.trim();
        
        if (valor.length === 0) {
            mostrarError(registroProfesionalInput, 'El número de registro es obligatorio');
            return false;
        }
        
        if (valor.length < 5) {
            mostrarError(registroProfesionalInput, 'El número de registro debe tener al menos 5 caracteres');
            return false;
        }
        
        limpiarError(registroProfesionalInput);
        return true;
    }

    // Validar password1
    function validarPassword1() {
        const valor = password1Input.value;
        
        if (valor.length === 0) {
            mostrarError(password1Input, 'La contraseña es obligatoria');
            return false;
        }
        
        if (valor.length < 8) {
            mostrarError(password1Input, 'La contraseña debe tener al menos 8 caracteres');
            return false;
        }
        
        // Validar complejidad
        const tieneMayuscula = /[A-Z]/.test(valor);
        const tieneMinuscula = /[a-z]/.test(valor);
        const tieneNumero = /[0-9]/.test(valor);
        const tieneSimbolo = /[!@#$%^&*(),.?":{}|<>]/.test(valor);
        
        if (!tieneMayuscula || !tieneMinuscula || !tieneNumero) {
            mostrarError(password1Input, 'Debe contener mayúsculas, minúsculas y números');
            return false;
        }
        
        limpiarError(password1Input);
        
        // Validar password2 si ya tiene valor
        if (password2Input.value) {
            validarPassword2();
        }
        
        return true;
    }

    // Validar password2
    function validarPassword2() {
        const valor1 = password1Input.value;
        const valor2 = password2Input.value;
        
        if (valor2.length === 0) {
            mostrarError(password2Input, 'Debe confirmar la contraseña');
            return false;
        }
        
        if (valor1 !== valor2) {
            mostrarError(password2Input, 'Las contraseñas no coinciden');
            return false;
        }
        
        limpiarError(password2Input);
        return true;
    }

    // Formatear teléfono
    function formatearTelefono() {
        let valor = telefonoInput.value.replace(/\D/g, '');
        
        if (valor.length > 0) {
            if (valor.startsWith('56')) {
                // Formato: +56 9 1234 5678
                if (valor.length > 2) {
                    valor = '+56 ' + valor.substring(2);
                }
                if (valor.length > 6) {
                    valor = valor.substring(0, 6) + ' ' + valor.substring(6);
                }
                if (valor.length > 11) {
                    valor = valor.substring(0, 11) + ' ' + valor.substring(11, 15);
                }
            } else if (valor.startsWith('9')) {
                // Formato: +56 9 1234 5678
                valor = '+56 ' + valor;
                if (valor.length > 6) {
                    valor = valor.substring(0, 6) + ' ' + valor.substring(6);
                }
                if (valor.length > 11) {
                    valor = valor.substring(0, 11) + ' ' + valor.substring(11, 15);
                }
            }
        }
        
        telefonoInput.value = valor;
    }

    // Configurar indicador de fortaleza de contraseña
    function setupPasswordStrength() {
        if (!password1Input) return;
        
        const strengthIndicator = document.createElement('div');
        strengthIndicator.className = 'password-strength mt-2';
        strengthIndicator.innerHTML = `
            <div class="progress" style="height: 5px;">
                <div class="progress-bar" role="progressbar" style="width: 0%"></div>
            </div>
            <small class="text-muted d-block mt-1">Fortaleza: <span class="strength-text">-</span></small>
        `;
        
        password1Input.parentNode.appendChild(strengthIndicator);
        
        const progressBar = strengthIndicator.querySelector('.progress-bar');
        const strengthText = strengthIndicator.querySelector('.strength-text');
        
        password1Input.addEventListener('input', function() {
            const valor = this.value;
            let fuerza = 0;
            
            if (valor.length >= 8) fuerza += 20;
            if (valor.length >= 12) fuerza += 10;
            if (/[a-z]/.test(valor)) fuerza += 20;
            if (/[A-Z]/.test(valor)) fuerza += 20;
            if (/[0-9]/.test(valor)) fuerza += 20;
            if (/[!@#$%^&*(),.?":{}|<>]/.test(valor)) fuerza += 10;
            
            progressBar.style.width = fuerza + '%';
            
            if (fuerza < 40) {
                progressBar.className = 'progress-bar bg-danger';
                strengthText.textContent = 'Débil';
                strengthText.className = 'text-danger';
            } else if (fuerza < 70) {
                progressBar.className = 'progress-bar bg-warning';
                strengthText.textContent = 'Media';
                strengthText.className = 'text-warning';
            } else {
                progressBar.className = 'progress-bar bg-success';
                strengthText.textContent = 'Fuerte';
                strengthText.className = 'text-success';
            }
        });
    }

    // Configurar validación
    function setupValidation() {
        if (registroForm) {
            registroForm.addEventListener('submit', function(e) {
                if (!validarFormularioCompleto()) {
                    e.preventDefault();
                }
            });
        }
    }

    // Validar formulario completo
    function validarFormularioCompleto() {
        let esValido = true;
        
        if (!validarUsername()) esValido = false;
        if (!validarEmail()) esValido = false;
        
        if (firstNameInput && !firstNameInput.value.trim()) {
            mostrarError(firstNameInput, 'El nombre es obligatorio');
            esValido = false;
        } else if (firstNameInput) {
            limpiarError(firstNameInput);
        }
        
        if (lastNameInput && !lastNameInput.value.trim()) {
            mostrarError(lastNameInput, 'El apellido es obligatorio');
            esValido = false;
        } else if (lastNameInput) {
            limpiarError(lastNameInput);
        }
        
        if (!validarRegistroProfesional()) esValido = false;
        
        if (empresaInput && !empresaInput.value.trim()) {
            mostrarError(empresaInput, 'La empresa es obligatoria');
            esValido = false;
        } else if (empresaInput) {
            limpiarError(empresaInput);
        }
        
        if (!validarPassword1()) esValido = false;
        if (!validarPassword2()) esValido = false;
        
        if (!terminosCheckbox.checked) {
            alert('Debes aceptar los términos y condiciones');
            esValido = false;
        }
        
        return esValido;
    }

    // Handle submit
    function handleSubmit(e) {
        if (!validarFormularioCompleto()) {
            e.preventDefault();
            return false;
        }
        
        // Mostrar loading
        mostrarLoading();
    }

    // Mostrar loading
    function mostrarLoading() {
        const submitBtn = registroForm.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Registrando...';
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

    // Mostrar advertencia
    function mostrarAdvertencia(campo, mensaje) {
        limpiarError(campo);
        
        campo.classList.add('is-warning');
        
        const warningDiv = document.createElement('div');
        warningDiv.className = 'form-text text-warning';
        warningDiv.innerHTML = '<i class="bi bi-exclamation-triangle"></i> ' + mensaje;
        
        campo.parentNode.appendChild(warningDiv);
    }

    // Limpiar error de campo
    function limpiarError(campo) {
        campo.classList.remove('is-invalid', 'is-warning');
        
        const errorDiv = campo.parentNode.querySelector('.invalid-feedback');
        if (errorDiv) {
            errorDiv.remove();
        }
        
        const warningDiv = campo.parentNode.querySelector('.form-text.text-warning');
        if (warningDiv) {
            warningDiv.remove();
        }
    }

    // Auto-focus en el primer campo
    if (usernameInput) {
        usernameInput.focus();
    }

    // Prevenir múltiples envíos
    let formSubmitted = false;
    if (registroForm) {
        registroForm.addEventListener('submit', function() {
            if (formSubmitted) {
                return false;
            }
            formSubmitted = true;
        });
    }
});
