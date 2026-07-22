/**
 * STOCKPRO - Panier Point de Vente
 * Gestion complète du panier avec calculs en temps réel
 */

class POSCart {
    constructor() {
        this.items = [];
        this.customerId = null;
        this.customerName = 'Client divers';
        this.discountPercent = 0;
        this.discountAmount = 0;
        this.taxRate = 18;
    }

    /**
     * Ajouter un produit au panier
     */
    addItem(product, quantity = 1) {
        const existingIndex = this.items.findIndex(item => item.product.id === product.id);

        if (existingIndex >= 0) {
            this.items[existingIndex].quantity += quantity;
            this.items[existingIndex].totalPrice = 
                this.items[existingIndex].quantity * this.items[existingIndex].unitPrice;
        } else {
            this.items.push({
                product: product,
                quantity: quantity,
                unitPrice: product.selling_price,
                discount: 0,
                totalPrice: quantity * product.selling_price
            });
        }

        this.updateDisplay();
        this.saveToLocalStorage();
    }

    /**
     * Supprimer un produit du panier
     */
    removeItem(productId) {
        this.items = this.items.filter(item => item.product.id !== productId);
        this.updateDisplay();
        this.saveToLocalStorage();
    }

    /**
     * Modifier la quantité d'un produit
     */
    updateQuantity(productId, quantity) {
        const item = this.items.find(item => item.product.id === productId);
        if (item) {
            if (quantity <= 0) {
                this.removeItem(productId);
                return;
            }
            item.quantity = quantity;
            item.totalPrice = quantity * item.unitPrice - item.discount;
        }
        this.updateDisplay();
        this.saveToLocalStorage();
    }

    /**
     * Appliquer une remise sur un article
     */
    applyItemDiscount(productId, discount) {
        const item = this.items.find(item => item.product.id === productId);
        if (item) {
            item.discount = discount;
            item.totalPrice = item.quantity * item.unitPrice - discount;
        }
        this.updateDisplay();
        this.saveToLocalStorage();
    }

    /**
     * Définir le client
     */
    setCustomer(customerId, customerName) {
        this.customerId = customerId;
        this.customerName = customerName;
        this.updateDisplay();
    }

    /**
     * Appliquer une remise globale
     */
    applyDiscount(percent) {
        this.discountPercent = percent;
        this.discountAmount = this.getSubtotal() * (percent / 100);
        this.updateDisplay();
    }

    /**
     * Calculer le sous-total
     */
    getSubtotal() {
        return this.items.reduce((sum, item) => sum + item.totalPrice, 0);
    }

    /**
     * Calculer la TVA
     */
    getTax() {
        return (this.getSubtotal() - this.discountAmount) * (this.taxRate / 100);
    }

    /**
     * Calculer le total
     */
    getTotal() {
        return this.getSubtotal() - this.discountAmount + this.getTax();
    }

    /**
     * Nombre total d'articles
     */
    getItemCount() {
        return this.items.reduce((sum, item) => sum + item.quantity, 0);
    }

    /**
     * Vider le panier
     */
    clear() {
        this.items = [];
        this.customerId = null;
        this.customerName = 'Client divers';
        this.discountPercent = 0;
        this.discountAmount = 0;
        this.updateDisplay();
        this.saveToLocalStorage();
    }

