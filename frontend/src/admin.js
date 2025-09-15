/**
 * Admin Manager for Smart Waste Management Portal
 * Handles admin dashboard functionality and management features
 */

class AdminManager {
    constructor() {
        this.currentTab = 'overview';
        this.dashboardData = {};
        this.students = [];
        this.dustbins = [];
        this.scans = [];
    }

    init() {
        if (!authManager.isAdmin()) {
            return;
        }

        this.setupEventListeners();
        this.loadAdminDashboard();
    }

    setupEventListeners() {
        // Tab switching
        document.querySelectorAll('.admin-tab').forEach(tab => {
            tab.addEventListener('click', () => {
                const tabName = tab.dataset.tab;
                this.switchTab(tabName);
            });
        });

        // Export buttons
        const exportScansBtn = document.getElementById('export-scans-btn');
        const exportLeaderboardBtn = document.getElementById('export-leaderboard-btn');

        if (exportScansBtn) {
            exportScansBtn.addEventListener('click', () => this.exportScans());
        }

        if (exportLeaderboardBtn) {
            exportLeaderboardBtn.addEventListener('click', () => this.exportLeaderboard());
        }

        // Create dustbin button
        const createDustbinBtn = document.getElementById('create-dustbin-btn');
        if (createDustbinBtn) {
            createDustbinBtn.addEventListener('click', () => this.showCreateDustbinModal());
        }

        // Create admin button
        const createAdminBtn = document.getElementById('create-admin-btn');
        if (createAdminBtn) {
            createAdminBtn.addEventListener('click', () => this.showCreateAdminModal());
        }

        // Modal forms
        this.setupModalForms();
    }

    setupModalForms() {
        // Create dustbin form
        const createDustbinForm = document.getElementById('create-dustbin-form');
        if (createDustbinForm) {
            createDustbinForm.addEventListener('submit', (e) => this.handleCreateDustbin(e));
        }

        // Create admin form
        const createAdminForm = document.getElementById('create-admin-form');
        if (createAdminForm) {
            createAdminForm.addEventListener('submit', (e) => this.handleCreateAdmin(e));
        }
    }

    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.admin-tab').forEach(tab => {
            tab.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // Update tab content
        document.querySelectorAll('.admin-tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(`${tabName}-tab`).classList.add('active');

        this.currentTab = tabName;

        // Load tab-specific data
        this.loadTabData(tabName);
    }

    async loadAdminDashboard() {
        try {
            await this.loadDashboardData();
            this.renderDashboard();
            this.loadTabData(this.currentTab);
        } catch (error) {
            console.error('Error loading admin dashboard:', error);
            showToast('Failed to load admin dashboard', 'error');
        }
    }

    async loadDashboardData() {
        try {
            const response = await api.getAdminDashboard();
            this.dashboardData = response;
        } catch (error) {
            console.error('Error loading dashboard data:', error);
            this.dashboardData = {
                user_stats: { total_students: 0, active_students: 0 },
                dustbin_stats: { total_dustbins: 0, active_dustbins: 0 },
                scan_stats: { total_scans: 0, scans_24h: 0 }
            };
        }
    }

    async loadTabData(tabName) {
        switch (tabName) {
            case 'students':
                await this.loadStudents();
                break;
            case 'dustbins':
                await this.loadDustbins();
                break;
            case 'scans':
                await this.loadScans();
                break;
            case 'overview':
            default:
                // Overview data is already loaded
                break;
        }
    }

    renderDashboard() {
        this.renderOverviewStats();
        this.renderTopPerformers();
        this.renderRecentActivity();
    }

