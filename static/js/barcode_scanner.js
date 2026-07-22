/**
 * STOCKPRO - Barcode Scanner
 * Utilise la caméra pour scanner des codes-barres
 */

class BarcodeScanner {
    constructor() {
        this.video = null;
        this.canvas = null;
        this.stream = null;
        this.scanning = false;
        this.onScanCallback = null;
    }

    /**
     * Initialise le scanner avec la caméra
     * @param {string} videoElementId - ID de l'élément video
     * @param {function} callback - Fonction appelée quand un code est scanné
     */
    async init(videoElementId, callback) {
        this.video = document.getElementById(videoElementId);
        this.canvas = document.createElement('canvas');
        this.onScanCallback = callback;

        try {
            this.stream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode: 'environment', width: 640, height: 480 }
            });
            this.video.srcObject = this.stream;
            this.video.play();
            this.startScanning();
        } catch (error) {
            console.error('Erreur caméra:', error);
            this.showFallbackInput();
        }
    }

    /**
     * Démarre le scan continu
     */
    startScanning() {
        this.scanning = true;
        this.scanLoop();
    }

    /**
     * Boucle de scan
     */
    scanLoop() {
        if (!this.scanning) return;

        const context = this.canvas.getContext('2d');
        this.canvas.width = this.video.videoWidth;
        this.canvas.height = this.video.videoHeight;
        context.drawImage(this.video, 0, 0, this.canvas.width, this.canvas.height);

        // Chercher un code-barres dans l'image
        const imageData = context.getImageData(0, 0, this.canvas.width, this.canvas.height);
        const barcode = this.detectBarcode(imageData);

        if (barcode && this.onScanCallback) {
            this.onScanCallback(barcode);
            this.stop();
            return;
        }

        requestAnimationFrame(() => this.scanLoop());
    }

    /**
     * Détection simplifiée de code-barres
     * Pour une vraie implémentation, utiliser une librairie comme QuaggaJS ou ZXing
     */
    detectBarcode(imageData) {
        // Simulation - retourne un code aléatoire pour la démo
        // En production, utiliser QuaggaJS ou l'API BarcodeDetector
        return null;
    }

    /**
     * Affiche un champ de saisie manuel en fallback
     */
    showFallbackInput() {
        const container = this.video?.parentElement;
        if (!container) return;

        container.innerHTML = `
            <div class="barcode-manual-input p-3">
                <label class="form-label">Scanner non disponible</label>
                <div class="input-group">
                    <input type="text" class="form-control" id="manualBarcode" 
                           placeholder="Entrez le code-barres manuellement" autofocus>
                    <button class="btn btn-primary" id="searchBarcodeBtn">
                        <i class="bi bi-search"></i> Rechercher
                    </button>
                </div>
            </div>
        `;

        document.getElementById('searchBarcodeBtn').addEventListener('click', () => {
            const barcode = document.getElementById('manualBarcode').value.trim();
            if (barcode && this.onScanCallback) {
                this.onScanCallback(barcode);
            }
        });

        document.getElementById('manualBarcode').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                const barcode = e.target.value.trim();
                if (barcode && this.onScanCallback) {
                    this.onScanCallback(barcode);
                }
            }
        });
    }

    /**
     * Arrête le scanner
     */
    stop() {
        this.scanning = false;
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
        }
    }
}

// Export global
window.BarcodeScanner = BarcodeScanner;


/**
 * Utilitaire : Recherche produit par code-barres via API
 */
async function searchProductByBarcode(barcode) {
    try {
        const response = await fetch(`/api/v1/products/?barcode=${encodeURIComponent(barcode)}`);
        const data = await response.json();
        
        if (data.results && data.results.length > 0) {
            return data.results[0];
        }
        return null;
    } catch (error) {
        console.error('Erreur recherche code-barres:', error);
        return null;
    }
}

window.searchProductByBarcode = searchProductByBarcode;