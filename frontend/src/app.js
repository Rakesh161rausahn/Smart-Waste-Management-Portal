/**
 * Main Application Script for Smart Waste Management Portal
 * Handles navigation, section switching, and app initialization
 */

class WastePortalApp {
    constructor() {
        this.currentSection = 'home';
        this.init();
    }

    init() {
        this.setupNavigation();
        this.setupResponsiveMenu();
        this.loadInitialSection();
        
        // Initialize other components after DOM is ready
        document.addEventListener('DOMContentLoaded', () => {
            this.initializeComponents();
        });
    }

    setupNavigation() {
        // Navigation link clicks
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = link.dataset.section;
                if (section) {
                    this.showSection(section);
                }
            });
        });

        // Handle browser back/forward buttons
        window.addEventListener('popstate', (e) => {
            const section = e.state?.section || 'home';
            this.showSection(section, false);
        });
    }

    setupResponsiveMenu() {
        const navToggle = document.getElementById('nav-toggle');
        const navMenu = document.getElementById('nav-menu');

        if (navToggle && navMenu) {
            navToggle.addEventListener('click', () => {
                navMenu.classList.toggle('active');
                navToggle.classList.toggle('active');
            });

            // Close menu when clicking on a link (mobile)
            document.querySelectorAll('.nav-link').forEach(link => {
                link.addEventListener('click', () => {
                    navMenu.classList.remove('active');
                    navToggle.classList.remove('active');
                });
            });

            // Close menu when clicking outside (mobile)
            document.addEventListener('click', (e) => {
                if (!navToggle.contains(e.target) && !navMenu.contains(e.target)) {
                    navMenu.classList.remove('active');
                    navToggle.classList.remove('active');
                }
            });
        }
    }

    loadInitialSection() {
        // Check URL hash for initial section
        const hash = window.location.hash.substring(1);
        if (hash && this.isValidSection(hash)) {
            this.showSection(hash, false);
        } else {
            this.showSection('home', false);
        }
    }

    showSection(sectionName, updateHistory = true) {
        // Validate section name
        if (!this.isValidSection(sectionName)) {
            console.warn(`Invalid section: ${sectionName}`);
            return;
        }

        // Check authentication requirements
        if (this.requiresAuth(sectionName) && !authManager.isAuthenticated()) {
            showToast('Please log in to access this section', 'warning');
            this.showSection('auth', updateHistory);
            return;
        }

        // Check admin requirements
        if (this.requiresAdmin(sectionName) && !authManager.isAdmin()) {
            showToast('Admin access required', 'error');
            this.showSection('home', updateHistory);
            return;
        }

        // Hide all sections
        document.querySelectorAll('.section').forEach(section => {
            section.classList.remove('active');
        });

        // Show target section
        const targetSection = document.getElementById(sectionName);
        if (targetSection) {
            targetSection.classList.add('active');
        }

        // Update navigation active state
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });

        const activeNavLink = document.querySelector(`[data-section="${sectionName}"]`);
        if (activeNavLink) {
            activeNavLink.classList.add('active');
        }

        // Update current section
        this.currentSection = sectionName;

        // Update URL and browser history
        if (updateHistory) {
            const url = sectionName === 'home' ? '/' : `#${sectionName}`;
            history.pushState({ section: sectionName }, '', url);
        }

        // Load section-specific data
        this.loadSectionData(sectionName);

        // Close mobile menu if open
        const navMenu = document.getElementById('nav-menu');
        const navToggle = document.getElementById('nav-toggle');
        if (navMenu && navToggle) {
            navMenu.classList.remove('active');
            navToggle.classList.remove('active');
        }
    }

    isValidSection(sectionName) {
        const validSections = ['home', 'auth', 'dashboard', 'leaderboard', 'scan', 'admin'];
        return validSections.includes(sectionName);
    }

    requiresAuth(sectionName) {
        const authSections = ['dashboard', 'scan', 'admin'];
        return authSections.includes(sectionName);
    }

    requiresAdmin(sectionName) {
        const adminSections = ['admin'];
        return adminSections.includes(sectionName);
    }

    async loadSectionData(sectionName) {
        try {
            switch (sectionName) {
                case 'dashboard':
                    if (window.dashboardManager) {
                        await window.dashboardManager.loadDashboard();
                    }
                    break;
                    
                case 'leaderboard':
                    if (window.leaderboardManager) {
                        await window.leaderboardManager.loadLeaderboard();
                    }
                    break;
                    
                case 'scan':
                    // Dispatch section changed event for scanner
                    const sectionChangedEvent = new CustomEvent('sectionChanged', {
                        detail: { section: sectionName }
                    });
                    document.dispatchEvent(sectionChangedEvent);
                    break;
                    
                case 'admin':
                    if (window.adminManager) {
                        await window.adminManager.loadAdminDashboard();
                    }
                    break;
                    
                default:
                    // No specific data loading required
                    break;
            }
        } catch (error) {
            console.error(`Error loading ${sectionName} data:`, error);
            showToast(`Failed to load ${sectionName} data`, 'error');
        }
    }

    initializeComponents() {
        // Initialize dashboard if user is logged in
        if (authManager.isAuthenticated()) {
            if (authManager.isStudent() && window.dashboardManager) {
                window.dashboardManager.init();
            }
            if (authManager.isAdmin() && window.adminManager) {
                window.adminManager.init();
            }
        }

        // Initialize leaderboard (public)
        if (window.leaderboardManager) {
            window.leaderboardManager.init();
        }

        // Initialize scanner if user is student
        if (authManager.isStudent() && window.scannerManager) {
            window.scannerManager.init();
        }

        // Set up keyboard shortcuts
        this.setupKeyboardShortcuts();

        // Set up periodic data refresh
        this.setupPeriodicRefresh();
    }

    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Only handle shortcuts when not typing in inputs
            if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
                return;
            }

            // Alt + key shortcuts
            if (e.altKey) {
                switch (e.key.toLowerCase()) {
                    case 'h':
                        e.preventDefault();
                        this.showSection('home');
                        break;
                    case 'd':
                        e.preventDefault();
                        if (authManager.isStudent()) {
                            this.showSection('dashboard');
                        }
                        break;
                    case 'l':
                        e.preventDefault();
                        this.showSection('leaderboard');
                        break;
                    case 's':
                        e.preventDefault();
                        if (authManager.isStudent()) {
                            this.showSection('scan');
                        }
                        break;
                    case 'a':
                        e.preventDefault();
                        if (authManager.isAdmin()) {
                            this.showSection('admin');
                        }
                        break;
                }
            }

            // Escape key to close modals
            if (e.key === 'Escape') {
                document.querySelectorAll('.modal.show').forEach(modal => {
                    modal.classList.remove('show');
                    document.body.style.overflow = '';
                });
            }
        });
    }

    setupPeriodicRefresh() {
        // Refresh data every 5 minutes for active sections
        setInterval(() => {
            if (document.visibilityState === 'visible') {
                this.refreshCurrentSection();
            }
        }, 5 * 60 * 1000); // 5 minutes

        // Refresh when page becomes visible
        document.addEventListener('visibilitychange', () => {
            if (document.visibilityState === 'visible') {
                setTimeout(() => this.refreshCurrentSection(), 1000);
            }
        });
    }

    async refreshCurrentSection() {
        try {
            switch (this.currentSection) {
                case 'dashboard':
                    if (window.dashboardManager && authManager.isAuthenticated()) {
                        await window.dashboardManager.refreshStats();
                    }
                    break;
                    
                case 'leaderboard':
                    if (window.leaderboardManager) {
                        await window.leaderboardManager.refreshLeaderboard();
                    }
                    break;
                    
                case 'admin':
                    if (window.adminManager && authManager.isAdmin()) {
                        await window.adminManager.refreshDashboard();
                    }
                    break;
            }
        } catch (error) {
            console.error('Error refreshing section data:', error);
        }
    }

    // Utility methods
    getCurrentSection() {
        return this.currentSection;
    }

    // App-wide error handler
    handleError(error, context = '') {
        console.error(`App Error${context ? ` (${context})` : ''}:`, error);
        
        let message = 'An unexpected error occurred';
        
        if (error.message) {
            message = error.message;
        } else if (typeof error === 'string') {
            message = error;
        }

        showToast(message, 'error');
    }
}

// Global app instance
const app = new WastePortalApp();

// Global function for section switching (used by other modules)
function showSection(sectionName) {
    app.showSection(sectionName);
}

// Global error handler
window.addEventListener('error', (e) => {
    app.handleError(e.error, 'Global');
});

window.addEventListener('unhandledrejection', (e) => {
    app.handleError(e.reason, 'Promise Rejection');
    e.preventDefault(); // Prevent default browser error handling
});

// Service Worker registration for offline support (future enhancement)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {
                console.log('SW registered: ', registration);
            })
            .catch(registrationError => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}

// Export for global access
window.wastePortalApp = app;
