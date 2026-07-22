/**
 * STOCKPRO - Scanner Code-Barres pour Point de Vente
 * Utilise l'API BarcodeDetector du navigateur
 */

class BarcodeScannerPOS {
    constructor(options = {}) {
        this.videoElement = null;
        this.scanning = false;
        this.stream = null;
        this.detector = null;
        this.onDetected = options.onDetected || null;
        this.onError = options.onError || null;
        this.scanInterval = null;
        this.lastScanned = '';
        this.scanCooldown = 2000; // ms entre scans
        this.lastScanTime = 0;
    }

    /**
     * Démarrer le scanner
     */
    async start(videoElementId) {
        this.videoElement = document.getElementById(videoElementId);
        
        if (!this.videoElement) {
            this.showError('Élément vidéo non trouvé');
            return false;
        }

        try {
            // Vérifier si BarcodeDetector est supporté
            if ('BarcodeDetector' in window) {
                this.detector = new BarcodeDetector({
                    formats: ['ean_13', 'ean_8', 'code_128', 'code_39', 'qr_code']
                });
            }

            // Accéder à la caméra
            this.stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    facingMode: 'environment',
                    width: { ideal: 640 },
                    height: { ideal: 480 }
                }
            });

            this.videoElement.srcObject = this.stream;
            await this.videoElement.play();
            
            this.scanning = true;
            this.startScanLoop();
            
            return true;
        } catch (error) {
            this.showError('Impossible d\'accéder à la caméra: ' + error.message);
            return false;
        }
    }

    /**
     * Boucle de scan
     */
    startScanLoop() {
        const scan = async () => {
            if (!this.scanning) return;

            try {
                if (this.detector) {
                    // Utiliser l'API native BarcodeDetector
                    const barcodes = await this.detector.detect(this.videoElement);
                    
                    if (barcodes.length > 0) {
                        const now = Date.now();
                        if (now - this.lastScanTime > this.scanCooldown) {
                            this.lastScanTime = now;
                            const barcode = barcodes[0].rawValue;
                            if (barcode !== this.lastScanned) {
                                this.lastScanned = barcode;
                                this.onBarcodeDetected(barcode);
                            }
                        }
                    }
                }
            } catch (error) {
                console.warn('Erreur scan:', error);
            }

            if (this.scanning) {
                requestAnimationFrame(scan);
            }
        };

        requestAnimationFrame(scan);
    }

    /**
     * Code-barres détecté
     */
    async onBarcodeDetected(barcode) {
        // Feedback visuel
        this.showScanFeedback();
        
        // Rechercher le produit via l'API
        try {
            const response = await fetch(`/api/v1/products/?barcode=${barcode}`);
            const data = await response.json();
            
            if (data.results && data.results.length > 0) {
                const product = data.results[0];
                
                // Jouer un son de succès
                this.playBeep();
                
                // Ajouter au panier
                if (this.onDetected) {
                    this.onDetected(product);
                }
                
                // Afficher le nom du produit
                this.showProductInfo(product);
            } else {
                // Son d'erreur
                this.playErrorBeep();
                this.showProductNotFound(barcode);
            }
        } catch (error) {
            console.error('Erreur recherche produit:', error);
        }
    }

    /**
     * Feedback visuel de scan
     */
    showScanFeedback() {
        const overlay = document.getElementById('scanOverlay');
        if (overlay) {
            overlay.classList.add('scan-success');
            setTimeout(() => overlay.classList.remove('scan-success'), 300);
        }
    }

    /**
     * Afficher les infos du produit scanné
     */
    showProductInfo(product) {
        const infoDiv = document.getElementById('scannedProductInfo');
        if (infoDiv) {
            infoDiv.innerHTML = `
                <div class="alert alert-success alert-dismissible fade show mb-0">
                    <div class="d-flex align-items-center">
                        <i class="bi bi-check-circle-fill me-2 fs-4"></i>
                        <div>
                            <strong>${product.name}</strong><br>
                            <small>${formatCurrency(product.selling_price)} - Stock: ${product.current_stock}</small>
                        </div>
                    </div>
                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                </div>
            `;
            
            // Auto-hide
            setTimeout(() => {
                const alert = infoDiv.querySelector('.alert');
                if (alert) {
                    const bsAlert = new bootstrap.Alert(alert);
                    bsAlert.close();
                }
            }, 2000);
        }
    }

    /**
     * Produit non trouvé
     */
    showProductNotFound(barcode) {
        const infoDiv = document.getElementById('scannedProductInfo');
        if (infoDiv) {
            infoDiv.innerHTML = `
                <div class="alert alert-warning alert-dismissible fade show mb-0">
                    <i class="bi bi-exclamation-triangle me-2"></i>
                    Code-barres <strong>${barcode}</strong> non trouvé
                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                </div>
            `;
        }
    }

    /**
     * Sons de feedback
     */
    playBeep() {
        this.playTone(800, 100);
    }

    playErrorBeep() {
        this.playTone(200, 300);
    }

    playTone(frequency, duration) {
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const oscillator = ctx.createOscillator();
            const gainNode = ctx.createGain();
            
            oscillator.connect(gainNode);
            gainNode.connect(ctx.destination);
            
            oscillator.frequency.value = frequency;
            oscillator.type = 'square';
            gainNode.gain.value = 0.1;
            
            oscillator.start();
            setTimeout(() => {
                oscillator.stop();
                ctx.close();
            }, duration);
        } catch (e) {
            // Audio non supporté
        }
    }

    /**
     * Mode manuel (fallback)
     */
    enableManualMode(inputId) {
        const input = document.getElementById(inputId);
        if (!input) return;

        input.addEventListener('keypress', async (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                const barcode = input.value.trim();
                if (barcode) {
                    await this.onBarcodeDetected(barcode);
                    input.value = '';
                }
            }
        });

        input.focus();
    }

    /**
     * Arrêter le scanner
     */
    stop() {
        this.scanning = false;
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
        }
        if (this.videoElement) {
            this.videoElement.srcObject = null;
        }
    }

    showError(message) {
        console.error(message);
        if (this.onError) {
            this.onError(message);
        }
    }
}

// Export global
window.BarcodeScannerPOS = BarcodeScannerPOS;