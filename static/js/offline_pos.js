/**
 * STOCKPRO - Mode hors-ligne pour le Point de Vente
 * Stocke les ventes en local quand pas de connexion
 */

class OfflinePOS {
    constructor() {
        this.dbName = 'stockpro_offline';
        this.db = null;
        this.pendingSync = [];
    }

    /**
     * Initialiser la base de données locale (IndexedDB)
     */
    async init() {
        return new Promise((resolve, reject) => {
            const request = indexedDB.open(this.dbName, 1);

            request.onupgradeneeded = (event) => {
                const db = event.target.result;
                
                // Store pour les ventes en attente
                if (!db.objectStoreNames.contains('pending_sales')) {
                    const store = db.createObjectStore('pending_sales', { 
                        keyPath: 'id', 
                        autoIncrement: true 
                    });
                    store.createIndex('created_at', 'created_at', { unique: false });
                }

                // Store pour le cache produits
                if (!db.objectStoreNames.contains('products_cache')) {
                    const store = db.createObjectStore('products_cache', { 
                        keyPath: 'id' 
                    });
                    store.createIndex('name', 'name', { unique: false });
                }
            };

            request.onsuccess = (event) => {
                this.db = event.target.result;
                resolve();
            };

            request.onerror = (event) => {
                reject(event.target.error);
            };
        });
    }

    /**
     * Vérifier si on est en ligne
     */
    isOnline() {
        return navigator.onLine;
    }

    /**
     * Mettre en cache les produits
     */
    async cacheProducts(products) {
        const transaction = this.db.transaction(['products_cache'], 'readwrite');
        const store = transaction.objectStore('products_cache');

        for (const product of products) {
            store.put(product);
        }

        return new Promise((resolve) => {
            transaction.oncomplete = () => resolve();
        });
    }

    /**
     * Récupérer les produits du cache
     */
    async getCachedProducts(search = '') {
        return new Promise((resolve) => {
            const transaction = this.db.transaction(['products_cache'], 'readonly');
            const store = transaction.objectStore('products_cache');
            const request = store.getAll();

            request.onsuccess = () => {
                let products = request.result;
                if (search) {
                    const q = search.toLowerCase();
                    products = products.filter(p => 
                        p.name.toLowerCase().includes(q) || 
                        p.sku.toLowerCase().includes(q)
                    );
                }
                resolve(products);
            };
        });
    }

    /**
     * Sauvegarder une vente hors-ligne
     */
    async savePendingSale(saleData) {
        return new Promise((resolve) => {
            const transaction = this.db.transaction(['pending_sales'], 'readwrite');
            const store = transaction.objectStore('pending_sales');
            
            const record = {
                ...saleData,
                created_at: new Date().toISOString(),
                synced: false
            };

            const request = store.add(record);
            request.onsuccess = () => resolve(request.result);
        });
    }

    /**
     * Récupérer les ventes en attente
     */
    async getPendingSales() {
        return new Promise((resolve) => {
            const transaction = this.db.transaction(['pending_sales'], 'readonly');
            const store = transaction.objectStore('pending_sales');
            const request = store.getAll();

            request.onsuccess = () => resolve(request.result);
        });
    }

    /**
     * Synchroniser les ventes en attente
     */
    async syncPendingSales() {
        const pendingSales = await this.getPendingSales();
        let synced = 0;
        let failed = 0;

        for (const sale of pendingSales) {
            try {
                const response = await fetch('/api/v1/sales/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify(sale)
                });

                if (response.ok) {
                    // Supprimer la vente synchronisée
                    const transaction = this.db.transaction(['pending_sales'], 'readwrite');
                    const store = transaction.objectStore('pending_sales');
                    store.delete(sale.id);
                    synced++;
                } else {
                    failed++;
                }
            } catch (error) {
                failed++;
            }
        }

        return { synced, failed, remaining: pendingSales.length - synced };
    }

    /**
     * Écouter les changements de connexion
     */
    listenConnection(callback) {
        window.addEventListener('online', () => {
            callback(true);
        });

        window.addEventListener('offline', () => {
            callback(false);
        });
    }
}

// Instance globale
window.offlinePOS = new OfflinePOS();

// Initialiser au chargement
document.addEventListener('DOMContentLoaded', async () => {
    await window.offlinePOS.init();
    
    // Écouter la connexion
    window.offlinePOS.listenConnection(async (isOnline) => {
        if (isOnline) {
            const result = await window.offlinePOS.syncPendingSales();
            if (result.synced > 0) {
                showNotification(`${result.synced} vente(s) synchronisée(s)`, 'success');
            }
        }
    });
});