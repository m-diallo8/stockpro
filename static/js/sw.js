/**
 * STOCKPRO - Service Worker pour PWA
 * Permet le fonctionnement hors-ligne et l'installation sur mobile
 */

const CACHE_NAME = 'stockpro-v1.0.0';
const STATIC_CACHE = 'stockpro-static-v1';
const DYNAMIC_CACHE = 'stockpro-dynamic-v1';

// Fichiers à mettre en cache immédiatement
const STATIC_ASSETS = [
    '/',
    '/static/css/style.css',
    '/static/css/dark-mode.css',
    '/static/js/main.js',
    '/static/js/pos_cart.js',
    '/static/js/barcode_scanner.js',
    '/static/js/form_validation.js',
    '/static/js/ajax_search.js',
    '/static/js/dashboard_charts.js',
    '/static/js/ticket_printer.js',
    '/static/img/logo.png',
    '/static/img/icon-72x72.png',
    '/static/img/icon-96x96.png',
    '/static/img/icon-128x128.png',
    '/static/img/icon-144x144.png',
    '/static/img/icon-152x152.png',
    '/static/img/icon-192x192.png',
    '/static/img/icon-384x384.png',
    '/static/img/icon-512x512.png',
    'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css',
    'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css',
    'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js',
    'https://code.jquery.com/jquery-3.7.1.min.js',
    'https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js',
];

// Installation du Service Worker
self.addEventListener('install', (event) => {
    console.log('[SW] Installation...');
    
    event.waitUntil(
        caches.open(STATIC_CACHE)
            .then((cache) => {
                console.log('[SW] Mise en cache des assets statiques');
                return cache.addAll(STATIC_ASSETS);
            })
            .then(() => {
                console.log('[SW] Installation terminée');
                return self.skipWaiting();
            })
    );
});

// Activation du Service Worker
self.addEventListener('activate', (event) => {
    console.log('[SW] Activation...');
    
    event.waitUntil(
        caches.keys()
            .then((cacheNames) => {
                return Promise.all(
                    cacheNames
                        .filter((name) => {
                            return name !== STATIC_CACHE && name !== DYNAMIC_CACHE;
                        })
                        .map((name) => {
                            console.log('[SW] Suppression ancien cache:', name);
                            return caches.delete(name);
                        })
                );
            })
            .then(() => {
                console.log('[SW] Activation terminée');
                return self.clients.claim();
            })
    );
});

// Stratégie de cache : Network First, puis Cache
self.addEventListener('fetch', (event) => {
    // Ignorer les requêtes API (toujours depuis le réseau)
    if (event.request.url.includes('/api/')) {
        return;
    }
    
    // Ignorer les requêtes POST, PUT, DELETE
    if (event.request.method !== 'GET') {
        return;
    }
    
    event.respondWith(
        fetch(event.request)
            .then((response) => {
                // Mettre en cache la réponse
                const clonedResponse = response.clone();
                caches.open(DYNAMIC_CACHE)
                    .then((cache) => {
                        cache.put(event.request, clonedResponse);
                    });
                return response;
            })
            .catch(() => {
                // Si le réseau échoue, servir depuis le cache
                return caches.match(event.request)
                    .then((cachedResponse) => {
                        if (cachedResponse) {
                            return cachedResponse;
                        }
                        // Page hors-ligne par défaut
                        if (event.request.headers.get('accept').includes('text/html')) {
                            return caches.match('/offline/');
                        }
                    });
            })
    );
});

// Écouter les messages du client
self.addEventListener('message', (event) => {
    if (event.data === 'SKIP_WAITING') {
        self.skipWaiting();
    }
});

// Notification Push
self.addEventListener('push', (event) => {
    const options = {
        body: event.data ? event.data.text() : 'Nouvelle notification STOCKPRO',
        icon: '/static/img/icon-192x192.png',
        badge: '/static/img/badge.png',
        vibrate: [200, 100, 200],
        tag: 'stockpro-notification',
        data: {
            url: '/'
        }
    };
    
    event.waitUntil(
        self.registration.showNotification('STOCKPRO', options)
    );
});

// Clic sur notification
self.addEventListener('notificationclick', (event) => {
    event.notification.close();
    
    event.waitUntil(
        clients.openWindow(event.notification.data.url || '/')
    );
});