    /**
     * Mettre à jour l'affichage
     */
    updateDisplay() {
        // Mettre à jour le tableau du panier
        const cartTableBody = document.getElementById('cartTableBody');
        const cartEmpty = document.getElementById('cartEmpty');
        const cartContent = document.getElementById('cartContent');
        const cartTotal = document.getElementById('cartTotal');
        const cartSubtotal = document.getElementById('cartSubtotal');
        const cartTax = document.getElementById('cartTax');
        const cartDiscount = document.getElementById('cartDiscount');
        const cartItemCount = document.getElementById('cartItemCount');
        const cartCustomer = document.getElementById('cartCustomer');

        if (this.items.length === 0) {
            if (cartEmpty) cartEmpty.style.display = '';
            if (cartContent) cartContent.style.display = 'none';
        } else {
            if (cartEmpty) cartEmpty.style.display = 'none';
            if (cartContent) cartContent.style.display = '';
        }

        // Mettre à jour le tableau
        if (cartTableBody) {
            cartTableBody.innerHTML = this.items.map((item, index) => `
                <tr>
                    <td>
                        <strong>${item.product.name}</strong>
                        <br><small class="text-muted">${item.product.sku || ''}</small>
                    </td>
                    <td style="width:100px;">
                        <div class="input-group input-group-sm">
                            <button class="btn btn-outline-secondary" onclick="cart.updateQuantity(${item.product.id}, ${item.quantity - 1})">
                                <i class="bi bi-dash"></i>
                            </button>
                            <input type="number" class="form-control text-center" value="${item.quantity}" 
                                   min="1" onchange="cart.updateQuantity(${item.product.id}, parseInt(this.value) || 1)">
                            <button class="btn btn-outline-secondary" onclick="cart.updateQuantity(${item.product.id}, ${item.quantity + 1})">
                                <i class="bi bi-plus"></i>
                            </button>
                        </div>
                    </td>
                    <td class="text-end">${formatCurrency(item.unitPrice)}</td>
                    <td class="text-end fw-bold">${formatCurrency(item.totalPrice)}</td>
                    <td class="text-center">
                        <button class="btn btn-sm btn-outline-danger" onclick="cart.removeItem(${item.product.id})">
                            <i class="bi bi-trash"></i>
                        </button>
                    </td>
                </tr>
            `).join('');
        }

        // Mettre à jour les totaux
        if (cartSubtotal) cartSubtotal.textContent = formatCurrency(this.getSubtotal());
        if (cartDiscount) cartDiscount.textContent = formatCurrency(this.discountAmount);
        if (cartTax) cartTax.textContent = formatCurrency(this.getTax());
        if (cartTotal) cartTotal.textContent = formatCurrency(this.getTotal());
        if (cartItemCount) cartItemCount.textContent = this.getItemCount();
        if (cartCustomer) cartCustomer.textContent = this.customerName;
    }

    /**
     * Convertir en objet pour l'API
     */
    toJSON() {
        return {
            customer_id: this.customerId,
            sale_type: 'COUNTER',
            warehouse_id: 1, // À configurer
            items: this.items.map(item => ({
                product_id: item.product.id,
                quantity: item.quantity,
                unit_price: item.unitPrice,
                discount: item.discount
            })),
            discount_percent: this.discountPercent,
            discount: this.discountAmount,
            tax_rate: this.taxRate,
            tax_amount: this.getTax(),
            total_amount: this.getTotal()
        };
    }

    /**
     * Sauvegarder dans le localStorage
     */
    saveToLocalStorage() {
        try {
            const data = {
                items: this.items,
                customerId: this.customerId,
                customerName: this.customerName,
                discountPercent: this.discountPercent,
                timestamp: new Date().toISOString()
            };
            localStorage.setItem('pos_cart', JSON.stringify(data));
        } catch (e) {
            console.warn('Impossible de sauvegarder le panier:', e);
        }
    }

    /**
     * Charger depuis le localStorage
     */
    loadFromLocalStorage() {
        try {
            const data = JSON.parse(localStorage.getItem('pos_cart'));
            if (data && data.timestamp) {
                const age = (new Date() - new Date(data.timestamp)) / 1000 / 60;
                if (age < 60) { // Restaurer si moins de 60 minutes
                    this.items = data.items || [];
                    this.customerId = data.customerId;
                    this.customerName = data.customerName || 'Client divers';
                    this.discountPercent = data.discountPercent || 0;
                    this.updateDisplay();
                    return true;
                }
            }
        } catch (e) {
            console.warn('Impossible de charger le panier:', e);
        }
        return false;
    }

    /**
     * Enregistrer la vente via l'API
     */
    async checkout(paymentMethod = 'CASH', amountReceived = null) {
        const total = this.getTotal();
        const received = amountReceived || total;

        try {
            // 1. Créer la vente
            const saleData = this.toJSON();
            const saleResponse = await fetch('/api/v1/sales/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify(saleData)
            });

            if (!saleResponse.ok) {
                throw new Error('Erreur création vente');
            }

            const sale = await saleResponse.json();

            // 2. Ajouter le paiement
            if (total > 0) {
                await fetch(`/api/v1/sales/${sale.id}/payments/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify({
                        amount: total,
                        payment_method: paymentMethod,
                        notes: `Paiement ${paymentMethod}`
                    })
                });
            }

            // 3. Vider le panier
            this.clear();

            return {
                success: true,
                sale: sale,
                change: received - total
            };

        } catch (error) {
            console.error('Erreur checkout:', error);
            return {
                success: false,
                error: error.message
            };
        }
    }
}

// Instance globale
const cart = new POSCart();
window.cart = cart;

// Restaurer le panier au chargement
document.addEventListener('DOMContentLoaded', () => {
    cart.loadFromLocalStorage();
});