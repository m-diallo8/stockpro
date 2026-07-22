/**
 * STOCKPRO - Recherche AJAX
 * Recherche en temps réel avec debounce
 */

class AjaxSearch {
    constructor(inputId, resultsId, options = {}) {
        this.input = document.getElementById(inputId);
        this.resultsContainer = document.getElementById(resultsId);
        this.apiUrl = options.apiUrl || '/api/v1/products/';
        this.minChars = options.minChars || 2;
        this.debounceTime = options.debounceTime || 300;
        this.resultTemplate = options.resultTemplate || this.defaultTemplate;
        this.onSelect = options.onSelect || null;
        this.debounceTimer = null;
        this.selectedIndex = -1;

        this.init();
    }

    init() {
        if (!this.input || !this.resultsContainer) return;

        this.input.addEventListener('input', () => this.handleInput());
        this.input.addEventListener('keydown', (e) => this.handleKeyboard(e));
        document.addEventListener('click', (e) => this.handleClickOutside(e));
    }

    handleInput() {
        clearTimeout(this.debounceTimer);
        const query = this.input.value.trim();

        if (query.length < this.minChars) {
            this.hideResults();
            return;
        }

        this.debounceTimer = setTimeout(() => this.search(query), this.debounceTime);
    }

    async search(query) {
        try {
            this.showLoading();

            const response = await fetch(`${this.apiUrl}?search=${encodeURIComponent(query)}&limit=10`);
            const data = await response.json();

            if (data.results && data.results.length > 0) {
                this.showResults(data.results);
            } else {
                this.showNoResults();
            }
        } catch (error) {
            console.error('Erreur recherche:', error);
            this.showError();
        }
    }

    showResults(results) {
        this.selectedIndex = -1;
        this.resultsContainer.innerHTML = results
            .map((item, index) => this.resultTemplate(item, index))
            .join('');
        this.resultsContainer.style.display = 'block';

        // Attacher les événements
        this.resultsContainer.querySelectorAll('.search-result-item').forEach(item => {
            item.addEventListener('click', () => {
                const index = parseInt(item.dataset.index);
                if (this.onSelect && results[index]) {
                    this.onSelect(results[index]);
                }
                this.hideResults();
            });
        });
    }

    showNoResults() {
        this.resultsContainer.innerHTML = `
            <div class="p-3 text-center text-muted">
                <i class="bi bi-search"></i> Aucun résultat trouvé
            </div>
        `;
        this.resultsContainer.style.display = 'block';
    }

    showLoading() {
        this.resultsContainer.innerHTML = `
            <div class="p-3 text-center">
                <span class="spinner-border spinner-border-sm me-2"></span>Recherche...
            </div>
        `;
        this.resultsContainer.style.display = 'block';
    }

    showError() {
        this.resultsContainer.innerHTML = `
            <div class="p-3 text-center text-danger">
                <i class="bi bi-exclamation-circle"></i> Erreur de recherche
            </div>
        `;
        this.resultsContainer.style.display = 'block';
    }

    hideResults() {
        this.resultsContainer.style.display = 'none';
        this.selectedIndex = -1;
    }

    handleKeyboard(e) {
        const items = this.resultsContainer.querySelectorAll('.search-result-item');
        
        if (e.key === 'ArrowDown') {
            e.preventDefault();
            this.selectedIndex = Math.min(this.selectedIndex + 1, items.length - 1);
            this.updateSelection(items);
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            this.selectedIndex = Math.max(this.selectedIndex - 1, 0);
            this.updateSelection(items);
        } else if (e.key === 'Enter' && this.selectedIndex >= 0) {
            e.preventDefault();
            items[this.selectedIndex]?.click();
        } else if (e.key === 'Escape') {
            this.hideResults();
        }
    }

    updateSelection(items) {
        items.forEach((item, index) => {
            item.classList.toggle('active', index === this.selectedIndex);
        });
        if (this.selectedIndex >= 0) {
            items[this.selectedIndex]?.scrollIntoView({ block: 'nearest' });
        }
    }

    handleClickOutside(e) {
        if (!this.input.contains(e.target) && !this.resultsContainer.contains(e.target)) {
            this.hideResults();
        }
    }

    defaultTemplate(item, index) {
        return `
            <div class="search-result-item p-2 border-bottom cursor-pointer" data-index="${index}">
                <div class="d-flex justify-content-between">
                    <strong>${item.name}</strong>
                    <span class="text-success">${formatCurrency(item.selling_price)}</span>
                </div>
                <small class="text-muted">${item.sku || ''} - Stock: ${item.current_stock}</small>
            </div>
        `;
    }
}

window.AjaxSearch = AjaxSearch;