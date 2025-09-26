// Frontend JavaScript avanzado con múltiples fuentes

class FinanceApp {
    constructor() {
        this.charts = {};
        this.currentData = {};
        this.availableSources = {};
        
        this.initializeApp();
    }
    
    async initializeApp() {
        this.initializeDates();
        await this.loadAvailableSources();
        this.setupEventListeners();
        this.updateStatus('idle', 'Aplicación lista');
    }
    
    initializeDates() {
        const today = new Date();
        const monthAgo = new Date();
        monthAgo.setMonth(monthAgo.getMonth() - 1);
        
        document.getElementById('endDate').value = today.toISOString().split('T')[0];
        document.getElementById('startDate').value = monthAgo.toISOString().split('T')[0];
    }
    
    async loadAvailableSources() {
        try {
            const response = await fetch('/api/sources');
            const result = await response.json();
            
            if (result.success) {
                this.availableSources = result.sources;
                this.populateSourceSelector();
            }
        } catch (error) {
            console.error('Error cargando fuentes:', error);
        }
    }
    
    populateSourceSelector() {
        const sourceSelect = document.getElementById('sourceSelect');
        if (!sourceSelect) return;
        
        // Limpiar opciones existentes
        sourceSelect.innerHTML = '<option value="compare">Comparar Todas</option>';
        
        // Agregar cada fuente
        Object.entries(this.availableSources).forEach(([key, source]) => {
            const option = document.createElement('option');
            option.value = key;
            option.textContent = `${source.name} ${source.requires_api_key ? '(API Key)' : '(Gratis)'}`;
            sourceSelect.appendChild(option);
        });
    }
    