    renderOverviewStats() {
        const statsContainer = document.getElementById('admin-stats-grid');
        if (!statsContainer) return;

        const stats = this.dashboardData;
        statsContainer.innerHTML = `
            <div class="stat-card">
                <div class="stat-icon">
                    <i class="fas fa-users"></i>
                </div>
                <div class="stat-content">
                    <h3>${stats.user_stats?.total_students || 0}</h3>
                    <p>Total Students</p>
                    <small>${stats.user_stats?.active_students || 0} active</small>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">
                    <i class="fas fa-trash"></i>
                </div>
                <div class="stat-content">
                    <h3>${stats.dustbin_stats?.total_dustbins || 0}</h3>
                    <p>Total Dustbins</p>
                    <small>${stats.dustbin_stats?.active_dustbins || 0} active</small>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">
                    <i class="fas fa-recycle"></i>
                </div>
                <div class="stat-content">
                    <h3>${stats.scan_stats?.total_scans || 0}</h3>
                    <p>Total Scans</p>
                    <small>${stats.scan_stats?.scans_24h || 0} today</small>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">
                    <i class="fas fa-chart-line"></i>
                </div>
                <div class="stat-content">
                    <h3>${((stats.user_stats?.active_students || 0) / Math.max(stats.user_stats?.total_students || 1, 1) * 100).toFixed(1)}%</h3>
                    <p>Engagement Rate</p>
                    <small>Active users</small>
                </div>
            </div>
        `;
    }

    renderTopPerformers() {
        const container = document.getElementById('top-performers');
        if (!container) return;

        const performers = this.dashboardData.top_performers || [];
        
        if (performers.length === 0) {
            container.innerHTML = '<p>No performance data available</p>';
            return;
        }

        container.innerHTML = performers.map((performer, index) => `
            <div class="performer-item">
                <div class="performer-rank">#${index + 1}</div>
                <div class="performer-details">
                    <h4>${performer.name}</h4>
                    <p>${performer.scan_count} scans • ${performer.total_points} points</p>
                </div>
            </div>
        `).join('');
    }

    renderRecentActivity() {
        // This would show recent system activity
        const container = document.getElementById('recent-admin-activity');
        if (!container) return;

        // For now, show a placeholder
        container.innerHTML = `
            <div class="activity-item">
                <div class="activity-icon">
                    <i class="fas fa-info-circle"></i>
                </div>
                <div class="activity-details">
                    <h4>System Active</h4>
                    <p>Smart Waste Portal is running normally</p>
                </div>
            </div>
        `;
    }

    async loadStudents() {
        try {
            const response = await api.getStudents({ page: 1, per_page: 50 });
            this.students = response.students || [];
            this.renderStudentsTable();
        } catch (error) {
            console.error('Error loading students:', error);
            showToast('Failed to load students', 'error');
        }
    }

