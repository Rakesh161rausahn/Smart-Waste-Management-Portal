/**
 * Dashboard Manager for Smart Waste Management Portal
 * Handles student dashboard functionality and data display
 */

class DashboardManager {
    constructor() {
        this.refreshInterval = null;
        this.stats = {};
        this.recentActivity = [];
        this.achievements = [];
    }

    init() {
        if (!authManager.isStudent()) {
            return;
        }

        this.setupEventListeners();
        this.loadDashboard();
    }

    setupEventListeners() {
        // Auto-refresh toggle could go here
        // Dashboard-specific interactions
    }

    async loadDashboard() {
        try {
            await Promise.all([
                this.loadStats(),
                this.loadRecentActivity(),
                this.loadAchievements(),
                this.loadUserPosition()
            ]);

            this.renderDashboard();
        } catch (error) {
            console.error('Error loading dashboard:', error);
            showToast('Failed to load dashboard data', 'error');
        }
    }

    async loadStats() {
        try {
            const response = await api.getScanStats();
            this.stats = response;
        } catch (error) {
            console.error('Error loading stats:', error);
            this.stats = {
                total_scans: 0,
                total_points: 0,
                recent_scans_30_days: 0
            };
        }
    }

    async loadRecentActivity() {
        try {
            const response = await api.getRecentScans(5);
            this.recentActivity = response.recent_scans || [];
        } catch (error) {
            console.error('Error loading recent activity:', error);
            this.recentActivity = [];
        }
    }

    async loadAchievements() {
        try {
            const response = await api.getAchievements();
            this.achievements = response.achievements || [];
        } catch (error) {
            console.error('Error loading achievements:', error);
            this.achievements = [];
        }
    }

    async loadUserPosition() {
        try {
            const response = await api.getMyPosition();
            this.userPosition = response.position;
        } catch (error) {
            console.error('Error loading user position:', error);
            this.userPosition = null;
        }
    }

    renderDashboard() {
        this.renderStats();
        this.renderRecentActivity();
        this.renderAchievements();
    }

    renderStats() {
        // Update stat cards
        const totalScansEl = document.getElementById('total-scans');
        const totalPointsEl = document.getElementById('total-points');
        const recentScansEl = document.getElementById('recent-scans');
        const userRankEl = document.getElementById('user-rank');

        if (totalScansEl) {
            totalScansEl.textContent = this.stats.total_scans || 0;
        }

        if (totalPointsEl) {
            totalPointsEl.textContent = this.stats.total_points || 0;
        }

        if (recentScansEl) {
            recentScansEl.textContent = this.stats.recent_scans_30_days || 0;
        }

        if (userRankEl && this.userPosition) {
            userRankEl.textContent = `#${this.userPosition.rank}`;
        }
    }

    renderRecentActivity() {
        const activityList = document.getElementById('recent-activity');
        if (!activityList) return;

        if (this.recentActivity.length === 0) {
            activityList.innerHTML = `
                <div class="activity-item">
                    <div class="activity-icon">
                        <i class="fas fa-info-circle"></i>
                    </div>
                    <div class="activity-details">
                        <h4>No recent activity</h4>
                        <p>Start scanning dustbins to see your activity here!</p>
                    </div>
                </div>
            `;
            return;
        }

        activityList.innerHTML = this.recentActivity.map(scan => `
            <div class="activity-item">
                <div class="activity-icon">
                    <i class="fas fa-recycle"></i>
                </div>
                <div class="activity-details">
                    <h4>Waste Disposal</h4>
                    <p>${scan.dustbin_location} • ${formatRelativeTime(scan.timestamp)}</p>
                    <small>+${scan.points_awarded} points</small>
                </div>
            </div>
        `).join('');
    }

    renderAchievements() {
        const achievementsGrid = document.getElementById('achievements-grid');
        if (!achievementsGrid) return;

        if (this.achievements.length === 0) {
            achievementsGrid.innerHTML = `
                <div class="achievement-badge">
                    <div class="achievement-icon">🎯</div>
                    <div class="achievement-title">Start Your Journey</div>
                    <div class="achievement-description">Complete your first scan to unlock achievements!</div>
                </div>
            `;
            return;
        }

        achievementsGrid.innerHTML = this.achievements.map(achievement => `
            <div class="achievement-badge ${achievement.unlocked ? 'unlocked' : ''}">
                <div class="achievement-icon">${achievement.icon}</div>
                <div class="achievement-title">${achievement.title}</div>
                <div class="achievement-description">${achievement.description}</div>
            </div>
        `).join('');
    }

    async refreshStats() {
        try {
            await this.loadStats();
            this.renderStats();
        } catch (error) {
            console.error('Error refreshing stats:', error);
        }
    }

    async refreshDashboard() {
        await this.loadDashboard();
    }

    startAutoRefresh(intervalMs = 60000) {
        this.stopAutoRefresh();
        this.refreshInterval = setInterval(() => {
            this.refreshStats();
        }, intervalMs);
    }

    stopAutoRefresh() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
            this.refreshInterval = null;
        }
    }
}

// Global dashboard manager instance
window.dashboardManager = new DashboardManager();
