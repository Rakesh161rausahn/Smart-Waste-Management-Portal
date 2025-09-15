/**
 * Scanner Manager for Smart Waste Management Portal
 * Handles QR code scanning and manual scan submission
 */

class ScannerManager {
    constructor() {
        this.isScanning = false;
        this.qrScanner = null;
        this.lastScanTime = 0;
        this.scanCooldown = 2000; // 2 seconds between scans
        this.initialized = false;
    }

    init() {
        console.log('[Scanner] Initializing scanner...');
        this.setupEventListeners();
        this.initialized = true;
        console.log('[Scanner] Scanner initialized');
    }

    setupEventListeners() {
        // Manual scan form
        const manualScanForm = document.getElementById('manual-scan-form');
        if (manualScanForm) {
            manualScanForm.addEventListener('submit', (e) => this.handleManualScan(e));
        }

        // Camera permission button
        const startCameraBtn = document.getElementById('start-camera-btn');
        if (startCameraBtn) {
            console.log('[Scanner] Camera button found, adding click listener');
            startCameraBtn.addEventListener('click', () => {
                console.log('[Scanner] Camera button clicked');
                this.requestCameraPermission();
            });
        } else {
            console.warn('[Scanner] Camera button not found in DOM');
        }

        // Initialize QR scanner when scan section becomes active
        document.addEventListener('sectionChanged', (e) => {
            if (e.detail.section === 'scan') {
                this.handleScanSectionActivated();
            } else {
                this.stopScanner();
            }
        });

        window.addEventListener('authStatusChanged', (e)=>{
            console.log('[Scanner] authStatusChanged', e.detail);
            const activeSection = document.querySelector('#scan.section.active');
            if (activeSection) {
                this.handleScanSectionActivated();
            }
        });
    }

    handleScanSectionActivated() {
        console.log('[Scanner] Scan section activated. isStudent=', authManager.isStudent());
        if (!authManager.isStudent()) {
            this.showLoginRequired();
            return;
        }
        
        // Re-setup camera button listener since DOM might have changed
        this.setupCameraButton();
        this.showCameraPermission();
    }

    setupCameraButton() {
        const startCameraBtn = document.getElementById('start-camera-btn');
        if (startCameraBtn) {
            console.log('[Scanner] Setting up camera button');
            // Remove existing listener to avoid duplicates
            const newBtn = startCameraBtn.cloneNode(true);
            startCameraBtn.parentNode.replaceChild(newBtn, startCameraBtn);
            
            // Add fresh listener
            newBtn.addEventListener('click', (e) => {
                e.preventDefault();
                console.log('[Scanner] Camera button clicked');
                this.requestCameraPermission();
            });

            // Test button functionality
            newBtn.style.cursor = 'pointer';
            newBtn.style.pointerEvents = 'auto';
            
            // Add visual feedback on hover
            newBtn.onmouseenter = () => {
                console.log('[Scanner] Mouse entered camera button');
                newBtn.style.transform = 'scale(1.05)';
            };
            newBtn.onmouseleave = () => {
                newBtn.style.transform = 'scale(1)';
            };
        } else {
            console.warn('[Scanner] Camera button not found');
        }
    }

    showLoginRequired() {
        const permissionDiv = document.getElementById('camera-permission');
        const qrReader = document.getElementById('qr-reader');
        
        if (permissionDiv && qrReader) {
            permissionDiv.innerHTML = `
                <div style="padding: 2rem; text-align: center; background: #fff3cd; border-radius: 8px; border: 1px solid #ffeaa7;">
                    <i class="fas fa-sign-in-alt" style="font-size: 3rem; color: #e17055; margin-bottom: 1rem;"></i>
                    <h3>Login Required</h3>
                    <p>Please log in to access the QR scanner.</p>
                    <button onclick="showSection('auth')" class="btn btn-primary" style="margin-top: 1rem;">
                        <i class="fas fa-sign-in-alt"></i> Login
                    </button>
                </div>
            `;
            permissionDiv.style.display = 'block';
            qrReader.innerHTML = '';
        }
    }

