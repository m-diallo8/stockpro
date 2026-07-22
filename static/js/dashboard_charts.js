/**
 * STOCKPRO - Graphiques du tableau de bord
 * Utilise Chart.js pour les graphiques interactifs
 */

class DashboardCharts {
    constructor() {
        this.charts = {};
    }

    /**
     * Initialiser tous les graphiques
     */
    init() {
        this.initSalesChart();
        this.initStockChart();
        this.initRevenueChart();
    }

    /**
     * Graphique des ventes
     */
    initSalesChart() {
        const canvas = document.getElementById('salesChart');
        if (!canvas) return;

        this.charts.sales = new Chart(canvas, {
            type: 'bar',
            data: {
                labels: [],
                datasets: [{
                    label: 'Ventes (FCFA)',
                    data: [],
                    backgroundColor: 'rgba(37, 99, 235, 0.7)',
                    borderColor: 'rgba(37, 99, 235, 1)',
                    borderWidth: 1,
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => formatCurrency(ctx.raw)
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: (value) => formatCurrency(value)
                        }
                    }
                }
            }
        });
    }

    /**
     * Graphique du stock par catégorie
     */
    initStockChart() {
        const canvas = document.getElementById('stockChart');
        if (!canvas) return;

        this.charts.stock = new Chart(canvas, {
            type: 'doughnut',
            data: {
                labels: [],
                datasets: [{
                    data: [],
                    backgroundColor: [
                        '#2563eb', '#10b981', '#f59e0b', '#ef4444',
                        '#8b5cf6', '#06b6d4', '#ec4899', '#84cc16'
                    ],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { padding: 15, usePointStyle: true }
                    }
                }
            }
        });
    }

    /**
     * Graphique d'évolution du chiffre d'affaires
     */
    initRevenueChart() {
        const canvas = document.getElementById('revenueChart');
        if (!canvas) return;

        this.charts.revenue = new Chart(canvas, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Chiffre d\'affaires',
                    data: [],
                    borderColor: 'rgba(37, 99, 235, 1)',
                    backgroundColor: 'rgba(37, 99, 235, 0.1)',
                    fill: true,
                    tension: 0.4,
                    pointRadius: 4,
                    pointBackgroundColor: 'rgba(37, 99, 235, 1)'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => formatCurrency(ctx.raw)
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: (value) => formatCurrency(value)
                        }
                    }
                }
            }
        });
    }

    /**
     * Mettre à jour les données d'un graphique
     */
    updateChart(chartName, labels, data) {
        const chart = this.charts[chartName];
        if (chart) {
            chart.data.labels = labels;
            chart.data.datasets[0].data = data;
            chart.update();
        }
    }

    /**
     * Charger les données depuis l'API
     */
    async loadSalesData() {
        try {
            const response = await fetch('/api/v1/sales/summary/');
            const data = await response.json();
            
            if (data.daily_sales) {
                const labels = data.daily_sales.map(d => d.date);
                const values = data.daily_sales.map(d => d.total);
                this.updateChart('sales', labels, values);
            }
        } catch (error) {
            console.error('Erreur chargement données ventes:', error);
        }
    }

    destroy() {
        Object.values(this.charts).forEach(chart => chart.destroy());
        this.charts = {};
    }
}

window.DashboardCharts = DashboardCharts;