/**
 * STOCKPRO - JavaScript Principal
 */

// Initialisation au chargement
document.addEventListener('DOMContentLoaded', function() {
    
    // Initialiser les tooltips Bootstrap
    const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltips.forEach(t => new bootstrap.Tooltip(t));

    // Initialiser les popovers Bootstrap
    const popovers = document.querySelectorAll('[data-bs-toggle="popover"]');
    popovers.forEach(p => new bootstrap.Popover(p));

    // Initialiser le mode sombre
    initDarkMode();

    // Initialiser la recherche globale
    initGlobalSearch();

    // Initialiser les graphiques du dashboard
    if (document.getElementById('salesChart')) {
        const charts = new DashboardCharts();
        charts.init();
        charts.loadSalesData();
    }

    // Initialiser le panier POS
    if (document.getElementById('cartTableBody')) {
        cart.loadFromLocalStorage();
    }

    // Auto-hide alerts
    document.querySelectorAll('.alert-dismissible').forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Sidebar active state
    highlightActiveMenu();

    // Charger les notifications au chargement de la page
    loadNotifications();
    
    // Rafraîchir toutes les 60 secondes
    setInterval(loadNotifications, 60000);
});

// Mode sombre
function initDarkMode() {
    const toggle = document.getElementById('darkModeToggle');
    if (!toggle) return;

    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
        toggle.innerHTML = '<i class="bi bi-sun fs-5"></i>';
    }

    toggle.addEventListener('click', () => {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        if (isDark) {
            document.documentElement.removeAttribute('data-theme');
            localStorage.setItem('theme', 'light');
            toggle.innerHTML = '<i class="bi bi-moon fs-5"></i>';
        } else {
            document.documentElement.setAttribute('data-theme', 'dark');
            localStorage.setItem('theme', 'dark');
            toggle.innerHTML = '<i class="bi bi-sun fs-5"></i>';
        }
    });
}

// Recherche globale
function initGlobalSearch() {
    document.addEventListener('keydown', function(e) {
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            const modal = new bootstrap.Modal(document.getElementById('globalSearchModal'));
            modal.show();
            setTimeout(() => document.getElementById('globalSearchInput')?.focus(), 300);
        }
    });
}

// Menu actif
function highlightActiveMenu() {
    const currentPath = window.location.pathname;
    document.querySelectorAll('.sidebar-menu a').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
            const collapse = link.closest('.collapse');
            if (collapse) {
                collapse.classList.add('show');
            }
        }
    });
}

// Load notifications
function loadNotifications() {
    fetch('/notifications/api/unread/')
        .then(response => response.json())
        .then(data => {
            const badge = document.getElementById('notifBadge');
            const list = document.getElementById('notifList');
            
            if (data.count > 0) {
                badge.textContent = data.count;
                badge.style.display = '';
                
                let html = '';
                data.notifications.forEach(n => {
                    const bgClass = n.type === 'DANGER' ? 'bg-danger' : n.type === 'WARNING' ? 'bg-warning' : n.type === 'SUCCESS' ? 'bg-success' : 'bg-info';
                    html += `
                        <a href="/notifications/read/${n.id}/" class="dropdown-item border-bottom py-2">
                            <div class="d-flex">
                                <span class="badge ${bgClass} me-2 mt-1" style="width:8px;height:8px;padding:0;border-radius:50%;"></span>
                                <div>
                                    <strong>${n.title}</strong><br>
                                    <small class="text-muted">${n.message.substring(0, 60)}...</small><br>
                                    <small class="text-muted">${n.created_at}</small>
                                </div>
                            </div>
                        </a>
                    `;
                });
                list.innerHTML = html;
            } else {
                badge.style.display = 'none';
                list.innerHTML = `
                    <div class="text-center py-3">
                        <i class="bi bi-bell-slash text-muted" style="font-size:1.5rem;"></i>
                        <p class="text-muted mb-0 mt-2" style="font-size:0.85rem;">Aucune notification pour l'instant</p>
                    </div>
                `;
            }
        })
        .catch(error => {
            const list = document.getElementById('notifList');
            list.innerHTML = `
                <div class="text-center py-3">
                    <i class="bi bi-bell-slash text-muted" style="font-size:1.5rem;"></i>
                    <p class="text-muted mb-0 mt-2" style="font-size:0.85rem;">Aucune notification pour l'instant</p>
                </div>
            `;
        });
}

// Utilitaires
function formatCurrency(amount) {
    const num = parseFloat(amount) || 0;
    return num.toLocaleString('fr-FR', { minimumFractionDigits: 0, maximumFractionDigits: 0 }) + ' FCFA';
}

function formatCurrencyDecimal(amount) {
    const num = parseFloat(amount) || 0;
    return num.toLocaleString('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' FCFA';
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Exports globaux
window.formatCurrency = formatCurrency;
window.formatCurrencyDecimal = formatCurrencyDecimal;
window.getCookie = getCookie;