/**
 * Authentication Module for Smart Waste Management Portal
 * Handles user login, registration, and session management
 */

class AuthManager {
    constructor() {
        this.currentUser = null;
        this.userType = null;
        this.pendingEmail = null;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.checkAuthStatus();
        
        // FIX: Listen for token expiry events from API
        window.addEventListener('authTokenExpired', (e) => {
            console.warn('[Auth] Token expired, logging out user', e.detail);
            this.handleTokenExpiry();
        });
    }

    // FIX: Handle token expiry gracefully
    handleTokenExpiry() {
        this.currentUser = null;
        this.userType = null;
        this.pendingEmail = null;
        this.updateUI();
        showToast('Your session has expired. Please log in again.', 'warning');
        showSection('auth');
    }

    setupEventListeners() {
        // Auth tab switching
        document.querySelectorAll('.auth-tab').forEach(tab => {
            tab.addEventListener('click', () => this.switchAuthTab(tab.dataset.tab));
        });

        // Form submissions
        const loginForm = document.getElementById('login-form-element');
        const registerForm = document.getElementById('register-form-element');
        const otpForm = document.getElementById('otp-form-element');

        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }

        if (registerForm) {
            registerForm.addEventListener('submit', (e) => this.handleRegister(e));
        }

        if (otpForm) {
            otpForm.addEventListener('submit', (e) => this.handleOTPVerification(e));
        }

        // Resend OTP
        const resendBtn = document.getElementById('resend-otp');
        if (resendBtn) {
            resendBtn.addEventListener('click', () => this.resendOTP());
        }

        // Get started button
        const getStartedBtn = document.getElementById('get-started-btn');
        if (getStartedBtn) {
            getStartedBtn.addEventListener('click', () => {
                if (this.currentUser) {
                    showSection('dashboard');
                } else {
                    showSection('auth');
                }
            });
        }