    setupEventListeners() {
        // Botón principal
        const fetchButton = document.getElementById('fetchButton');
        if (fetchButton) {
            fetchButton.addEventListener('click', () => this.fetchData());
        }
        
        // Selector de símbolo
        const symbolInput = document.getElementById('symbolInput');
        if (symbolInput) {
            symbolInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.fetchData();
                }
            });
        }
    }
    
    updateStatus(type, message) {
        const statusElement = document.getElementById('status');
        if (!statusElement) return;
        
        statusElement.className = `status ${type}`;
        statusElement.textContent = message;
    }
    
    async fetchData() {
        const symbol = document.getElementById('symbolInput')?.value?.toUpperCase() || 'INTC';
        const startDate = document.getElementById('startDate')?.value;
        const endDate = document.getElementById('endDate')?.value;
        const source = document.getElementById('sourceSelect')?.value || 'yfinance';
        const chartType = document.getElementById('chartType')?.value || 'line';
        
        if (!startDate || !endDate) {
            this.updateStatus('error', 'Por favor selecciona las fechas');
            return;
        }
        
        // Limpiar gráficos anteriores
        this.clearCharts();
        
        if (source === 'compare') {
            await this.compareAllSources(symbol, startDate, endDate);
        } else {
            await this.fetchSingleSource(symbol, startDate, endDate, source, chartType);
        }
    }
    
    async fetchSingleSource(symbol, startDate, endDate, source, chartType) {
        this.updateStatus('loading', `Obteniendo datos de ${symbol} desde ${this.availableSources[source]?.name || source}...`);
        
        try {
            const apiKey = this.getApiKeyForSource(source);
            let url = `/api/stock/${symbol}?start_date=${startDate}&end_date=${endDate}&source=${source}`;
            
            if (apiKey) {
                url += `&api_key=${apiKey}`;
            }
            
            const response = await fetch(url);
            const result = await response.json();
            
            if (result.success) {
                this.updateStatus('success', `✅ ${result.message} (${result.source})`);
                this.currentData[source] = result.data;
                this.displayCharts(chartType, {[source]: result.data});
                this.displaySummary({[source]: result});
            } else {
                this.updateStatus('error', `❌ Error: ${result.message}`);
            }
            
        } catch (error) {
            this.updateStatus('error', `❌ Error de conexión: ${error.message}`);
        }
    }
    
    async compareAllSources(symbol, startDate, endDate) {
        this.updateStatus('loading', `Comparando todas las fuentes para ${symbol}...`);
        
        try {
            // Recopilar API keys
            const apiKeys = {};
            Object.keys(this.availableSources).forEach(source => {
                const key = this.getApiKeyForSource(source);
                if (key) {
                    apiKeys[`${source}_key`] = key;
                }
            });
            
            // Construir URL con API keys
            let url = `/api/compare/${symbol}?start_date=${startDate}&end_date=${endDate}`;
            Object.entries(apiKeys).forEach(([key, value]) => {
                url += `&${key}=${value}`;
            });
            
            const response = await fetch(url);
            const result = await response.json();
            
            if (result.success) {
                this.updateStatus('success', 
                    `✅ Comparación completada: ${result.summary.successful} exitosas, ${result.summary.failed} fallaron`
                );
                
                // Procesar datos para gráficos
                const chartData = {};
                Object.entries(result.results).forEach(([source, data]) => {
                    if (data.success) {
                        chartData[source] = data.data;
                    }
                });
                
                this.currentData = chartData;
                this.displayCharts('comparison', chartData);
                this.displayComparison(result);
            } else {
                this.updateStatus('error', `❌ Error: ${result.message}`);
            }
            
        } catch (error) {
            this.updateStatus('error', `❌ Error de conexión: ${error.message}`);
        }
    }
    
    getApiKeyForSource(source) {
        // Obtener API key desde inputs o configuración
        const input = document.getElementById(`${source}ApiKey`);
        return input ? input.value : null;
    }
    
    displayCharts(type, data) {
        const container = document.getElementById('chartsContainer');
        if (!container) return;
        
        container.innerHTML = '';
        
        if (type === 'comparison') {
            this.createComparisonChart(data);
        } else if (type === 'line') {
            Object.entries(data).forEach(([source, sourceData]) => {
                this.createLineChart(source, sourceData);
            });
        } else if (type === 'candle') {
            Object.entries(data).forEach(([source, sourceData]) => {
                this.createCandleChart(source, sourceData);
            });
        } else if (type === 'both') {
            Object.entries(data).forEach(([source, sourceData]) => {
                this.createLineChart(source, sourceData);
                this.createCandleChart(source, sourceData);
            });
        }
    }
    
    createComparisonChart(data) {
        const container = document.getElementById('chartsContainer');
        const chartCard = document.createElement('div');
        chartCard.className = 'chart-card';
        chartCard.innerHTML = `
            <h3>🔄 Comparación de Fuentes</h3>
            <div class="chart-container">
                <canvas id="comparisonChart"></canvas>
            </div>
        `;
        container.appendChild(chartCard);
        
        const ctx = document.getElementById('comparisonChart').getContext('2d');
        
        // Colores para cada fuente
        const colors = {
            'yfinance': '#3498db',
            'Alpha Vantage': '#e74c3c',
            'pandas_datareader': '#2ecc71',
            'Financial Modeling Prep': '#f39c12'
        };
        
        // Crear datasets
        const datasets = Object.entries(data).map(([source, sourceData]) => ({
            label: source,
            data: sourceData.map(d => ({x: d.date, y: d.close})),
            borderColor: colors[source] || '#' + Math.floor(Math.random()*16777215).toString(16),
            backgroundColor: 'transparent',
            borderWidth: 2
        }));
        
        this.charts['comparison'] = new Chart(ctx, {
            type: 'line',
            data: { datasets },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                scales: {
                    x: { type: 'time', time: { unit: 'day' } },
                    y: { beginAtZero: false, title: { display: true, text: 'Precio (USD)' } }
                },
                plugins: {
                    legend: { display: true, position: 'top' },
                    tooltip: {
                        callbacks: {
                            label: (context) => `${context.dataset.label}: $${context.parsed.y.toFixed(2)}`
                        }
                    }
                }
            }
        });
    }
    
    createLineChart(source, data) {
        const container = document.getElementById('chartsContainer');
        const chartCard = document.createElement('div');
        chartCard.className = 'chart-card';
        chartCard.innerHTML = `
            <h3>📈 ${source} - Líneas</h3>
            <div class="chart-container">
                <canvas id="line-chart-${source.replace(/\s/g, '')}"></canvas>
            </div>
        `;
        container.appendChild(chartCard);
        
        const ctx = document.getElementById(`line-chart-${source.replace(/\s/g, '')}`).getContext('2d');
        
        const chartId = `line-${source.replace(/\s/g, '')}`;
        this.charts[chartId] = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.map(d => d.date),
                datasets: [{
                    label: `${source} - Precio de Cierre`,
                    data: data.map(d => d.close),
                    borderColor: this.getColorForSource(source),
                    backgroundColor: this.getColorForSource(source) + '20',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { 
                        beginAtZero: false,
                        title: { display: true, text: 'Precio (USD)' }
                    },
                    x: {
                        title: { display: true, text: 'Fecha' }
                    }
                },
                plugins: {
                    tooltip: {
                        callbacks: {
                            label: (context) => `Precio: $${context.parsed.y.toFixed(2)}`
                        }
                    }
                }
            }
        });
    }
    
    createCandleChart(source, data) {
        const container = document.getElementById('chartsContainer');
        const chartCard = document.createElement('div');
        chartCard.className = 'chart-card';
        chartCard.innerHTML = `
            <h3>🕯️ ${source} - Velas Japonesas</h3>
            <div class="chart-container">
                <canvas id="candle-chart-${source.replace(/\s/g, '')}"></canvas>
            </div>
        `;
        container.appendChild(chartCard);
        
        const ctx = document.getElementById(`candle-chart-${source.replace(/\s/g, '')}`).getContext('2d');
        
        // Crear datos de velas
        const candleData = data.map(d => ({
            x: d.date,
            o: d.open,
            h: d.high,
            l: d.low,
            c: d.close
        }));
        
        const chartId = `candle-${source.replace(/\s/g, '')}`;
        this.charts[chartId] = new Chart(ctx, {
            type: 'bar',
            data: {
                datasets: [{
                    label: `${source} OHLC`,
                    data: candleData.map(candle => ({
                        x: candle.x,
                        y: [candle.l, candle.o, candle.c, candle.h]
                    })),
                    backgroundColor: candleData.map(candle => 
                        candle.c >= candle.o ? 'rgba(34, 197, 94, 0.8)' : 'rgba(239, 68, 68, 0.8)'
                    ),
                    borderColor: candleData.map(candle => 
                        candle.c >= candle.o ? '#22c55e' : '#ef4444'
                    ),
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: false,
                        title: { display: true, text: 'Precio (USD)' }
                    }
                },
                plugins: {
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const candle = candleData[context.dataIndex];
                                return [
                                    `Apertura: $${candle.o.toFixed(2)}`,
                                    `Máximo: $${candle.h.toFixed(2)}`,
                                    `Mínimo: $${candle.l.toFixed(2)}`,
                                    `Cierre: $${candle.c.toFixed(2)}`
                                ];
                            }
                        }
                    }
                }
            }
        });
    }
    
    displaySummary(results) {
        const summaryContainer = document.getElementById('summaryContainer');
        if (!summaryContainer) return;
        
        summaryContainer.innerHTML = '';
        
        Object.entries(results).forEach(([source, result]) => {
            if (result.success && result.data.length > 0) {
                const data = result.data;
                const latest = data[data.length - 1];
                const first = data[0];
                const change = ((latest.close - first.close) / first.close * 100).toFixed(2);
                
                const summaryCard = document.createElement('div');
                summaryCard.className = 'summary-card';
                summaryCard.innerHTML = `
                    <h4>${source}</h4>
                    <div class="metrics">
                        <div class="metric">
                            <span>Precio Actual:</span>
                            <span class="value">$${latest.close.toFixed(2)}</span>
                        </div>
                        <div class="metric">
                            <span>Cambio:</span>
                            <span class="value ${change >= 0 ? 'positive' : 'negative'}">
                                ${change >= 0 ? '+' : ''}${change}%
                            </span>
                        </div>
                        <div class="metric">
                            <span>Registros:</span>
                            <span class="value">${data.length}</span>
                        </div>
                    </div>
                `;
                summaryContainer.appendChild(summaryCard);
            }
        });
    }
    
    displayComparison(result) {
        // Mostrar análisis de comparación detallado
        const summaryContainer = document.getElementById('summaryContainer');
        if (!summaryContainer) return;
        
        summaryContainer.innerHTML = '<h2>📊 Comparación de Fuentes</h2>';
        
        Object.entries(result.results).forEach(([source, data]) => {
            const comparisonCard = document.createElement('div');
            comparisonCard.className = 'summary-card';
            
            if (data.success) {
                const latest = data.data[data.data.length - 1];
                comparisonCard.innerHTML = `
                    <h4>${source} ✅</h4>
                    <div class="metrics">
                        <div class="metric">
                            <span>Precio Final:</span>
                            <span class="value">$${latest.close.toFixed(2)}</span>
                        </div>
                        <div class="metric">
                            <span>Registros:</span>
                            <span class="value">${data.data.length}</span>
                        </div>
                    </div>
                `;
            } else {
                comparisonCard.innerHTML = `
                    <h4>${source} ❌</h4>
                    <div class="metrics">
                        <div class="metric">
                            <span>Error:</span>
                            <span class="value negative">${data.message}</span>
                        </div>
                    </div>
                `;
            }
            
            summaryContainer.appendChild(comparisonCard);
        });
    }
    
    clearCharts() {
        Object.values(this.charts).forEach(chart => chart.destroy());
        this.charts = {};
        
        const container = document.getElementById('chartsContainer');
        if (container) container.innerHTML = '';
    }
    
    getColorForSource(source) {
        const colors = {
            'yfinance': '#3498db',
            'Alpha Vantage': '#e74c3c',
            'pandas_datareader': '#2ecc71',
            'Financial Modeling Prep': '#f39c12'
        };
        return colors[source] || '#' + Math.floor(Math.random()*16777215).toString(16);
    }
}

// Inicializar aplicación cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    window.financeApp = new FinanceApp();
});