// Modificar Clasificaciones - Funcionalidades Avanzadas
document.addEventListener('DOMContentLoaded', function() {
    
    // ===== CONFIGURACIÓN =====
    const ANIMATION_DELAY = 80;
    const SEARCH_DEBOUNCE = 500;
    const ALERT_TIMEOUT = 5000;
    
    // ===== AUTO-DISMISS ALERTS =====
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert-dismissible');
        alerts.forEach(alert => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, ALERT_TIMEOUT);

    // ===== CAMBIAR VISTA (CARDS/TABLA) =====
    window.switchView = function(view) {
        const cardView = document.querySelector('.card-view');
        const tableView = document.querySelector('.table-view');
        const cardBtn = document.getElementById('cardViewBtn');
        const tableBtn = document.getElementById('tableViewBtn');
        
        if (view === 'card') {
            cardView?.classList.add('active');
            tableView?.classList.remove('active');
            cardBtn?.classList.add('active');
            tableBtn?.classList.remove('active');
            localStorage.setItem('preferredView', 'card');
        } else {
            cardView?.classList.remove('active');
            tableView?.classList.add('active');
            cardBtn?.classList.remove('active');
            tableBtn?.classList.add('active');
            localStorage.setItem('preferredView', 'table');
        }
    };

    // Restaurar vista preferida
    const preferredView = localStorage.getItem('preferredView') || 'card';
    if (preferredView === 'table') {
        switchView('table');
    }

    // ===== ANIMACIONES DE ENTRADA =====
    
    // Animar cards
    const cards = document.querySelectorAll('.calificacion-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(30px)';
        
        setTimeout(() => {
            card.classList.add('animate-in');
        }, index * ANIMATION_DELAY);
    });

    // Animar stats cards
    const statsCards = document.querySelectorAll('.stats-card');
    statsCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'scale(0.9)';
        card.style.transition = 'all 0.5s ease';
        
        setTimeout(() => {
            card.style.opacity = '1';
            card.style.transform = 'scale(1)';
        }, index * 100);
    });

    // ===== BÚSQUEDA CON INDICADOR VISUAL =====
    const searchInput = document.getElementById('searchInput');
    let searchTimeout;
    
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            const searchIcon = this.previousElementSibling?.querySelector('i');
            
            if (searchIcon) {
                searchIcon.classList.remove('bi-search');
                searchIcon.classList.add('bi-hourglass-split');
                
                searchTimeout = setTimeout(() => {
                    searchIcon.classList.remove('bi-hourglass-split');
                    searchIcon.classList.add('bi-search');
                }, SEARCH_DEBOUNCE);
            }
        });
    }

    // ===== ATAJOS DE TECLADO =====
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + K para enfocar búsqueda
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            searchInput?.focus();
            searchInput?.select();
        }
        
        // Ctrl/Cmd + V para cambiar vista
        if ((e.ctrlKey || e.metaKey) && e.key === 'v') {
            e.preventDefault();
            const currentView = localStorage.getItem('preferredView') || 'card';
            switchView(currentView === 'card' ? 'table' : 'card');
        }

        // ESC para limpiar búsqueda
        if (e.key === 'Escape' && searchInput === document.activeElement) {
            searchInput.value = '';
            searchInput.blur();
        }
    });

    // ===== TOOLTIP PARA ATAJOS =====
    if (searchInput) {
        const searchBox = searchInput.closest('.input-group');
        if (searchBox) {
            const shortcutHint = document.createElement('small');
            shortcutHint.className = 'text-muted position-absolute';
            shortcutHint.style.cssText = 'right: 15px; top: 50%; transform: translateY(-50%); pointer-events: none;';
            shortcutHint.innerHTML = '<kbd class="bg-light border">Ctrl</kbd>+<kbd class="bg-light border">K</kbd>';
            
            searchBox.style.position = 'relative';
            searchBox.appendChild(shortcutHint);
            
            // Ocultar cuando hay texto
            searchInput.addEventListener('input', function() {
                shortcutHint.style.display = this.value ? 'none' : 'block';
            });
        }
    }

    // ===== CONFIRMACIÓN ANTES DE ACCIONES =====
    document.querySelectorAll('[data-confirm]').forEach(element => {
        element.addEventListener('click', function(e) {
            if (!confirm(this.dataset.confirm)) {
                e.preventDefault();
            }
        });
    });

    // ===== FILTROS RÁPIDOS =====
    const filterSelects = document.querySelectorAll('#mercadoFilter, #estadoFilter, #ejercicioFilter');
    filterSelects.forEach(select => {
        select.addEventListener('change', function() {
            // Agregar efecto visual
            this.style.transform = 'scale(0.95)';
            setTimeout(() => {
                this.style.transform = 'scale(1)';
            }, 100);
        });
    });

    // ===== CONTADOR DE RESULTADOS =====
    const totalCards = document.querySelectorAll('.calificacion-card').length;
    if (totalCards > 0) {
        console.log(`📊 Mostrando ${totalCards} calificaciones en esta página`);
    }

    // ===== HIGHLIGHT EN HOVER DE TABLA =====
    const tableRows = document.querySelectorAll('.table-view tbody tr');
    tableRows.forEach(row => {
        row.addEventListener('mouseenter', function() {
            this.style.backgroundColor = 'rgba(13, 110, 253, 0.05)';
        });
        row.addEventListener('mouseleave', function() {
            this.style.backgroundColor = '';
        });
    });

    // ===== LOADING STATE PARA BOTONES =====
    const actionButtons = document.querySelectorAll('.action-btn');
    actionButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (this.type === 'submit') {
                const originalText = this.innerHTML;
                this.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Buscando...';
                this.disabled = true;
                
                // Restaurar después de un tiempo si no hay navegación
                setTimeout(() => {
                    this.innerHTML = originalText;
                    this.disabled = false;
                }, 3000);
            }
        });
    });

    // ===== ANIMACIÓN DE NÚMEROS EN STATS =====
    const statsNumbers = document.querySelectorAll('.stats-number');
    statsNumbers.forEach(stat => {
        const finalValue = parseInt(stat.textContent);
        let currentValue = 0;
        const increment = Math.ceil(finalValue / 20);
        const duration = 1000;
        const stepTime = duration / 20;
        
        stat.textContent = '0';
        
        const counter = setInterval(() => {
            currentValue += increment;
            if (currentValue >= finalValue) {
                stat.textContent = finalValue;
                clearInterval(counter);
            } else {
                stat.textContent = currentValue;
            }
        }, stepTime);
    });

    // ===== TOOLTIP BOOTSTRAP =====
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // ===== MENSAJE DE AYUDA =====
    console.log(`
    🎯 Atajos de teclado disponibles:
    - Ctrl/Cmd + K: Enfocar búsqueda
    - Ctrl/Cmd + V: Cambiar vista (Cards/Tabla)
    - ESC: Limpiar búsqueda
    `);

    // ===== FUNCIONALIDAD DE BOTONES DE ACCIÓN =====
    // Los botones funcionan con enlaces href normales
    // Solo agregamos logging para debugging
    
    console.log('✅ Botones de acción configurados:');
    console.log('   - Ver Detalle:', document.querySelectorAll('.btn-accion-detalle').length);
    console.log('   - Editar Info:', document.querySelectorAll('.btn-accion-editar').length);
    console.log('   - Editar Factores:', document.querySelectorAll('.btn-accion-factores').length);

    console.log('✅ Funcionalidad de botones cargada correctamente');
});
