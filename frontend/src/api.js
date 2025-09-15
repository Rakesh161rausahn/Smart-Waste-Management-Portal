/**
 * API Service for Smart Waste Management Portal
 * Handles all HTTP requests to the backend API
 */

class APIService {
    constructor() {
        this.baseURL = 'http://localhost:5000/api';
        this.token = localStorage.getItem('authToken');
    }

    /**
     * Get authorization headers
     */
    getHeaders() {
        const headers = {
            'Content-Type': 'application/json',
        };
        
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        
        return headers;
    }

    /**
     * Set authentication token
     */
    setToken(token) {
        this.token = token;
        localStorage.setItem('authToken', token);
    }

    /**
     * Clear authentication token
     */
    clearToken() {
        this.token = null;
        localStorage.removeItem('authToken');
    }

    /**
     * Make HTTP request
     */
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: this.getHeaders(),
            ...options,
        };

        try {
            console.log('[API] Making request to:', url, 'with config:', config);
            showLoading();
            
            const response = await fetch(url, config);
            console.log('[API] Response status:', response.status, response.statusText);
            
            // Check if response is JSON
            const contentType = response.headers.get("content-type");
            let data;
            
            if (contentType && contentType.indexOf("application/json") !== -1) {
                data = await response.json();
            } else {
                const text = await response.text();
                console.error('[API] Non-JSON response:', text);
                data = { error: `Server returned non-JSON response: ${text}` };
            }

            if (!response.ok) {
                console.error('[API] Request failed with status:', response.status, 'data:', data);
                
                // FIX: Handle authentication errors properly
                if (response.status === 401 || response.status === 403) {
                    console.warn('Authentication failed, clearing token');
                    this.clearToken();
                    // Dispatch event to notify auth manager
                    window.dispatchEvent(new CustomEvent('authTokenExpired', { 
                        detail: { error: data.error, status: response.status } 
                    }));
                }
                
                const errorMessage = data.error || data.message || `HTTP ${response.status}: ${response.statusText}`;
                throw new Error(errorMessage);
            }

            console.log('[API] Request successful:', data);
            return data;
        } catch (error) {
            console.error('[API] Request failed:', {
                url,
                error: error.message,
                stack: error.stack
            });
            
            // Provide more specific error messages
            if (error.name === 'TypeError' && error.message.includes('fetch')) {
                throw new Error('Network error: Cannot connect to server. Please check if the server is running on http://localhost:5000');
            } else if (error.name === 'TypeError' && error.message.includes('Failed to fetch')) {
                throw new Error('Network error: Failed to fetch. Please check your internet connection and server status.');
            }
            
            throw error;
        } finally {
            hideLoading();
        }
    }

    /**
     * GET request
     */
    async get(endpoint) {
        return this.request(endpoint, {
            method: 'GET',
        });
    }

    /**
     * POST request
     */
    async post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    /**
     * PUT request
     */
    async put(endpoint, data) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data),
        });
    }

    /**
     * DELETE request
     */
    async delete(endpoint) {
        return this.request(endpoint, {
            method: 'DELETE',
        });
    }

    // Authentication endpoints
    async register(userData) {
        return this.post('/auth/register', userData);
    }

    async verifyOTP(email, otp) {
        return this.post('/auth/verify-otp', { email, otp });
    }

    async login(email) {
        return this.post('/auth/login', { email });
    }

    async verifyLogin(email, otp) {
        return this.post('/auth/verify-login', { email, otp });
    }

    async adminLogin(email, password) {
        return this.post('/auth/admin/login', { email, password });
    }

    async getProfile() {
        return this.get('/auth/profile');
    }

    async logout() {
        return this.post('/auth/logout');
    }

    // Dustbin endpoints
    async getDustbins(filters = {}) {
        const params = new URLSearchParams(filters);
        return this.get(`/dustbins?${params}`);
    }

    async getDustbin(id) {
        return this.get(`/dustbins/${id}`);
    }

    async createDustbin(dustbinData) {
        return this.post('/dustbins', dustbinData);
    }

    async updateDustbin(id, dustbinData) {
        return this.put(`/dustbins/${id}`, dustbinData);
    }

    async deleteDustbin(id) {
        return this.delete(`/dustbins/${id}`);
    }

    async regenerateQR(id) {
        return this.post(`/dustbins/${id}/regenerate-qr`);
    }

    async getDustbinStats() {
        return this.get('/dustbins/stats');
    }

    // Scan endpoints
    async createScan(scanData) {
        return this.post('/scans', scanData);
    }

    async getScans(filters = {}) {
        const params = new URLSearchParams(filters);
        return this.get(`/scans?${params}`);
    }

    async getScan(id) {
        return this.get(`/scans/${id}`);
    }

    async updateScan(id, scanData) {
        return this.put(`/scans/${id}`, scanData);
    }

    async deleteScan(id) {
        return this.delete(`/scans/${id}`);
    }

    async getScanStats() {
        return this.get('/scans/stats');
    }

    async getRecentScans(limit = 10) {
        return this.get(`/scans/recent?limit=${limit}`);
    }

    // Leaderboard endpoints
    async getLeaderboard(period = 'month', limit = 50) {
        return this.get(`/leaderboard?period=${period}&limit=${limit}`);
    }

    async getMyPosition(period = 'month') {
        return this.get(`/leaderboard/my-position?period=${period}`);
    }

    async getLeaderboardStats(period = 'month') {
        return this.get(`/leaderboard/stats?period=${period}`);
    }

    async getAchievements() {
        return this.get('/leaderboard/achievements');
    }

    async getWeeklyChallenge() {
        return this.get('/leaderboard/weekly-challenge');
    }

    // Admin endpoints
    async getAdminDashboard() {
        return this.get('/admin/dashboard');
    }

    async getStudents(filters = {}) {
        const params = new URLSearchParams(filters);
        return this.get(`/admin/students?${params}`);
    }

    async updateStudent(id, studentData) {
        return this.put(`/admin/students/${id}`, studentData);
    }

    async createAdmin(adminData) {
        return this.post('/admin/create-admin', adminData);
    }

    async getAnalytics() {
        return this.get('/admin/analytics');
    }

    async exportScans(filters = {}) {
        const params = new URLSearchParams(filters);
        const response = await fetch(`${this.baseURL}/admin/export/scans?${params}`, {
            headers: this.getHeaders(),
        });
        
        if (!response.ok) {
            throw new Error('Export failed');
        }
        
        return response.blob();
    }

    async exportLeaderboard(period = 'month') {
        const response = await fetch(`${this.baseURL}/admin/export/leaderboard?period=${period}`, {
            headers: this.getHeaders(),
        });
        
        if (!response.ok) {
            throw new Error('Export failed');
        }
        
        return response.blob();
    }
}

