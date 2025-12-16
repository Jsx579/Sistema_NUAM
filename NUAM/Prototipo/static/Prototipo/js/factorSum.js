/**
 * Factor Sum Calculator - F8-F13 Fields
 * Calculates and displays real-time sum of F8-F13 factor fields
 * Author: NUAM System
 * Version: 1.0
 */

document.addEventListener('DOMContentLoaded', function() {
    console.log('🧮 Factor Sum Calculator iniciado');
    
    // Configuración
    const CONFIG = {
        factorFields: ['f8_monto', 'f9_monto', 'f10_monto', 'f11_monto', 'f12_rex', 'f13_rex'],
        decimals: 8,
        updateDelay: 300, // ms
        maxValue: 999999999.99999999,
        animations: true
    };
    
    // Elementos del DOM
    const elements = {
        inputs: {},
        sumDisplay: null,
        sumContainer: null,
        progressBar: null,
        warningAlert: null,
        submitButton: null
    };
    
    // Estado
    let updateTimeout = null;
    let currentSum = 0;
    
    /**
     * Inicializa el calculador de suma de factores
     */
    function init() {
        try {
            findElements();
            createSumDisplay();
            bindEvents();
            calculateSum();
            console.log('✅ Factor Sum Calculator inicializado correctamente');
        } catch (error) {
            console.error('❌ Error inicializando Factor Sum Calculator:', error);
        }
    }
    
    /**
     * Encuentra y almacena referencias a elementos del DOM
     */
    function findElements() {
        // Buscar inputs de factores
        CONFIG.factorFields.forEach(fieldName => {
            const input = document.querySelector(`input[name="${fieldName}"], input[id="id_${fieldName}"]`);
            if (input) {
                elements.inputs[fieldName] = input;
                console.log(`✓ Campo encontrado: ${fieldName}`);
            } else {
                console.warn(`⚠ Campo no encontrado: ${fieldName}`);
            }
        });
        
        // Buscar botón de envío
        elements.submitButton = document.querySelector('button[type="submit"], input[type="submit"]');
        
        console.log(`📊 Campos encontrados: ${Object.keys(elements.inputs).length}/${CONFIG.factorFields.length}`);
    }
    
    /**
     * Crea el display de suma si no existe
     */
    function createSumDisplay() {
        // Buscar contenedor existente
        elements.sumContainer = document.getElementById('factorSumContainer');
        
        if (!elements.sumContainer) {
            // Crear contenedor de suma
            elements.sumContainer = document.createElement('div');
            elements.sumContainer.id = 'factorSumContainer';
            elements.sumContainer.className = 'alert alert-info mt-3';
            elements.sumContainer.innerHTML = `
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <strong><i class="bi bi-calculator"></i> Suma Factores F8-F13:</strong>
                        <span id="factorSumValue" class="ms-2 fs-5 fw-bold text-primary">0.00000000</span>
                    </div>
                    <div class="text-end">
                        <small class="text-muted">Actualización automática</small>
                    </div>
                </div>
                <div class="progress mt-2" style="height: 8px;">
                    <div id="factorSumProgress" class="progress-bar bg-success" role="progressbar" style="width: 0%"></div>
                </div>
                <div id="factorSumWarning" class="mt-2 small text-muted" style="display: none;"></div>
            `;
            
            // Insertar después del primer input encontrado
            const firstInput = Object.values(elements.inputs)[0];
            if (firstInput) {
                const form = firstInput.closest('form');
                if (form) {
                    // Buscar un buen lugar para insertar (después de fieldset o antes de botones)
                    const fieldset = form.querySelector('fieldset');
                    const buttons = form.querySelector('.d-flex, .btn-group, .form-actions');
                    
                    if (fieldset) {
                        fieldset.appendChild(elements.sumContainer);
                    } else if (buttons) {
                        buttons.parentNode.insertBefore(elements.sumContainer, buttons);
                    } else {
                        form.appendChild(elements.sumContainer);
                    }
                }
            }
        }
        
        // Obtener referencias a elementos internos
        elements.sumDisplay = document.getElementById('factorSumValue');
        elements.progressBar = document.getElementById('factorSumProgress');
        elements.warningAlert = document.getElementById('factorSumWarning');
    }
    
    /**
     * Vincula eventos a los inputs
     */
    function bindEvents() {
        Object.values(elements.inputs).forEach(input => {
            // Eventos de entrada
            input.addEventListener('input', handleInputChange);
            input.addEventListener('change', handleInputChange);
            input.addEventListener('blur', handleInputBlur);
            
            // Formateo visual
            input.addEventListener('focus', handleInputFocus);
        });
        
        // Evento de envío del formulario
        if (elements.submitButton) {
            elements.submitButton.addEventListener('click', handleFormSubmit);
        }
    }
    
    /**
     * Maneja cambios en los inputs
     */
    function handleInputChange(event) {
        clearTimeout(updateTimeout);
        updateTimeout = setTimeout(() => {
            calculateSum();
        }, CONFIG.updateDelay);
    }
    
    /**
     * Maneja cuando el input pierde el foco
     */
    function handleInputBlur(event) {
        const input = event.target;
        const value = parseFloat(input.value) || 0;
        
        // Formatear a 8 decimales
        input.value = value.toFixed(CONFIG.decimals);
        
        // Calcular suma inmediatamente
        calculateSum();
    }
    
    /**
     * Maneja cuando el input recibe el foco
     */
    function handleInputFocus(event) {
        const input = event.target;
        if (CONFIG.animations) {
            input.style.transition = 'box-shadow 0.3s ease';
            input.style.boxShadow = '0 0 0 0.2rem rgba(13, 110, 253, 0.25)';
        }
    }
    
    /**
     * Calcula la suma de todos los factores F8-F13
     */
    function calculateSum() {
        let sum = 0;
        const values = {};
        
        // Sumar todos los valores
        CONFIG.factorFields.forEach(fieldName => {
            const input = elements.inputs[fieldName];
            if (input) {
                const value = parseFloat(input.value) || 0;
                values[fieldName] = value;
                sum += value;
            }
        });
        
        currentSum = sum;
        
        // Actualizar display
        updateSumDisplay(sum, values);
        
        // Validar suma
        validateSum(sum);
        
        console.log(`🧮 Suma calculada: ${sum.toFixed(CONFIG.decimals)}`, values);
    }
    
    /**
     * Actualiza el display de la suma
     */
    function updateSumDisplay(sum, values) {
        if (!elements.sumDisplay) return;
        
        // Actualizar valor
        const formattedSum = sum.toFixed(CONFIG.decimals);
        elements.sumDisplay.textContent = formattedSum;
        
        // Actualizar barra de progreso (basada en un máximo estimado)
        if (elements.progressBar) {
            const maxForProgress = 1000000; // 1 millón como referencia
            const percentage = Math.min((sum / maxForProgress) * 100, 100);
            elements.progressBar.style.width = `${percentage}%`;
            
            // Cambiar color según el valor
            elements.progressBar.className = 'progress-bar';
            if (sum > maxForProgress * 0.8) {
                elements.progressBar.classList.add('bg-warning');
            } else if (sum > maxForProgress * 0.5) {
                elements.progressBar.classList.add('bg-info');
            } else {
                elements.progressBar.classList.add('bg-success');
            }
        }
        
        // Animación de actualización
        if (CONFIG.animations && elements.sumDisplay) {
            elements.sumDisplay.style.transition = 'all 0.3s ease';
            elements.sumDisplay.style.transform = 'scale(1.05)';
            setTimeout(() => {
                elements.sumDisplay.style.transform = 'scale(1)';
            }, 200);
        }
    }
    
    /**
     * Valida la suma y muestra advertencias si es necesario
     */
    function validateSum(sum) {
        let isValid = true;
        let message = '';
        let alertClass = 'alert-info';
        
        // Validaciones
        if (sum > CONFIG.maxValue) {
            isValid = false;
            message = `⚠️ La suma (${sum.toFixed(CONFIG.decimals)}) excede el límite máximo permitido (${CONFIG.maxValue})`;
            alertClass = 'alert-danger';
        } else if (sum > CONFIG.maxValue * 0.9) {
            message = `⚠️ La suma se acerca al límite máximo. Actual: ${sum.toFixed(CONFIG.decimals)}`;
            alertClass = 'alert-warning';
        } else if (sum > 0) {
            message = `✅ Suma válida: ${sum.toFixed(CONFIG.decimals)}`;
            alertClass = 'alert-success';
        }
        
        // Actualizar contenedor principal
        if (elements.sumContainer) {
            elements.sumContainer.className = `alert mt-3 ${alertClass}`;
        }
        
        // Mostrar/ocultar advertencia
        if (elements.warningAlert) {
            if (message) {
                elements.warningAlert.textContent = message;
                elements.warningAlert.style.display = 'block';
            } else {
                elements.warningAlert.style.display = 'none';
            }
        }
        
        // Habilitar/deshabilitar botón de envío
        if (elements.submitButton) {
            elements.submitButton.disabled = !isValid;
            if (!isValid) {
                elements.submitButton.title = 'Corrija los errores antes de continuar';
            } else {
                elements.submitButton.title = '';
            }
        }
        
        return isValid;
    }
    
    /**
     * Maneja el envío del formulario
     */
    function handleFormSubmit(event) {
        const isValid = validateSum(currentSum);
        
        if (!isValid) {
            event.preventDefault();
            alert('Por favor corrija los errores en la suma de factores antes de continuar.');
            return false;
        }
        
        console.log('✅ Formulario enviado con suma válida:', currentSum);
        return true;
    }
    
    /**
     * API pública para uso externo
     */
    window.FactorSumCalculator = {
        getCurrentSum: () => currentSum,
        recalculate: calculateSum,
        isValid: () => validateSum(currentSum),
        getValues: () => {
            const values = {};
            CONFIG.factorFields.forEach(fieldName => {
                const input = elements.inputs[fieldName];
                if (input) {
                    values[fieldName] = parseFloat(input.value) || 0;
                }
            });
            return values;
        }
    };
    
    // Inicializar
    init();
});

/**
 * Utilidades adicionales para factores
 */
window.FactorUtils = {
    /**
     * Formatea un número a 8 decimales
     */
    formatToDecimals: (value, decimals = 8) => {
        return parseFloat(value || 0).toFixed(decimals);
    },
    
    /**
     * Valida si un valor es un número válido para factores
     */
    isValidFactorValue: (value) => {
        const num = parseFloat(value);
        return !isNaN(num) && num >= 0 && num <= 999999999.99999999;
    },
    
    /**
     * Convierte string a Decimal con validación
     */
    toDecimal: (value) => {
        const num = parseFloat(value || 0);
        return isNaN(num) ? 0 : num;
    }
};

console.log('📊 Factor Sum Calculator y utilidades cargadas');