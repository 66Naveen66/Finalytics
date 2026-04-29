/* ═══════════════════════════════════════════════════════════
   FINALYTICS — Chart Rendering Module
   Uses Chart.js for all data visualizations
   ═══════════════════════════════════════════════════════════ */

const Charts = {
  instances: {},

  // ── Destroy existing chart to prevent canvas reuse errors ─
  destroy(id) {
    if (this.instances[id]) {
      this.instances[id].destroy();
      delete this.instances[id];
    }
  },

  // ── Base chart config with dark theme ──────────────────
  darkTheme() {
    return {
      color: '#94a3b8',
      borderColor: 'rgba(255,255,255,0.06)',
      backgroundColor: 'rgba(0,0,0,0)',
      plugins: {
        legend: { labels: { color: '#94a3b8', font: { family: 'Inter', size: 11 }, padding: 16, usePointStyle: true, pointStyleWidth: 8 } },
        tooltip: {
          backgroundColor: 'rgba(17, 24, 39, 0.95)', titleColor: '#f1f5f9', bodyColor: '#94a3b8',
          borderColor: 'rgba(255,255,255,0.1)', borderWidth: 1, padding: 12,
          titleFont: { family: 'Inter', weight: '600' }, bodyFont: { family: 'Inter', size: 12 },
          cornerRadius: 8, displayColors: true, boxPadding: 4
        }
      },
      scales: {
        x: { ticks: { color: '#64748b', font: { family: 'Inter', size: 10 } }, grid: { color: 'rgba(255,255,255,0.03)' }, border: { color: 'rgba(255,255,255,0.06)' } },
        y: { ticks: { color: '#64748b', font: { family: 'Inter', size: 10 } }, grid: { color: 'rgba(255,255,255,0.03)' }, border: { color: 'rgba(255,255,255,0.06)' } }
      }
    };
  },

  // ── Candlestick Chart (Plotly) ──────────
  renderCandlestick(divId, stockData, bank) {
    if (this.instances[divId] === 'plotly') {
      try { Plotly.purge(divId); } catch(e) {}
    } else {
      this.destroy(divId);
    }
    
    const container = document.getElementById(divId);
    if (!container) return;

    const sma20 = DATA.computeSMA(stockData, 20);
    const sma50 = DATA.computeSMA(stockData, 50);
    const bollinger = DATA.computeBollinger(stockData, 20);

    const dates = stockData.map(d => d.date);
    const open = stockData.map(d => d.open);
    const high = stockData.map(d => d.high);
    const low = stockData.map(d => d.low);
    const close = stockData.map(d => d.close);

    const traceCandle = {
      x: dates, close: close, decreasing: {line: {color: '#ef4444'}},
      high: high, increasing: {line: {color: '#22c55e'}},
      line: {color: 'rgba(31,119,180,1)'}, low: low, open: open,
      type: 'candlestick', xaxis: 'x', yaxis: 'y', name: 'Price'
    };

    const traceSMA20 = {
      x: dates, y: sma20, type: 'scatter', mode: 'lines',
      line: {color: '#667eea', width: 1.5}, name: 'SMA 20'
    };

    const traceSMA50 = {
      x: dates, y: sma50, type: 'scatter', mode: 'lines',
      line: {color: '#f59e0b', width: 1.5}, name: 'SMA 50'
    };

    const traceBBUpper = {
      x: dates, y: bollinger.upper, type: 'scatter', mode: 'lines',
      line: {color: 'rgba(150,150,150,0.3)', width: 1, dash: 'dot'}, name: 'BB Upper'
    };

    const traceBBLower = {
      x: dates, y: bollinger.lower, type: 'scatter', mode: 'lines',
      line: {color: 'rgba(150,150,150,0.3)', width: 1, dash: 'dot'}, name: 'BB Lower',
      fill: 'tonexty', fillcolor: 'rgba(150,150,150,0.03)'
    };

    const data = [traceBBUpper, traceBBLower, traceCandle, traceSMA20, traceSMA50];

    const layout = {
      title: { text: `${bank} Stock Price`, font: { color: '#e2e8f0', family: 'Inter', size: 14 }, x: 0.05 },
      dragmode: 'pan',
      margin: { r: 50, t: 60, b: 40, l: 50 },
      showlegend: true,
      legend: { font: { color: '#94a3b8', family: 'Inter' }, orientation: 'h', x: 0, y: 1.15 },
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)',
      xaxis: {
        type: 'category',
        nticks: 10,
        rangeslider: { visible: false },
        tickfont: { color: '#64748b', family: 'Inter', size: 10 },
        gridcolor: 'rgba(255,255,255,0.03)',
        zerolinecolor: 'rgba(255,255,255,0.03)'
      },
      yaxis: {
        tickfont: { color: '#64748b', family: 'Inter', size: 10 },
        gridcolor: 'rgba(255,255,255,0.03)',
        zerolinecolor: 'rgba(255,255,255,0.03)',
        tickprefix: '₹'
      }
    };

    const config = { responsive: true, displayModeBar: true, displaylogo: false };
    Plotly.newPlot(divId, data, layout, config);
    this.instances[divId] = 'plotly';
  },

  // ── RSI Chart ──────────────────────────────────────────
  renderRSI(canvasId, stockData) {
    this.destroy(canvasId);
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const rsi = DATA.computeRSI(stockData);
    const labels = stockData.map((d, i) => i % Math.max(1, Math.floor(stockData.length / 20)) === 0 ? d.date.slice(5) : '');

    const chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels,
        datasets: [
          { label: 'RSI (14)', data: rsi, borderColor: '#667eea', borderWidth: 2, pointRadius: 0, tension: 0.3, fill: false },
          { label: 'Overbought', data: Array(stockData.length).fill(70), borderColor: 'rgba(239,68,68,0.4)', borderWidth: 1, borderDash: [4, 4], pointRadius: 0, fill: false },
          { label: 'Oversold', data: Array(stockData.length).fill(30), borderColor: 'rgba(34,197,94,0.4)', borderWidth: 1, borderDash: [4, 4], pointRadius: 0, fill: false }
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        ...this.darkTheme(),
        plugins: { ...this.darkTheme().plugins, title: { display: true, text: 'RSI (14)', color: '#e2e8f0', font: { family: 'Inter', size: 12, weight: '600' } } },
        scales: { ...this.darkTheme().scales, y: { ...this.darkTheme().scales.y, min: 0, max: 100 } }
      }
    });
    this.instances[canvasId] = chart;
  },

  // ── Volume Chart ───────────────────────────────────────
  renderVolume(canvasId, stockData) {
    this.destroy(canvasId);
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const labels = stockData.map((d, i) => i % Math.max(1, Math.floor(stockData.length / 20)) === 0 ? d.date.slice(5) : '');

    const chart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Volume',
          data: stockData.map(d => d.volume),
          backgroundColor: stockData.map(d => d.close >= d.open ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.3)'),
          borderWidth: 0, barPercentage: 0.8
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        ...this.darkTheme(),
        plugins: { ...this.darkTheme().plugins, title: { display: true, text: 'Volume', color: '#e2e8f0', font: { family: 'Inter', size: 12, weight: '600' } }, legend: { display: false } },
        scales: { ...this.darkTheme().scales, y: { ...this.darkTheme().scales.y, ticks: { ...this.darkTheme().scales.y.ticks, callback: v => (v / 1e6).toFixed(0) + 'M' } } }
      }
    });
    this.instances[canvasId] = chart;
  },

  // ── Metric Comparison Bar Chart ────────────────────────
  renderComparisonBar(canvasId, banks, metric) {
    this.destroy(canvasId);
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const values = banks.map(b => DATA.BANK_METRICS[b]?.[metric] || 0);
    const colors = banks.map(b => DATA.BANK_COLORS[b] || '#667eea');

    const chart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: banks,
        datasets: [{
          label: metric,
          data: values,
          backgroundColor: colors.map(c => c + '80'),
          borderColor: colors,
          borderWidth: 1.5,
          borderRadius: 6,
          barPercentage: 0.65
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        ...this.darkTheme(),
        plugins: {
          ...this.darkTheme().plugins,
          title: { display: true, text: `${metric} Comparison`, color: '#e2e8f0', font: { family: 'Inter', size: 13, weight: '600' }, padding: { bottom: 16 } },
          legend: { display: false }
        },
        scales: { ...this.darkTheme().scales, y: { ...this.darkTheme().scales.y, ticks: { ...this.darkTheme().scales.y.ticks, callback: v => v + '%' } } }
      }
    });
    this.instances[canvasId] = chart;
  },

  // ── Normalized Price Comparison ────────────────────────
  renderPriceComparison(canvasId, banks) {
    this.destroy(canvasId);
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const datasets = [];
    let labels = [];

    banks.forEach(bank => {
      const stockData = DATA.generateStockData(bank, 180);
      if (labels.length === 0) {
        labels = stockData.map((d, i) => i % Math.max(1, Math.floor(stockData.length / 15)) === 0 ? d.date.slice(5) : '');
      }
      const basePrice = stockData[0].close;
      const normalized = stockData.map(d => +((d.close / basePrice) * 100).toFixed(2));

      datasets.push({
        label: bank, data: normalized,
        borderColor: DATA.BANK_COLORS[bank] || '#667eea',
        borderWidth: 2, pointRadius: 0, tension: 0.3, fill: false
      });
    });

    const chart = new Chart(ctx, {
      type: 'line',
      data: { labels, datasets },
      options: {
        responsive: true, maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        ...this.darkTheme(),
        plugins: { ...this.darkTheme().plugins, title: { display: true, text: 'Normalized Price (Base = 100)', color: '#e2e8f0', font: { family: 'Inter', size: 13, weight: '600' } } },
        scales: { ...this.darkTheme().scales, y: { ...this.darkTheme().scales.y, ticks: { ...this.darkTheme().scales.y.ticks, callback: v => v.toFixed(0) } } }
      }
    });
    this.instances[canvasId] = chart;
  },

  // ── Risk Gauge (Donut) ─────────────────────────────────
  renderRiskGauge(canvasId, riskScore) {
    this.destroy(canvasId);
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const color = riskScore < 33 ? '#22c55e' : riskScore < 66 ? '#f59e0b' : '#ef4444';

    const chart = new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: ['Risk', 'Remaining'],
        datasets: [{
          data: [riskScore, 100 - riskScore],
          backgroundColor: [color, 'rgba(255,255,255,0.04)'],
          borderColor: [color, 'rgba(255,255,255,0.06)'],
          borderWidth: 1, cutout: '78%'
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: true,
        rotation: -90, circumference: 180,
        plugins: {
          legend: { display: false },
          tooltip: { enabled: false }
        }
      },
      plugins: [{
        id: 'centerText',
        afterDraw(chart) {
          const { ctx, chartArea } = chart;
          const centerX = (chartArea.left + chartArea.right) / 2;
          const centerY = (chartArea.top + chartArea.bottom) / 2 + 10;
          ctx.save();
          ctx.font = '800 24px Inter'; ctx.fillStyle = color; ctx.textAlign = 'center';
          ctx.fillText(riskScore, centerX, centerY);
          ctx.font = '500 10px Inter'; ctx.fillStyle = '#64748b';
          ctx.fillText('RISK SCORE', centerX, centerY + 16);
          ctx.restore();
        }
      }]
    });
    this.instances[canvasId] = chart;
  },

  // ── Radar Chart for Bank Comparison ────────────────────
  renderRadar(canvasId, banks) {
    this.destroy(canvasId);
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const metrics = ['ROA', 'ROE', 'CRAR', 'NIM', 'CASA'];
    const maxVals = { ROA: 3, ROE: 25, CRAR: 25, NIM: 6, CASA: 55 };

    const datasets = banks.map(bank => {
      const m = DATA.BANK_METRICS[bank] || {};
      return {
        label: bank,
        data: metrics.map(metric => ((m[metric] || 0) / maxVals[metric]) * 100),
        borderColor: DATA.BANK_COLORS[bank] || '#667eea',
        backgroundColor: (DATA.BANK_COLORS[bank] || '#667eea') + '15',
        borderWidth: 2, pointRadius: 3,
        pointBackgroundColor: DATA.BANK_COLORS[bank] || '#667eea'
      };
    });

    const chart = new Chart(ctx, {
      type: 'radar',
      data: { labels: metrics, datasets },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: '#94a3b8', font: { family: 'Inter', size: 11 } } } },
        scales: {
          r: {
            min: 0, max: 100,
            ticks: { display: false, stepSize: 25 },
            grid: { color: 'rgba(255,255,255,0.06)' },
            angleLines: { color: 'rgba(255,255,255,0.06)' },
            pointLabels: { color: '#94a3b8', font: { family: 'Inter', size: 11, weight: '500' } }
          }
        }
      }
    });
    this.instances[canvasId] = chart;
  },

  // ── Feature Importance Horizontal Bar ──────────────────
  renderFeatureImportance(canvasId, importance) {
    this.destroy(canvasId);
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const sorted = Object.entries(importance).sort((a, b) => b[1] - a[1]);
    const labels = sorted.map(([k]) => k);
    const values = sorted.map(([, v]) => v);

    const chart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Importance',
          data: values,
          backgroundColor: values.map((_, i) => {
            const t = i / values.length;
            return `rgba(${Math.round(239 * t + 34 * (1-t))}, ${Math.round(68 * t + 197 * (1-t))}, ${Math.round(68 * t + 94 * (1-t))}, 0.7)`;
          }),
          borderRadius: 4, barPercentage: 0.7
        }]
      },
      options: {
        indexAxis: 'y', responsive: true, maintainAspectRatio: false,
        ...this.darkTheme(),
        plugins: { ...this.darkTheme().plugins, legend: { display: false } },
        scales: {
          x: { ...this.darkTheme().scales.x, ticks: { ...this.darkTheme().scales.x.ticks, callback: v => (v * 100).toFixed(0) + '%' } },
          y: { ...this.darkTheme().scales.y }
        }
      }
    });
    this.instances[canvasId] = chart;
  }
};