    showCameraPermission() {
        const permissionDiv = document.getElementById('camera-permission');
        const qrReader = document.getElementById('qr-reader');
        if (permissionDiv && qrReader) {
            let insecureNote = '';
            if (location.protocol !== 'https:' && location.hostname !== 'localhost' && location.hostname !== '127.0.0.1') {
                insecureNote = '<div style="margin-top:8px;color:#b71c1c;font-size:12px">Non-secure origin may block camera. Use http://localhost:5000 if possible.</div>';
            }
            
            // Reset to original HTML with camera button
            permissionDiv.innerHTML = `
                <div style="padding: 2rem; text-align: center; background: #f8f9fa; border-radius: 8px;">
                    <i class="fas fa-camera" style="font-size: 3rem; color: #28a745; margin-bottom: 1rem;"></i>
                    <h3>Camera Access Required</h3>
                    <p>To scan QR codes, we need permission to access your camera.</p>
                    <button id="start-camera-btn" class="btn btn-primary" style="margin-top: 1rem;">
                        <i class="fas fa-camera"></i> Start Camera
                    </button>
                    ${insecureNote}
                </div>
            `;
            
            permissionDiv.style.display = 'block';
            qrReader.innerHTML = '';
            
            // Re-setup the camera button after HTML is inserted
            setTimeout(() => {
                this.setupCameraButton();
            }, 100);
        }
    }

    async requestCameraPermission() {
        console.log('[Scanner] Start camera button clicked');
        const permissionDiv = document.getElementById('camera-permission');
        const startBtn = document.getElementById('start-camera-btn');
        
        if (startBtn) {
            startBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Starting Camera...';
            startBtn.disabled = true;
        }

        try {
            await this.setupRealScanner();
            if (permissionDiv) {
                permissionDiv.style.display = 'none';
            }
        } catch (error) {
            console.error('Camera permission denied:', error);
            showToast('Camera access denied. Please use manual entry below.', 'warning');
            this.setupDemoScanner();
        } finally {
            if (startBtn) {
                startBtn.innerHTML = '<i class="fas fa-camera"></i> Start Camera';
                startBtn.disabled = false;
            }
        }
    }

