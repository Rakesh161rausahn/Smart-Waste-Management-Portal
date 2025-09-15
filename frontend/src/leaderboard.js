/**
 * Leaderboard Manager for Smart Waste Management Portal
 * Handles leaderboard display and filtering
 */

class LeaderboardManager {
    constructor() {
        this.currentPeriod = 'month';
        this.leaderboardData = [];
        this.stats = {};
    }

    init() {
        this.setupEventListeners();
        this.loadLeaderboard();
    }

    setupEventListeners() {
        const periodFilter = document.getElementById('period-filter');
        if (periodFilter) {
            periodFilter.addEventListener('change', (e) => {
                this.currentPeriod = e.target.value;
                this.loadLeaderboard();
            });
        }
    }

    async loadLeaderboard() {
        try {
            await Promise.all([
                this.loadLeaderboardData(),
                this.loadLeaderboardStats()
            ]);

            this.renderLeaderboard();
        } catch (error) {
            console.error('Error loading leaderboard:', error);
            showToast('Failed to load leaderboard data', 'error');
        }
    }

    async loadLeaderboardData() {
        try {
            const response = await api.getLeaderboard(this.currentPeriod, 50);
            this.leaderboardData = response.leaderboard || [];
        } catch (error) {
            console.error('Error loading leaderboard data:', error);
            this.leaderboardData = [];
        }
    }

    async loadLeaderboardStats() {
        try {
            const response = await api.getLeaderboardStats(this.currentPeriod);
            this.stats = response;
        } catch (error) {
            console.error('Error loading leaderboard stats:', error);
            this.stats = {
                total_scans: 0,
                active_students: 0,
                total_points: 0
            };
        }
    }

    renderLeaderboard() {
        this.renderStats();
        this.renderTable();
    }

    renderStats() {
        const statsContainer = document.getElementById('leaderboard-stats');
        if (!statsContainer) return;

        statsContainer.innerHTML = `
            <div class="stat-card">
                <div class="stat-icon">
                    <i class="fas fa-users"></i>
                </div>
                <div class="stat-content">
                    <h3>${this.stats.active_students || 0}</h3>
                    <p>Active Participants</p>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">
                    <i class="fas fa-recycle"></i>
                </div>
                <div class="stat-content">
                    <h3>${this.stats.total_scans || 0}</h3>
                    <p>Total Scans</p>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">
                    <i class="fas fa-star"></i>
                </div>
                <div class="stat-content">
                    <h3>${this.stats.total_points || 0}</h3>
                    <p>Points Awarded</p>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">
                    <i class="fas fa-weight-hanging"></i>
                </div>
                <div class="stat-content">
                    <h3>${(this.stats.total_weight || 0).toFixed(1)} kg</h3>
                    <p>Total Weight</p>
                </div>
            </div>
        `;
    }

    renderTable() {
        const tableBody = document.getElementById('leaderboard-body');
        if (!tableBody) return;

        if (this.leaderboardData.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="5" style="text-align: center; padding: 2rem;">
                        <i class="fas fa-trophy" style="font-size: 3rem; color: #ddd; margin-bottom: 1rem;"></i>
                        <p>No data available for this period</p>
                    </td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = this.leaderboardData.map(entry => {
            const rankBadge = this.getRankBadge(entry.rank);
            const isCurrentUser = authManager.isStudent() && 
                                  authManager.getCurrentUser()?.id === entry.student_id;

            return `
                <tr ${isCurrentUser ? 'style="background-color: #f0f8ff; font-weight: 600;"' : ''}>
                    <td>${rankBadge}</td>
                    <td>
                        ${entry.name}
                        ${isCurrentUser ? '<span style="color: #007bff; margin-left: 0.5rem;">(You)</span>' : ''}
                    </td>
                    <td>${entry.scan_count}</td>
                    <td>${entry.total_points}</td>
                    <td>${entry.total_weight.toFixed(1)}</td>
                </tr>
            `;
        }).join('');
    }

    getRankBadge(rank) {
        if (rank === 1) {
            return '<span class="rank-badge gold">🥇 1st</span>';
        } else if (rank === 2) {
            return '<span class="rank-badge silver">🥈 2nd</span>';
        } else if (rank === 3) {
            return '<span class="rank-badge bronze">🥉 3rd</span>';
        } else {
            return `<span class="rank-badge">#${rank}</span>`;
        }
    }

    async refreshLeaderboard() {
        await this.loadLeaderboard();
    }

    getCurrentPeriod() {
        return this.currentPeriod;
    }

    getLeaderboardData() {
        return this.leaderboardData;
    }

    getStats() {
        return this.stats;
    }
}

// Global leaderboard manager instance
window.leaderboardManager = new LeaderboardManager();