    renderStudentsTable() {
        const tableBody = document.getElementById('students-table-body');
        if (!tableBody) return;

        if (this.students.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="6" style="text-align: center; padding: 2rem;">
                        No students found
                    </td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = this.students.map(student => `
            <tr>
                <td>${student.name}</td>
                <td>${student.email}</td>
                <td>${student.scan_count || 0}</td>
                <td>${student.total_points || 0}</td>
                <td><span class="status-badge ${student.is_verified ? 'verified' : 'unverified'}">${student.is_verified ? 'Verified' : 'Unverified'}</span></td>
                <td><span class="status-badge ${student.is_active ? 'active' : 'inactive'}">${student.is_active ? 'Active' : 'Inactive'}</span></td>
            </tr>
        `).join('');
    }

    async loadDustbins() {
        try {
            const response = await api.getDustbins();
            this.dustbins = response.dustbins || [];
            this.renderDustbinsTable();
        } catch (error) {
            console.error('Error loading dustbins:', error);
            showToast('Failed to load dustbins', 'error');
        }
    }

    renderDustbinsTable() {
        const tableBody = document.getElementById('dustbins-table-body');
        if (!tableBody) return;

        if (this.dustbins.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="5" style="text-align: center; padding: 2rem;">
                        No dustbins found
                    </td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = this.dustbins.map(dustbin => `
            <tr>
                <td>${dustbin.location}</td>
                <td><span class="status-badge">${dustbin.dustbin_type}</span></td>
                <td>${dustbin.scan_count || 0}</td>
                <td><span class="status-badge ${dustbin.is_active ? 'active' : 'inactive'}">${dustbin.is_active ? 'Active' : 'Inactive'}</span></td>
                <td>
                    <button class="btn btn-secondary btn-sm" onclick="adminManager.regenerateQR('${dustbin.id}')">
                        Regenerate QR
                    </button>
                </td>
            </tr>
        `).join('');
    }

    async loadScans() {
        try {
            const response = await api.getScans({ limit: 50 });
            this.scans = response.scans || [];
            this.renderScansTable();
        } catch (error) {
            console.error('Error loading scans:', error);
            showToast('Failed to load scans', 'error');
        }
    }

    renderScansTable() {
        const tableBody = document.getElementById('scans-table-body');
        if (!tableBody) return;

        if (this.scans.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="5" style="text-align: center; padding: 2rem;">
                        No scans found
                    </td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = this.scans.map(scan => `
            <tr>
                <td>${formatDate(scan.timestamp)}</td>
                <td>${scan.student_name || 'Unknown'}</td>
                <td>${scan.dustbin_location || 'Unknown'}</td>
                <td>${scan.points_awarded || 0}</td>
                <td><span class="status-badge ${scan.is_verified ? 'verified' : 'unverified'}">${scan.is_verified ? 'Verified' : 'Pending'}</span></td>
            </tr>
        `).join('');
    }

    // Modal handlers
    showCreateDustbinModal() {
        showModal('create-dustbin-modal');
    }

    showCreateAdminModal() {
        showModal('create-admin-modal');
    }

    async handleCreateDustbin(e) {
        e.preventDefault();

        const formData = new FormData(e.target);
        const dustbinData = {
            location: formData.get('location').trim(),
            description: formData.get('description').trim(),
            dustbin_type: formData.get('dustbin_type'),
            capacity: formData.get('capacity') ? parseInt(formData.get('capacity')) : null
        };

        try {
            await api.createDustbin(dustbinData);
            hideModal('create-dustbin-modal');
            showToast('Dustbin created successfully', 'success');
            
            // Refresh dustbins if on dustbins tab
            if (this.currentTab === 'dustbins') {
                await this.loadDustbins();
            }
            
            // Reset form
            e.target.reset();
        } catch (error) {
            showToast(error.message, 'error');
        }
    }

    async handleCreateAdmin(e) {
        e.preventDefault();

        const formData = new FormData(e.target);
        const adminData = {
            name: formData.get('name').trim(),
            email: formData.get('email').trim(),
            password: formData.get('password'),
            role: formData.get('role')
        };

        try {
            await api.createAdmin(adminData);
            hideModal('create-admin-modal');
            showToast('Admin created successfully', 'success');
            
            // Reset form
            e.target.reset();
        } catch (error) {
            showToast(error.message, 'error');
        }
    }

    async regenerateQR(dustbinId) {
        try {
            await api.regenerateQR(dustbinId);
            showToast('QR code regenerated successfully', 'success');
        } catch (error) {
            showToast(error.message, 'error');
        }
    }

    async exportScans() {
        try {
            const blob = await api.exportScans();
            const filename = `waste_scans_export_${new Date().toISOString().split('T')[0]}.csv`;
            downloadFile(blob, filename);
            showToast('Scans exported successfully', 'success');
        } catch (error) {
            showToast('Failed to export scans', 'error');
        }
    }

    async exportLeaderboard() {
        try {
            const blob = await api.exportLeaderboard('month');
            const filename = `leaderboard_export_${new Date().toISOString().split('T')[0]}.csv`;
            downloadFile(blob, filename);
            showToast('Leaderboard exported successfully', 'success');
        } catch (error) {
            showToast('Failed to export leaderboard', 'error');
        }
    }

    async refreshDashboard() {
        await this.loadAdminDashboard();
    }

    getCurrentTab() {
        return this.currentTab;
    }

    getDashboardData() {
        return this.dashboardData;
    }
}

// Global admin manager instance
window.adminManager = new AdminManager();