// Global API instance
const api = new APIService();

/**
 * Utility functions for loading states and notifications
 */
function showLoading() {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) {
        spinner.classList.add('show');
    }
}

function hideLoading() {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) {
        spinner.classList.remove('show');
    }
}

function showToast(message, type = 'info', duration = 5000) {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const iconMap = {
        success: 'fas fa-check-circle',
        error: 'fas fa-exclamation-circle',
        warning: 'fas fa-exclamation-triangle',
        info: 'fas fa-info-circle'
    };

    toast.innerHTML = `
        <i class="toast-icon ${iconMap[type]}"></i>
        <span class="toast-message">${message}</span>
        <i class="toast-close fas fa-times"></i>
    `;

    // Add close functionality
    const closeBtn = toast.querySelector('.toast-close');
    closeBtn.addEventListener('click', () => {
        toast.remove();
    });

    container.appendChild(toast);

    // Auto remove after duration
    setTimeout(() => {
        if (toast.parentNode) {
            toast.remove();
        }
    }, duration);
}

function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('show');
        // Prevent body scroll
        document.body.style.overflow = 'hidden';
    }
}

function hideModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('show');
        // Restore body scroll
        document.body.style.overflow = '';
    }
}

// Close modal when clicking outside
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal')) {
        e.target.classList.remove('show');
        document.body.style.overflow = '';
    }
});

// Format date for display
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Format relative time
function formatRelativeTime(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffInSeconds = Math.floor((now - date) / 1000);

    if (diffInSeconds < 60) {
        return 'Just now';
    } else if (diffInSeconds < 3600) {
        const minutes = Math.floor(diffInSeconds / 60);
        return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
    } else if (diffInSeconds < 86400) {
        const hours = Math.floor(diffInSeconds / 3600);
        return `${hours} hour${hours > 1 ? 's' : ''} ago`;
    } else {
        const days = Math.floor(diffInSeconds / 86400);
        return `${days} day${days > 1 ? 's' : ''} ago`;
    }
}

// Download file
function downloadFile(blob, filename) {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.style.display = 'none';
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
}
