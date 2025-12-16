// JavaScript para Ingreso Manual por Monto
document.addEventListener('DOMContentLoaded', function() {
    
    // Referencias a elementos del DOM
    const form = document.getElementById('formIngresoMonto');
    const ejercicioInput = document.getElementById('ejercicio');
    const instrumentoInput = document.getElementById('instrumento');
    const montoInput = document.getElementById('monto');
    const fechaPagoInput = document.getElementById('fecha_pago');
    const mercadoSelect = document.getElementById('mercado');
    const tipoSociedadSelect = document.getElementById('tipo_sociedad');
    const descripcionTextarea = document.getElementById('descripcion');
    const acogidoIsfutCheck = document.getElementById('acogido_isfut');
    const secuenciaInput = document.getElementById('secuencia');
    
    // Elementos de vista previa
    const previewMonto = document.getElementById('preview_monto');
    const previewFactor = document.getElementById('preview_factor');
    
    // Botones
    const btnSubmit = form.querySelector('button[type="submit"]');
    const btnLimpiar = document.querySelector('button[onclick="limpiarFormulario()"]');
    
    // Variables de estado
    let datosGuardados = {};
    let cambiosSinGuardar = false;
    
    // Inicialización
    init();
    
    function init() {
        setupEventListeners();
        setupValidations();
        setupAutoSave();
        cargarDatosGuardados();
        establecerFechaActual();
        setupKeyboardShortcuts();
    }
    
    // Configurar event listeners
    function setupEventListeners() {
        // Monto - actualizar vista previa
        montoInput.addEventListener('input', actualizarVistaPrevia);
        montoInput.addEventListener('blur', formatearMonto);
        
        // Instrumento - convertir a mayúsculas
        instrumentoInput.addEventListener('input', convertirMayusculas);
        
        // Ejercicio - validar año
        ejercicioInput.addEventListener('input', validarEjercicio);
        ejercicioInput.addEventListener('blur', validarEjercicioCompleto);
        
        // Mercado - actualizar opciones dependientes
        mercadoSelect.addEventListener('change', onMercadoChange);
        
        // Descripción - contador de caracteres
        descripcionTextarea.addEventListener('input', actualizarContadorCaracteres);
        
        // Formulario - validación antes de enviar
        form.addEventListener('submit', onFormSubmit);
        
        // Detectar cambios para advertir al salir
        form.addEventListener('input', marcarCambiosSinGuardar);
        
        // Fecha - validar fecha
        fechaPagoInput.addEventListener('change', validarFecha);
    }
    
    // Actualizar vista previa del cálculo
    function actualizarVistaPrevia() {
        const monto = parseFloat(montoInput.value) || 0;
        
        // Formatear y mostrar monto
        previewMonto.textContent = formatearMoneda(monto);
        
        // Calcular factor base (fórmula simplificada)
        const factorBase = calcularFactorBase(monto);
        previewFactor.textContent = factorBase.toFixed(8);
        
        // Agregar clase de animación
        previewMonto.classList.add('text-success', 'fw-bold');
        previewFactor.classList.add('text-info', 'fw-bold');
        
        // Validar monto
        if (monto > 0) {
            montoInput.classList.remove('is-invalid');
            montoInput.classList.add('is-valid');
        } else if (montoInput.value !== '') {
            montoInput.classList.remove('is-valid');
            montoInput.classList.add('is-invalid');
        }
    }
    
    // Calcular factor base
    function calcularFactorBase(monto) {
        // Fórmula: min(monto / 1,000,000, 1.0)
        return Math.min(monto / 1000000, 1.0);
    }
    
    // Formatear monto al perder foco
    function formatearMonto() {
        const monto = parseFloat(montoInput.value);
        if (!isNaN(monto) && monto > 0) {
            montoInput.value = monto.toFixed(2);
        }
    }
    
    // Formatear moneda para mostrar
    function formatearMoneda(valor) {
        return '$' + valor.toLocaleString('es-CL', {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });
    }
    
    // Convertir instrumento a mayúsculas
    function convertirMayusculas() {
        const cursorPos = instrumentoInput.selectionStart;
        instrumentoInput.value = instrumentoInput.value.toUpperCase();
        instrumentoInput.setSelectionRange(cursorPos, cursorPos);
        
        // Validar longitud
        if (instrumentoInput.value.length > 0) {
            instrumentoInput.classList.remove('is-invalid');
            instrumentoInput.classList.add('is-valid');
        }
    }
    
    // Validar ejercicio mientras se escribe
    function validarEjercicio() {
        const valor = ejercicioInput.value;
        
        // Solo permitir números
        ejercicioInput.value = valor.replace(/\D/g, '');
        
        // Limitar a 4 dígitos
        if (ejercicioInput.value.length > 4) {
            ejercicioInput.value = ejercicioInput.value.substring(0, 4);
        }
    }
    
    // Validar ejercicio completo
    function validarEjercicioCompleto() {
        const valor = ejercicioInput.value;
        
        if (valor.length === 4) {
            const año = parseInt(valor);
            const añoActual = new Date().getFullYear();
            
            if (año > añoActual + 1) {
                mostrarAlerta('warning', 'El año ingresado parece ser muy futuro. Verifique el dato.');
                ejercicioInput.classList.add('is-invalid');
            } else if (año < 2000) {
                mostrarAlerta('warning', 'El año ingresado parece ser muy antiguo. Verifique el dato.');
                ejercicioInput.classList.add('is-invalid');
            } else {
                ejercicioInput.classList.remove('is-invalid');
                ejercicioInput.classList.add('is-valid');
            }
        } else if (valor.length > 0) {
            ejercicioInput.classList.add('is-invalid');
        }
    }
    
    // Manejar cambio de mercado
    function onMercadoChange() {
        const mercado = mercadoSelect.value;
        
        if (mercado) {
            mercadoSelect.classList.remove('is-invalid');
            mercadoSelect.classList.add('is-valid');
            
            // Sugerir descripción según mercado
            if (!descripcionTextarea.value) {
                sugerirDescripcion();
            }
        }
    }
    
    // Sugerir descripción automática
    function sugerirDescripcion() {
        const instrumento = instrumentoInput.value;
        const mercado = mercadoSelect.value;
        
        if (instrumento && mercado) {
            const sugerencia = `${instrumento} - DIVIDENDO ORDINARIO - ${mercado}`;
            descripcionTextarea.value = sugerencia;
            actualizarContadorCaracteres();
        }
    }
    
    // Actualizar contador de caracteres
    function actualizarContadorCaracteres() {
        const longitud = descripcionTextarea.value.length;
        const maxLength = 500;
        
        // Crear o actualizar contador
        let contador = document.getElementById('contador-caracteres');
        if (!contador) {
            contador = document.createElement('small');
            contador.id = 'contador-caracteres';
            contador.className = 'text-muted';
            descripcionTextarea.parentNode.appendChild(contador);
        }
        
        contador.textContent = `${longitud} / ${maxLength} caracteres`;
        
        if (longitud > maxLength * 0.9) {
            contador.classList.remove('text-muted');
            contador.classList.add('text-warning');
        } else {
            contador.classList.remove('text-warning');
            contador.classList.add('text-muted');
        }
    }
    
    // Validar fecha
    function validarFecha() {
        const fecha = new Date(fechaPagoInput.value);
        const hoy = new Date();
        hoy.setHours(0, 0, 0, 0);
        
        if (fecha > hoy) {
            mostrarAlerta('info', 'La fecha de pago es futura. Verifique si es correcto.');
        }
        
        if (fechaPagoInput.value) {
            fechaPagoInput.classList.remove('is-invalid');
            fechaPagoInput.classList.add('is-valid');
        }
    }
    
    // Configurar validaciones
    function setupValidations() {
        // Validación en tiempo real de campos requeridos
        const camposRequeridos = [
            ejercicioInput,
            instrumentoInput,
            montoInput,
            fechaPagoInput,
            mercadoSelect,
            tipoSociedadSelect
        ];
        
        camposRequeridos.forEach(campo => {
            campo.addEventListener('blur', function() {
                if (this.value.trim() === '') {
                    this.classList.add('is-invalid');
                    this.classList.remove('is-valid');
                }
            });
        });
    }
    
    // Validación antes de enviar
    function onFormSubmit(e) {
        e.preventDefault();
        
        // Validar todos los campos
        if (!validarFormulario()) {
            mostrarAlerta('danger', 'Por favor complete todos los campos requeridos correctamente.');
            return false;
        }
        
        // Confirmar envío
        const monto = parseFloat(montoInput.value);
        const instrumento = instrumentoInput.value;
        
        if (confirm(`¿Confirma el ingreso de la calificación para ${instrumento} por un monto de ${formatearMoneda(monto)}?`)) {
            // Deshabilitar botón y mostrar loading
            btnSubmit.disabled = true;
            btnSubmit.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Guardando...';
            
            // Limpiar datos guardados
            localStorage.removeItem('ingresoManualMonto_draft');
            cambiosSinGuardar = false;
            
            // Enviar formulario
            form.submit();
        }
    }
    
    // Validar formulario completo
    function validarFormulario() {
        let valido = true;
        
        // Validar ejercicio
        if (ejercicioInput.value.length !== 4) {
            ejercicioInput.classList.add('is-invalid');
            valido = false;
        }
        
        // Validar instrumento
        if (instrumentoInput.value.trim() === '') {
            instrumentoInput.classList.add('is-invalid');
            valido = false;
        }
        
        // Validar monto
        const monto = parseFloat(montoInput.value);
        if (isNaN(monto) || monto <= 0) {
            montoInput.classList.add('is-invalid');
            mostrarAlerta('danger', 'El monto debe ser mayor a 0');
            valido = false;
        }
        
        // Validar fecha
        if (!fechaPagoInput.value) {
            fechaPagoInput.classList.add('is-invalid');
            valido = false;
        }
        
        // Validar mercado
        if (!mercadoSelect.value) {
            mercadoSelect.classList.add('is-invalid');
            valido = false;
        }
        
        // Validar tipo sociedad
        if (!tipoSociedadSelect.value) {
            tipoSociedadSelect.classList.add('is-invalid');
            valido = false;
        }
        
        return valido;
    }
    
    // Limpiar formulario
    window.limpiarFormulario = function() {
        if (cambiosSinGuardar) {
            if (!confirm('¿Está seguro de limpiar todos los campos? Se perderán los cambios no guardados.')) {
                return;
            }
        }
        
        // Resetear formulario
        form.reset();
        
        // Limpiar clases de validación
        const campos = form.querySelectorAll('.form-control, .form-select');
        campos.forEach(campo => {
            campo.classList.remove('is-valid', 'is-invalid');
        });
        
        // Resetear vista previa
        previewMonto.textContent = '$0.00';
        previewFactor.textContent = '0.00000000';
        
        // Establecer fecha actual
        establecerFechaActual();
        
        // Limpiar datos guardados
        localStorage.removeItem('ingresoManualMonto_draft');
        cambiosSinGuardar = false;
        
        mostrarAlerta('info', 'Formulario limpiado');
    };
    
    // Establecer fecha actual
    function establecerFechaActual() {
        const hoy = new Date();
        const año = hoy.getFullYear();
        const mes = String(hoy.getMonth() + 1).padStart(2, '0');
        const dia = String(hoy.getDate()).padStart(2, '0');
        fechaPagoInput.value = `${año}-${mes}-${dia}`;
    }
    
    // Auto-guardado (borrador)
    function setupAutoSave() {
        // Guardar cada 30 segundos
        setInterval(guardarBorrador, 30000);
    }
    
    // Guardar borrador en localStorage
    function guardarBorrador() {
        if (!cambiosSinGuardar) return;
        
        const borrador = {
            ejercicio: ejercicioInput.value,
            instrumento: instrumentoInput.value,
            monto: montoInput.value,
            fecha_pago: fechaPagoInput.value,
            mercado: mercadoSelect.value,
            tipo_sociedad: tipoSociedadSelect.value,
            descripcion: descripcionTextarea.value,
            acogido_isfut: acogidoIsfutCheck.checked,
            secuencia: secuenciaInput.value,
            timestamp: new Date().toISOString()
        };
        
        localStorage.setItem('ingresoManualMonto_draft', JSON.stringify(borrador));
        console.log('Borrador guardado automáticamente');
    }
    
    // Cargar datos guardados
    function cargarDatosGuardados() {
        const borradorStr = localStorage.getItem('ingresoManualMonto_draft');
        
        if (borradorStr) {
            try {
                const borrador = JSON.parse(borradorStr);
                const timestamp = new Date(borrador.timestamp);
                const ahora = new Date();
                const diferencia = (ahora - timestamp) / 1000 / 60; // minutos
                
                // Solo cargar si tiene menos de 24 horas
                if (diferencia < 1440) {
                    if (confirm('Se encontró un borrador guardado. ¿Desea recuperarlo?')) {
                        ejercicioInput.value = borrador.ejercicio || '';
                        instrumentoInput.value = borrador.instrumento || '';
                        montoInput.value = borrador.monto || '';
                        fechaPagoInput.value = borrador.fecha_pago || '';
                        mercadoSelect.value = borrador.mercado || '';
                        tipoSociedadSelect.value = borrador.tipo_sociedad || '';
                        descripcionTextarea.value = borrador.descripcion || '';
                        acogidoIsfutCheck.checked = borrador.acogido_isfut || false;
                        secuenciaInput.value = borrador.secuencia || '1';
                        
                        // Actualizar vista previa
                        actualizarVistaPrevia();
                        
                        mostrarAlerta('success', 'Borrador recuperado exitosamente');
                    } else {
                        localStorage.removeItem('ingresoManualMonto_draft');
                    }
                } else {
                    // Borrador muy antiguo, eliminar
                    localStorage.removeItem('ingresoManualMonto_draft');
                }
            } catch (e) {
                console.error('Error al cargar borrador:', e);
                localStorage.removeItem('ingresoManualMonto_draft');
            }
        }
    }
    
    // Marcar cambios sin guardar
    function marcarCambiosSinGuardar() {
        cambiosSinGuardar = true;
    }
    
    // Advertir al salir con cambios sin guardar
    window.addEventListener('beforeunload', function(e) {
        if (cambiosSinGuardar) {
            guardarBorrador();
            e.preventDefault();
            e.returnValue = '';
            return '';
        }
    });
    
    // Configurar atajos de teclado
    function setupKeyboardShortcuts() {
        document.addEventListener('keydown', function(e) {
            // Ctrl+S para guardar
            if (e.ctrlKey && e.key === 's') {
                e.preventDefault();
                if (validarFormulario()) {
                    form.dispatchEvent(new Event('submit'));
                }
            }
            
            // Ctrl+L para limpiar
            if (e.ctrlKey && e.key === 'l') {
                e.preventDefault();
                limpiarFormulario();
            }
            
            // Escape para cancelar
            if (e.key === 'Escape') {
                if (confirm('¿Desea cancelar y volver?')) {
                    window.location.href = document.querySelector('a.btn-secondary').href;
                }
            }
        });
    }
    
    // Mostrar alerta
    function mostrarAlerta(tipo, mensaje) {
        // Crear alerta
        const alerta = document.createElement('div');
        alerta.className = `alert alert-${tipo} alert-dismissible fade show position-fixed`;
        alerta.style.cssText = 'top: 20px; right: 20px; z-index: 9999; max-width: 400px;';
        alerta.innerHTML = `
            ${mensaje}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(alerta);
        
        // Auto-cerrar después de 5 segundos
        setTimeout(() => {
            if (alerta.parentNode) {
                alerta.remove();
            }
        }, 5000);
    }
    
    // Función para copiar datos de otra calificación (futura funcionalidad)
    window.copiarDesdeCalificacion = function(calificacionId) {
        // Aquí se podría implementar una llamada AJAX para obtener datos
        console.log('Copiar desde calificación:', calificacionId);
        mostrarAlerta('info', 'Funcionalidad en desarrollo');
    };
    
    // Exportar funciones para uso externo
    window.IngresoManualMonto = {
        validarFormulario,
        limpiarFormulario: window.limpiarFormulario,
        guardarBorrador,
        calcularFactorBase
    };
    
    console.log('Ingreso Manual por Monto - JavaScript cargado correctamente');
});