        // Auth link in navigation
        const authLink = document.getElementById('auth-link');
        if (authLink) {
            authLink.addEventListener('click', (e) => {
                e.preventDefault();
                if (this.currentUser) {
                    this.logout();
                } else {
                    showSection('auth');
                }
            });
        }
    }

    switchAuthTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.auth-tab').forEach(tab => {
            tab.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // Update form visibility
        document.querySelectorAll('.auth-form').forEach(form => {
            form.classList.remove('active');
        });
        document.getElementById(`${tabName}-form`).classList.add('active');
    }

    async handleLogin(e) {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        const email = formData.get('email').trim().toLowerCase();

        if (!email) {
            showToast('Please enter your email address', 'error');
            return;
        }

        try {
            const response = await api.login(email);
            this.pendingEmail = email;
            
            // Check if login is complete (no OTP required)
            if (response.data.access_token) {
                // Direct login without OTP
                api.setToken(response.data.access_token);
                
                if (response.data.student) {
                    this.currentUser = response.data.student;
                    this.userType = 'student';
                    showSection('dashboard');
                } else if (response.data.admin) {
                    this.currentUser = response.data.admin;
                    this.userType = 'admin';
                    showSection('admin');
                }
                
                this.updateUI();
                showToast('Login successful! Welcome back!', 'success');
            } else {
                // OTP required - show OTP form
                this.switchAuthTab('otp');
                document.querySelector('#otp-form p').textContent = 
                    `Enter the 6-digit code sent to ${email}`;
                
                showToast('Login code sent to your email', 'success');
            }
        } catch (error) {
            showToast(error.message, 'error');
        }
    }

    async handleRegister(e) {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        const userData = {
            name: formData.get('name').trim(),
            email: formData.get('email').trim().toLowerCase(),
            phone: formData.get('phone').trim() || null
        };

        if (!userData.name || !userData.email) {
            showToast('Please fill in all required fields', 'error');
            return;
        }

        if (!this.isValidEmail(userData.email)) {
            showToast('Please enter a valid email address', 'error');
            return;
        }

        try {
            const response = await api.register(userData);
            this.pendingEmail = userData.email;
            
            // Check if registration is complete (no OTP required)
            if (response.data.access_token) {
                // Direct registration without OTP
                api.setToken(response.data.access_token);
                this.currentUser = response.data.student;
                this.userType = 'student';
                this.updateUI();
                showSection('dashboard');
                showToast('Registration completed successfully! Welcome to Smart Waste Portal!', 'success');
            } else {
                // OTP required - show OTP form
                this.switchAuthTab('otp');
                document.querySelector('#otp-form h2').textContent = 'Complete Registration';
                document.querySelector('#otp-form p').textContent = 
                    `Enter the 6-digit code sent to ${userData.email}`;
                
                showToast('Registration initiated. Please check your email for verification code.', 'success');
            }
        } catch (error) {
            showToast(error.message, 'error');
        }
    }

    async handleOTPVerification(e) {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        const otp = formData.get('otp').trim();

        if (!otp || otp.length !== 6) {
            showToast('Please enter a valid 6-digit code', 'error');
            return;
        }

        if (!this.pendingEmail) {
            showToast('Session expired. Please try again.', 'error');
            showSection('auth');
            return;
        }

        try {
            let response;
            
            // Check if this is for registration or login
            const otpFormTitle = document.querySelector('#otp-form h2').textContent;
            
            if (otpFormTitle.includes('Registration')) {
                response = await api.verifyOTP(this.pendingEmail, otp);
            } else {
                response = await api.verifyLogin(this.pendingEmail, otp);
            }

            // Store auth token and user data
            if (response.data.access_token) {
                api.setToken(response.data.access_token);
                
                if (response.data.student) {
                    this.currentUser = response.data.student;
                    this.userType = 'student';
                } else if (response.data.admin) {
                    this.currentUser = response.data.admin;
                    this.userType = 'admin';
                }

                this.updateUI();
                
                if (this.userType === 'admin') {
                    showSection('admin');
                } else {
                    showSection('dashboard');
                }

                showToast('Welcome to Smart Waste Portal!', 'success');
            }

        } catch (error) {
            showToast(error.message, 'error');
        }
    }

    async resendOTP() {
        if (!this.pendingEmail) {
            showToast('No pending verification found', 'error');
            return;
        }

        try {
            // Determine if this is for registration or login
            const otpFormTitle = document.querySelector('#otp-form h2').textContent;
            
            if (otpFormTitle.includes('Registration')) {
                // For registration, we need to register again
                showToast('Please restart the registration process', 'info');
                this.switchAuthTab('register');
            } else {
                // For login, resend login OTP
                await api.login(this.pendingEmail);
                showToast('New verification code sent', 'success');
            }
        } catch (error) {
            showToast(error.message, 'error');
        }
    }

    async checkAuthStatus() {
        const token = localStorage.getItem('authToken');
        if (!token) {
            this.updateUI();
            return;
        }

        try {
            const response = await api.getProfile();
            this.currentUser = response.user;
            this.userType = response.type;
            this.updateUI();
        } catch (error) {
            // Token is invalid, clear it
            api.clearToken();
            this.currentUser = null;
            this.userType = null;
            this.updateUI();
        }
    }

    async logout() {
        try {
            await api.logout();
        } catch (error) {
            console.error('Logout error:', error);
        } finally {
            // Clear local data regardless of API response
            api.clearToken();
            this.currentUser = null;
            this.userType = null;
            this.pendingEmail = null;
            this.updateUI();
            showSection('home');
            showToast('You have been logged out', 'info');
        }
    }

    updateUI() {
        const authLink = document.getElementById('auth-link');
        const userInfo = document.getElementById('user-info');
        
        // Navigation links
        const dashboardLink = document.querySelector('[data-section="dashboard"]');
        const scanLink = document.querySelector('[data-section="scan"]');
        const adminLink = document.querySelector('[data-section="admin"]');

        if (this.currentUser) {
            // User is logged in
            if (authLink) {
                authLink.textContent = 'Logout';
                authLink.onclick = () => this.logout();
            }

            // Show user info
            if (userInfo) {
                const initials = this.currentUser.name.split(' ')
                    .map(word => word[0])
                    .join('')
                    .toUpperCase();

                userInfo.innerHTML = `
                    <div class="user-avatar">${initials}</div>
                    <div class="user-details">
                        <div class="user-name">${this.currentUser.name}</div>
                        <div class="user-email">${this.currentUser.email}</div>
                    </div>
                `;
            }

            // Show appropriate navigation links
            if (this.userType === 'student') {
                if (dashboardLink) dashboardLink.style.display = 'block';
                if (scanLink) scanLink.style.display = 'block';
                if (adminLink) adminLink.style.display = 'none';
            } else if (this.userType === 'admin') {
                if (dashboardLink) dashboardLink.style.display = 'none';
                if (scanLink) scanLink.style.display = 'none';
                if (adminLink) adminLink.style.display = 'block';
            }

        } else {
            // User is not logged in
            if (authLink) {
                authLink.textContent = 'Login';
                authLink.onclick = () => showSection('auth');
            }

            if (userInfo) {
                userInfo.innerHTML = '';
            }

            // Hide authenticated navigation links
            if (dashboardLink) dashboardLink.style.display = 'none';
            if (scanLink) scanLink.style.display = 'none';
            if (adminLink) adminLink.style.display = 'none';
        }

        // After all UI adjustments, emit an event so other modules (scanner) can react
        try {
            const detail = { loggedIn: !!this.currentUser, userType: this.userType };
            window.dispatchEvent(new CustomEvent('authStatusChanged', { detail }));
            console.log('[Auth] Dispatched authStatusChanged', detail);
        } catch(e){ console.warn('authStatusChanged dispatch failed', e); }
    }

    isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }

    // Admin login (separate from student login)
    async adminLogin(email, password) {
        try {
            const response = await api.adminLogin(email, password);
            
            if (response.data.access_token) {
                api.setToken(response.data.access_token);
                this.currentUser = response.data.admin;
                this.userType = 'admin';
                this.updateUI();
                showSection('admin');
                showToast('Admin login successful', 'success');
                return true;
            }
        } catch (error) {
            showToast(error.message, 'error');
            return false;
        }
    }

    // Get current user data
    getCurrentUser() {
        return this.currentUser;
    }

    // Get user type
    getUserType() {
        return this.userType;
    }

    // Check if user is authenticated
    isAuthenticated() {
        return !!this.currentUser;
    }

    // Check if user is admin
    isAdmin() {
        return this.userType === 'admin';
    }

    // Check if user is student
    isStudent() {
        return this.userType === 'student';
    }
}

// Global auth manager instance
const authManager = new AuthManager();