    async setupRealScanner() {
        console.log('[Scanner] Attempting Html5Qrcode initialization');
        let preflightOk = false;
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
            // Immediately stop tracks from preflight so library can re-open
            stream.getTracks().forEach(t=>t.stop());
            preflightOk = true;
            console.log('[Scanner] getUserMedia preflight success');
        } catch(err) {
            console.warn('[Scanner] getUserMedia preflight failed', err);
        }
        const qrReader = document.getElementById('qr-reader');
        if (!qrReader) return;
        qrReader.innerHTML = '';
        let html5Success = false;
        if (window.Html5Qrcode) {
            try {
                this.qrScanner = new Html5Qrcode('qr-reader');
                const config = { fps: 10, qrbox: { width: 250, height: 250 }, aspectRatio: 1.0 };
                await this.qrScanner.start(
                    { facingMode: 'environment' },
                    config,
                    (decodedText) => this.handleQRScan(decodedText),
                    (errorMessage) => console.log('QR scan error:', errorMessage)
                );
                this.isScanning = true;
                html5Success = true;
                showToast('Camera ready! Point at a QR code to scan.', 'success');
                console.log('[Scanner] Html5Qrcode started');
                return; // success path
            } catch (err) {
                console.error('[Scanner] Html5Qrcode failed', err);
            }
        } else {
            console.warn('[Scanner] Html5Qrcode library not loaded');
        }
        // If we reach here, html5 library failed. Try raw fallback if preflight succeeded or even if not.
        await this.setupRawVideoFallback();
    }

    async setupRawVideoFallback(){
        const qrReader = document.getElementById('qr-reader');
        if(!qrReader) return;
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia){
            console.warn('[Scanner] Raw video fallback not supported');
            this.setupDemoScanner();
            return;
        }
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
            const video = document.createElement('video');
            video.autoplay = true; video.playsInline = true; video.muted = true; video.style.width='100%';
            video.srcObject = stream;
            qrReader.innerHTML = '';
            qrReader.appendChild(video);
            showToast('Camera stream active (no QR decode library).', 'warning');
            console.log('[Scanner] Raw video fallback active');
        } catch(err){
            console.error('[Scanner] Raw video fallback failed', err);
            this.setupDemoScanner();
        }
    }

    setupDemoScanner() {
        const qrReader = document.getElementById('qr-reader');
        const permissionDiv = document.getElementById('camera-permission');
        
        if (!qrReader) return;

        if (permissionDiv) {
            permissionDiv.style.display = 'none';
        }

        // Show a helpful message when camera isn't available
        qrReader.innerHTML = `
            <div style="
                width: 100%;
                height: 300px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
                font-size: 1.2rem;
                text-align: center;
                border-radius: 8px;
                position: relative;
            ">
                <div>
                    <i class="fas fa-camera-slash" style="font-size: 3rem; margin-bottom: 1rem; display: block; opacity: 0.7;"></i>
                    <h3 style="margin-bottom: 0.5rem;">Camera Not Available</h3>
                    <p style="opacity: 0.8; margin-bottom: 1rem;">
                        Camera access was denied or not supported.<br>
                        Please use manual entry below.
                    </p>
                    <div style="background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 4px; margin-top: 1rem;">
                        <small style="opacity: 0.9;">
                            <strong>Tip:</strong> Visit http://localhost:5000/dustbins/qr-codes<br>
                            to view sample QR codes for testing
                        </small>
                    </div>
                </div>
            </div>
        `;

        this.isScanning = false;
    }

    stopScanner() {
        console.log('[Scanner] Stopping scanner');
        if (this.qrScanner && this.isScanning) {
            try {
                this.qrScanner.stop().then(() => {
                    console.log('QR scanner stopped successfully');
                }).catch((err) => {
                    console.error('Error stopping scanner:', err);
                });
            } catch (error) {
                console.error('Error stopping scanner:', error);
            }
        }
        this.isScanning = false;
        this.qrScanner = null;
    }

    async handleQRScan(decodedText) {
        console.log('[Scanner] handleQRScan called', decodedText);
        // Prevent rapid scanning
        const now = Date.now();
        if (now - this.lastScanTime < this.scanCooldown) {
            return;
        }
        this.lastScanTime = now;

        try {
            console.log('QR Code scanned:', decodedText);
            
            // Extract data from QR code URL
            const scanData = this.extractScanData(decodedText);
            if (!scanData) {
                showToast('Invalid QR code format', 'error');
                return;
            }

            // Show success feedback immediately
            showToast('QR Code detected! Processing...', 'info');

            // Submit scan
            await this.submitScan(scanData);

        } catch (error) {
            console.error('QR scan error:', error);
            showToast('Failed to process QR scan', 'error');
        }
    }

    extractScanData(qrText) {
        try {
            // Check if it's a URL (from our generated QR codes)
            if (qrText.includes('dustbin_id=')) {
                const url = new URL(qrText);
                const params = new URLSearchParams(url.search);
                
                return {
                    dustbin_id: params.get('dustbin_id'),
                    waste_type: params.get('waste_type') || null,
                    estimated_weight: params.get('estimated_weight') ? 
                                    parseFloat(params.get('estimated_weight')) : null
                };
            }
            
            // Check if it's just a dustbin ID
            if (qrText.match(/^DUSTBIN\d+$/)) {
                return {
                    dustbin_id: qrText,
                    waste_type: null,
                    estimated_weight: null
                };
            }

            // Legacy format - try to parse as URL with /scan/{dustbin_id}
            const url = new URL(qrText);
            const pathParts = url.pathname.split('/');
            const dustbinId = pathParts[pathParts.length - 1];
            
            if (dustbinId && dustbinId.startsWith('DUSTBIN')) {
                return {
                    dustbin_id: dustbinId,
                    waste_type: null,
                    estimated_weight: null
                };
            }
            
            return null;
            
        } catch (error) {
            // If URL parsing fails, try direct dustbin ID
            if (qrText.match(/^DUSTBIN\d+$/)) {
                return {
                    dustbin_id: qrText,
                    waste_type: null,
                    estimated_weight: null
                };
            }
            return null;
        }
    }

    async handleManualScan(e) {
        e.preventDefault();

        if (!authManager.isStudent()) {
            showToast('Please log in to submit scans', 'error');
            showSection('auth');
            return;
        }

        const formData = new FormData(e.target);
        const scanData = {
            dustbin_id: formData.get('dustbin_id').trim(),
            waste_type: formData.get('waste_type') || null,
            estimated_weight: formData.get('estimated_weight') ? 
                            parseFloat(formData.get('estimated_weight')) : null
        };

        // Validate dustbin ID
        if (!scanData.dustbin_id) {
            showToast('Please enter a dustbin ID', 'error');
            return;
        }

        await this.submitScan(scanData);
    }

    async submitScan(scanData) {
        try {
            console.log('[Scanner] Submitting scan:', scanData);
            console.log('[Scanner] Auth status:', {
                isAuthenticated: authManager.isAuthenticated(),
                isStudent: authManager.isStudent(),
                token: localStorage.getItem('authToken') ? 'present' : 'missing'
            });
            
            showLoading();

            // Submit scan to API
            const response = await api.createScan(scanData);
            console.log('[Scanner] Scan submission successful:', response);

            // Reset form
            const form = document.getElementById('manual-scan-form');
            if (form) {
                form.reset();
            }

            // Show success message
            const pointsAwarded = response.scan?.points_awarded || 1;
            showToast(
                `✅ Scan logged successfully! +${pointsAwarded} points earned.`, 
                'success'
            );

            // Update dashboard if available
            if (window.dashboardManager) {
                setTimeout(() => {
                    window.dashboardManager.refreshStats();
                }, 1000);
            }

            // Show scan details
            this.showScanSuccess(response.scan);

        } catch (error) {
            console.error('[Scanner] Scan submission error:', error);
            
            // FIX: Handle authentication errors specifically
            if (error.message.includes('Authorization') || error.message.includes('token') || error.message.includes('Unauthorized')) {
                showToast('Session expired. Please log in again.', 'error');
                showSection('auth');
                return;
            }
            
            // Handle network errors
            if (error.message.includes('Network error') || error.message.includes('Failed to fetch')) {
                showToast('Network error: Cannot connect to server. Please check if the backend is running.', 'error');
                return;
            }
            
            // Handle specific error cases
            if (error.message.includes('already scanned')) {
                showToast('You have already scanned this dustbin recently. Please wait before scanning again.', 'warning');
            } else if (error.message.includes('not found')) {
                showToast('Dustbin not found. Please check the ID and try again.', 'error');
            } else if (error.message.includes('not active')) {
                showToast('This dustbin is currently inactive.', 'error');
            } else if (error.message.includes('Student access required')) {
                showToast('Student access required. Please log in as a student.', 'error');
                showSection('auth');
            } else {
                showToast(`Failed to log scan: ${error.message}`, 'error');
            }
        } finally {
            hideLoading();
        }
    }

    showScanSuccess(scanData) {
        // Create a success modal or update UI to show scan details
        const scanDetails = `
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 3rem; color: #28a745; margin-bottom: 1rem;">
                    <i class="fas fa-check-circle"></i>
                </div>
                <h3>Scan Successful!</h3>
                <div style="margin: 1rem 0;">
                    <strong>Location:</strong> ${scanData.dustbin_location || 'Unknown'}<br>
                    <strong>Points Earned:</strong> +${scanData.points_awarded || 1}<br>
                    <strong>Time:</strong> ${formatDate(scanData.timestamp)}
                </div>
                <button onclick="showSection('dashboard')" class="btn btn-primary">
                    View Dashboard
                </button>
            </div>
        `;

        // For simplicity, we'll show this in a toast
        // In a real app, you might want a proper modal
        setTimeout(() => {
            showToast('Scan logged! Check your dashboard for updates.', 'info');
        }, 2000);
    }

    // Utility methods
    isValidUUID(str) {
        const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
        return uuidRegex.test(str);
    }

    getLastScanTime() {
        return this.lastScanTime;
    }

    isCurrentlyScanning() {
        return this.isScanning;
    }
}

// Global scanner manager instance
window.scannerManager = new ScannerManager();

// Initialize scanner immediately when script loads
document.addEventListener('DOMContentLoaded', () => {
    console.log('[Scanner] DOM loaded, initializing scanner');
    window.scannerManager.init();
});

// Also initialize on page load as fallback
window.addEventListener('load', () => {
    if (!window.scannerManager.initialized) {
        console.log('[Scanner] Page loaded, initializing scanner as fallback');
        window.scannerManager.init();
    }
});

// Global test function to debug camera button
window.testCameraButton = () => {
    console.log('Testing camera button...');
    const btn = document.getElementById('start-camera-btn');
    if (btn) {
        console.log('Button found:', btn);
        console.log('Button style:', window.getComputedStyle(btn));
        console.log('Button parent:', btn.parentElement);
        btn.click();
    } else {
        console.log('Button not found');
    }
};
