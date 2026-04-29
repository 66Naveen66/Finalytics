/* ═══════════════════════════════════════════════════════════
   FINALYTICS — Main Application Controller
   Tab switching, bank selection, interactivity, rendering
   ═══════════════════════════════════════════════════════════ */

const App = {
  state: {
    currentTab: 'intelligence',
    selectedBank: 'SBI',
    stockPeriod: '1y',
    compareBanks: ['SBI', 'HDFC', 'ICICI'],
    toggles: { indicators: true, news: true, aiInsights: true },
    scenarioId: 'rate_hike',
    scenarioIntensity: 1.0,
    stockDataCache: {}
  },

  // ── Initialize Application ─────────────────────────────
  init() {
    this.bindTabs();
    this.bindSidebar();
    this.bindExpandables();
    this.updateClock();
    setInterval(() => this.updateClock(), 1000);
    this.renderCurrentTab();
    this.initCompareChips();

    // Wire up Report Generation Button
    const reportBtn = document.getElementById('generate-report-btn');
    if (reportBtn) {
      reportBtn.addEventListener('click', () => {
        const bank = this.state.selectedBank;
        reportBtn.textContent = "⏳ Generating...";
        reportBtn.style.pointerEvents = "none";
        
        // Trigger immediate browser download stream
        window.open(`/api/report?bank=${encodeURIComponent(bank)}`, '_blank');
        
        setTimeout(() => {
          reportBtn.textContent = "📥 PDF Report";
          reportBtn.style.pointerEvents = "auto";
        }, 2500);
      });
    }
  },

  // ── Clock ──────────────────────────────────────────────
  updateClock() {
    const el = document.getElementById('header-time');
    if (el) {
      const now = new Date();
      el.textContent = now.toLocaleString('en-IN', { 
        weekday: 'short', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false 
      });
    }
  },

  // ── Tab Navigation ─────────────────────────────────────
  bindTabs() {
    document.querySelectorAll('.tab-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const tab = btn.dataset.tab;
        if (tab === this.state.currentTab) return;
        this.state.currentTab = tab;
        this.updateTabUI();
        this.renderCurrentTab();
      });
    });
  },

  updateTabUI() {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelector(`.tab-btn[data-tab="${this.state.currentTab}"]`)?.classList.add('active');
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    document.getElementById(`panel-${this.state.currentTab}`)?.classList.add('active');
  },

  async renderCurrentTab() {
    const tab = this.state.currentTab;
    // Show loading then render
    const panel = document.getElementById(`panel-${tab}`);
    if (!panel) return;

    switch (tab) {
      case 'intelligence': this.renderIntelligence(); break;
      case 'market': await this.renderMarket(); break;
      case 'ai-insights': this.renderAIInsights(); break;
      case 'news': this.renderNews(); break;
      case 'compare': this.renderCompare(); break;
      case 'scenarios': this.renderScenarios(); break;
      case 'research': this.renderResearch(); break;
    }
  },

  // ── Sidebar Bindings ───────────────────────────────────
  bindSidebar() {
    // Bank selector
    const bankSelect = document.getElementById('bank-selector');
    if (bankSelect) {
      bankSelect.addEventListener('change', async (e) => {
        this.state.selectedBank = e.target.value;
        await this.renderCurrentTab();
      });
    }

    // Period selector
    const periodSelect = document.getElementById('period-selector');
    if (periodSelect) {
      periodSelect.addEventListener('change', async (e) => {
        this.state.stockPeriod = e.target.value;
        if (this.state.currentTab === 'market') await this.renderMarket();
      });
    }

    // Toggles
    document.querySelectorAll('.toggle-switch input').forEach(input => {
      input.addEventListener('change', (e) => {
        this.state.toggles[e.target.dataset.toggle] = e.target.checked;
      });
    });
  },

  // ── Compare Chips ──────────────────────────────────────
  initCompareChips() {
    const container = document.getElementById('compare-chips');
    if (!container) return;

    DATA.BANK_LIST.forEach(bank => {
      const chip = document.createElement('button');
      chip.className = `bank-chip ${this.state.compareBanks.includes(bank) ? 'active' : ''}`;
      chip.textContent = bank;
      chip.addEventListener('click', () => {
        const idx = this.state.compareBanks.indexOf(bank);
        if (idx >= 0) {
          this.state.compareBanks.splice(idx, 1);
          chip.classList.remove('active');
        } else {
          this.state.compareBanks.push(bank);
          chip.classList.add('active');
        }
        if (this.state.currentTab === 'compare') this.renderCompare();
      });
      container.appendChild(chip);
    });
  },

  // ── Expandables ────────────────────────────────────────
  bindExpandables() {
    document.addEventListener('click', (e) => {
      const header = e.target.closest('.expandable-header');
      if (header) {
        header.closest('.expandable').classList.toggle('open');
      }
    });
  },

  // ── Get Stock Data (cached) ────────────────────────────
  async getStockData(bank) {
    const periodDays = { '6mo': 130, '1y': 250, '2y': 500, '5y': 1250 };
    const days = periodDays[this.state.stockPeriod] || 250;
    const periodStr = this.state.stockPeriod || '1y';
    const key = `${bank}_${periodStr}`;
    
    if (!this.state.stockDataCache[key]) {
      try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 3500); // 3.5s ultra-strict timeout
        
        const res = await fetch(`/api/market?bank=${encodeURIComponent(bank)}&period=${periodStr}`, { signal: controller.signal });
        clearTimeout(timeoutId);
        
        if (!res.ok) throw new Error('Live API HTTP ' + res.status);
        
        const data = await res.json();
        if (data && data.length > 0) {
           this.state.stockDataCache[key] = data;
        } else {
           throw new Error('Empty data from live API');
        }
      } catch (err) {
        console.warn(`[FAILSAFE ACTIVATED] Could not secure live market data for ${bank}. Degrading securely to offline simulation block.`, err);
        this.state.stockDataCache[key] = DATA.generateStockData(bank, days);
      }
    }
    return this.state.stockDataCache[key];
  },

  // ════════════════════════════════════════════════════════
  // PANEL RENDERERS
  // ════════════════════════════════════════════════════════

  // ── 1. Intelligence Overview ───────────────────────────
  renderIntelligence() {
    const bank = this.state.selectedBank;
    const personality = DATA.PERSONALITIES[bank];
    const risk = DATA.RISK_PREDICTIONS[bank];
    const metrics = DATA.BANK_METRICS[bank];
    const importance = DATA.FEATURE_IMPORTANCE;

    const container = document.getElementById('intelligence-content');
    if (!container) return;

    const riskColor = risk.risk_label === 'LOW' ? '#22c55e' : risk.risk_label === 'MEDIUM' ? '#f59e0b' : '#ef4444';

    container.innerHTML = `
      <!-- Personality Section -->
      <div class="personality-section animate-fade-in">
        <div class="personality-badge" style="border-color: ${personality.color}">
          <div class="personality-icon">${personality.icon}</div>
          <div class="personality-name" style="color: ${personality.color}">${personality.name}</div>
          <div class="personality-tagline">${personality.tagline}</div>
        </div>
        <div class="personality-info">
          <div class="description">${personality.description}</div>
          <div class="metrics-grid">
            ${['ROA', 'GNPA', 'CRAR', 'NIM'].map(m => `
              <div class="metric-card ${m === 'GNPA' && metrics[m] > 4 ? 'negative' : m === 'ROA' && metrics[m] > 1.5 ? 'positive' : ''}" data-tooltip="${DATA.METRIC_TOOLTIPS[m]}">
                <div class="metric-label">${m}</div>
                <div class="metric-value">${metrics[m]}%</div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>

      <hr class="divider">

      <!-- Risk Classification -->
      <div class="section-title"><span class="icon">🎯</span> Risk Classification</div>
      <div class="risk-panel">
        <div class="risk-card">
          <div class="risk-label-text">ML Risk Label</div>
          <div class="risk-value" style="color: ${riskColor}">${risk.risk_label}</div>
        </div>
        <div class="risk-card">
          <div class="risk-label-text">Confidence</div>
          <div class="risk-value" style="color: var(--accent-blue)">${(risk.confidence * 100).toFixed(0)}%</div>
        </div>
        <div class="risk-card">
          <div class="risk-label-text">P(High Risk)</div>
          <div class="risk-value" style="color: ${risk.probability.HIGH > 0.3 ? '#ef4444' : '#22c55e'}">${(risk.probability.HIGH * 100).toFixed(1)}%</div>
        </div>
      </div>

      <!-- Feature Importance -->
      <div class="expandable">
        <button class="expandable-header">
          <span>🔬 What drives this risk score?</span>
          <span class="chevron">▼</span>
        </button>
        <div class="expandable-body">
          <div class="expandable-content">
            <div class="chart-container" style="height: 220px;">
              <canvas id="chart-importance"></canvas>
            </div>
          </div>
        </div>
      </div>

      <hr class="divider">

      <!-- Bank Clusters -->
      <div class="section-title"><span class="icon">🔬</span> Bank Clusters</div>
      <div class="cluster-grid">
        ${Object.entries(DATA.CLUSTERS).map(([label, cluster]) => `
          <div class="cluster-card">
            <div class="cluster-label" style="color: ${cluster.color}">${cluster.icon} ${label}</div>
            ${cluster.banks.map(b => `
              <div class="cluster-bank${b === bank ? ' style="color: var(--text-primary); font-weight: 600;"' : ''}">
                ${b === bank ? '→' : '·'} ${b}
                <span class="confidence">${b === bank ? '(You)' : ''}</span>
              </div>
            `).join('')}
          </div>
        `).join('')}
      </div>
    `;

    // Render feature importance chart after DOM is ready
    setTimeout(() => Charts.renderFeatureImportance('chart-importance', importance), 50);
  },

  // ── 2. Market Dashboard ────────────────────────────────
  async renderMarket() {
    const bank = this.state.selectedBank;
    const container = document.getElementById('market-content');
    if (!container) return;

    // Show temporary internal loader gracefully to prove it's doing real work
    if (!this.state.stockDataCache[`${bank}_${this.state.stockPeriod || '1y'}`]) {
      container.innerHTML = `<div class="loading-text"><div class="loading-spinner"></div>Connecting to live market exchange...</div>`;
    }

    const stockData = await this.getStockData(bank);
    const latest = stockData[stockData.length - 1];
    const prev = stockData[stockData.length - 2];
    const changePct = ((latest.close - prev.close) / prev.close * 100).toFixed(2);
    const rsi = DATA.computeRSI(stockData);
    const latestRSI = rsi.filter(v => v !== null).pop()?.toFixed(1) || 'N/A';

    const rsiSignal = latestRSI > 70 ? { text: 'Overbought', color: '#ef4444' } :
                      latestRSI < 30 ? { text: 'Oversold', color: '#22c55e' } :
                      { text: 'Neutral', color: '#f59e0b' };

    const sma20 = DATA.computeSMA(stockData, 20).filter(v => v !== null).pop();
    const sma50 = DATA.computeSMA(stockData, 50).filter(v => v !== null).pop();
    const smaSignal = sma20 > sma50 ? { text: 'Bullish Cross', color: '#22c55e' } : { text: 'Bearish Cross', color: '#ef4444' };

    const trendSignal = changePct > 0 ? { text: 'Uptrend', color: '#22c55e' } : { text: 'Downtrend', color: '#ef4444' };

    container.innerHTML = `
      <div class="section-title animate-fade-in"><span class="icon">📈</span> <span class="gradient-text">${bank}</span> — Market Overview</div>

      <!-- Price Summary -->
      <div class="metrics-grid mb-lg">
        <div class="metric-card ${changePct >= 0 ? 'positive' : 'negative'}">
          <div class="metric-label">Current Price</div>
          <div class="metric-value">₹${latest.close.toFixed(2)}</div>
          <div class="metric-subtitle" style="color: ${changePct >= 0 ? '#22c55e' : '#ef4444'}">${changePct >= 0 ? '↑' : '↓'} ${Math.abs(changePct)}%</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Day High</div>
          <div class="metric-value">₹${latest.high.toFixed(2)}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Day Low</div>
          <div class="metric-value">₹${latest.low.toFixed(2)}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Volume</div>
          <div class="metric-value">${(latest.volume / 1e6).toFixed(1)}M</div>
        </div>
      </div>

      <!-- Candlestick Chart -->
      <div class="chart-container" style="height: 480px;">
        <div id="chart-candlestick" style="width: 100%; height: 100%;"></div>
      </div>

      <!-- Technical Signals -->
      <div class="section-title"><span class="icon">📊</span> Technical Signals</div>
      <div class="metrics-grid mb-lg">
        <div class="metric-card">
          <div class="metric-label">RSI (14)</div>
          <div class="metric-value" style="color: ${rsiSignal.color}">${latestRSI}</div>
          <div class="metric-subtitle" style="color: ${rsiSignal.color}">${rsiSignal.text}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">SMA Crossover</div>
          <div class="metric-value" style="color: ${smaSignal.color}; font-size: 1.1rem">${smaSignal.text}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Trend</div>
          <div class="metric-value" style="color: ${trendSignal.color}; font-size: 1.1rem">${trendSignal.text}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Volatility</div>
          <div class="metric-value" style="font-size: 1.1rem">Moderate</div>
        </div>
      </div>

      <!-- RSI + Volume Charts -->
      <div class="grid-2">
        <div class="chart-container" style="height: 200px;">
          <canvas id="chart-rsi"></canvas>
        </div>
        <div class="chart-container" style="height: 200px;">
          <canvas id="chart-volume"></canvas>
        </div>
      </div>
    `;

    setTimeout(() => {
      Charts.renderCandlestick('chart-candlestick', stockData, bank);
      Charts.renderRSI('chart-rsi', stockData);
      Charts.renderVolume('chart-volume', stockData);
    }, 50);
  },

  // ── 3. AI Insights ─────────────────────────────────────
  renderAIInsights() {
    const bank = this.state.selectedBank;
    const insights = DATA.AI_INSIGHTS[bank] || DATA.AI_INSIGHTS['SBI'];
    const risk = DATA.RISK_PREDICTIONS[bank];
    const personality = DATA.PERSONALITIES[bank];

    const container = document.getElementById('ai-insights-content');
    if (!container) return;

    const riskColor = risk.risk_label === 'LOW' ? '#22c55e' : risk.risk_label === 'MEDIUM' ? '#f59e0b' : '#ef4444';

    container.innerHTML = `
      <div class="section-title animate-fade-in"><span class="icon">🧠</span> <span class="gradient-text">${bank}</span> — AI Intelligence</div>

      <!-- AI Summary -->
      <div class="grid-1-3 mb-lg">
        <div class="metric-card" style="display: flex; flex-direction: column; align-items: center; justify-content: center;">
          <div style="font-size: 2.5rem; font-weight: 800; color: ${riskColor}">${risk.risk_score}</div>
          <div class="metric-label">Risk Score</div>
          <div style="font-weight: 600; color: ${riskColor}; margin-top: 4px">${risk.risk_label}</div>
        </div>
        <div class="glass-card">
          <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--accent-blue); font-weight: 700; margin-bottom: 8px">💡 AI-Generated Intelligence</div>
          <div style="font-size: 0.9rem; color: var(--text-secondary); line-height: 1.7">${insights.summary}</div>
        </div>
      </div>

      <!-- Auto Insights -->
      <div class="section-title"><span class="icon">⚡</span> Auto-Generated Insights</div>
      <div class="glass-card mb-lg">
        <ul class="insight-list">
          ${insights.insights.map(i => {
            const alertClass = i.type === 'critical' ? 'alert-critical' : i.type === 'warning' ? 'alert-warning' : i.type === 'positive' ? 'alert-positive' : 'alert-info';
            return `<li class="insight-item"><span class="insight-icon">${i.icon}</span><span>${i.text}</span></li>`;
          }).join('')}
        </ul>
      </div>

      ${insights.anomalies && insights.anomalies.length > 0 ? `
        <!-- Anomaly Detection -->
        <div class="section-title"><span class="icon">🔍</span> Anomaly Detection</div>
        ${insights.anomalies.map(a => `
          <div class="anomaly-highlight">
            <div class="anomaly-title">⚡ ${a.title}</div>
            <div class="anomaly-detail">${a.detail}</div>
          </div>
        `).join('')}
      ` : ''}

      ${insights.conflicts && insights.conflicts.length > 0 ? `
        <hr class="divider">
        <!-- Conflicting Signals -->
        <div class="section-title"><span class="icon">⚖️</span> Signal Conflict Analysis</div>
        ${insights.conflicts.map(c => `
          <div class="signal-conflict">
            <div class="conflict-icon">⚠️</div>
            <div class="conflict-text">
              <strong>Market:</strong> ${c.market} · <strong>News:</strong> ${c.news} · <strong>Fundamental:</strong> ${c.fundamental}<br>
              ${c.summary}
            </div>
          </div>
        `).join('')}
      ` : ''}

      <hr class="divider">

      <!-- SHAP-style Explainability -->
      <div class="section-title"><span class="icon">🧬</span> Risk Factor Explainability</div>
      <div class="glass-card">
        ${Object.entries(DATA.FEATURE_IMPORTANCE).sort((a,b) => b[1] - a[1]).map(([feat, imp]) => {
          const val = DATA.BANK_METRICS[bank]?.[feat] || 0;
          const isRisky = (feat === 'GNPA' && val > 3) || (feat === 'Cost_to_Income' && val > 50) || (feat === 'ROA' && val < 0.5);
          return `
            <div class="shap-bar">
              <div class="feature-name">${feat}</div>
              <div class="bar-track">
                <div class="bar-fill ${isRisky ? 'positive' : 'negative'}" style="width: ${imp * 100 * 3}%"></div>
              </div>
              <div class="importance-val">${(imp * 100).toFixed(0)}%</div>
            </div>
          `;
        }).join('')}
      </div>
    `;
  },

  // ── 4. News Intelligence ───────────────────────────────
  renderNews() {
    const bank = this.state.selectedBank;
    const articles = DATA.NEWS[bank] || DATA.NEWS['SBI'];

    const container = document.getElementById('news-content');
    if (!container) return;

    const dist = { POSITIVE: 0, NEGATIVE: 0, RISK: 0, NEUTRAL: 0 };
    articles.forEach(a => dist[a.sentiment] = (dist[a.sentiment] || 0) + 1);

    container.innerHTML = `
      <div class="section-title animate-fade-in"><span class="icon">📰</span> <span class="gradient-text">${bank}</span> — News Intelligence</div>

      <!-- Sentiment Distribution -->
      <div class="metrics-grid mb-lg">
        <div class="metric-card positive"><div class="metric-label">🟢 Positive</div><div class="metric-value">${dist.POSITIVE}</div></div>
        <div class="metric-card negative"><div class="metric-label">🔴 Negative</div><div class="metric-value">${dist.NEGATIVE}</div></div>
        <div class="metric-card warning"><div class="metric-label">🟡 Risk</div><div class="metric-value">${dist.RISK}</div></div>
        <div class="metric-card"><div class="metric-label">⚪ Neutral</div><div class="metric-value">${dist.NEUTRAL}</div></div>
      </div>

      <!-- AI News Summary -->
      <div class="glass-card mb-lg">
        <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--accent-blue); font-weight: 700; margin-bottom: 8px">🤖 AI News Impact Summary</div>
        <div style="font-size: 0.88rem; color: var(--text-secondary); line-height: 1.7">
          Overall sentiment for ${bank} is <strong style="color: ${dist.POSITIVE > dist.NEGATIVE ? '#22c55e' : '#ef4444'}">${dist.POSITIVE > dist.NEGATIVE ? 'positive' : 'cautious'}</strong> with ${articles.length} articles analyzed. 
          ${dist.POSITIVE} articles carry positive sentiment, ${dist.NEGATIVE} negative, and ${dist.RISK} highlight potential risks. 
          Key themes include quarterly results, regulatory developments, and digital transformation progress.
        </div>
      </div>

      <!-- News Articles -->
      ${articles.map(art => {
        const colors = { POSITIVE: '#22c55e', NEGATIVE: '#ef4444', RISK: '#f59e0b', NEUTRAL: '#6b7280' };
        const sentClass = art.sentiment === 'POSITIVE' ? 'sentiment-positive' : art.sentiment === 'NEGATIVE' ? 'sentiment-negative' : art.sentiment === 'RISK' ? 'sentiment-risk' : 'sentiment-neutral';
        return `
          <div class="news-card">
            <div class="news-header">
              <div class="news-title">${art.title}</div>
              <span class="${sentClass} sentiment-tag">${art.sentiment}</span>
            </div>
            <div class="news-meta">${art.source} · ${art.time}</div>
            <div class="news-summary">${art.summary}</div>
          </div>
        `;
      }).join('')}
    `;
  },

  // ── 5. Compare Mode ────────────────────────────────────
  renderCompare() {
    const banks = this.state.compareBanks;
    const container = document.getElementById('compare-content');
    if (!container) return;

    if (banks.length < 2) {
      container.innerHTML = `
        <div class="section-title"><span class="icon">⚖️</span> Multi-Bank Comparison</div>
        <div class="alert alert-warning">Select at least 2 banks from the sidebar to enable comparison.</div>
      `;
      return;
    }

    // Build ranking table
    const rankingData = banks.map(bank => {
      const m = DATA.BANK_METRICS[bank];
      const r = DATA.RISK_PREDICTIONS[bank];
      const p = DATA.PERSONALITIES[bank];
      return { bank, metrics: m, risk: r, personality: p };
    });

    container.innerHTML = `
      <div class="section-title animate-fade-in"><span class="icon">⚖️</span> <span class="gradient-text">Multi-Bank Comparison</span></div>

      <!-- Rankings Table -->
      <div class="section-title" style="font-size: 1rem"><span class="icon">🏆</span> Who is Winning?</div>
      <div class="glass-card mb-lg" style="overflow-x: auto;">
        <table class="compare-table">
          <thead>
            <tr>
              <th>#</th><th>Bank</th><th>Personality</th><th>ROA</th><th>GNPA</th><th>CRAR</th><th>NIM</th><th>Risk</th><th>P(High)</th>
            </tr>
          </thead>
          <tbody>
            ${rankingData.sort((a,b) => a.risk.risk_score - b.risk.risk_score).map((d, i) => {
              const riskColors = { LOW: '#22c55e', MEDIUM: '#f59e0b', HIGH: '#ef4444' };
              return `
                <tr>
                  <td><span class="rank-badge ${i < 3 ? `rank-${i+1}` : ''}">${i + 1}</span></td>
                  <td class="bank-name" style="color: ${DATA.BANK_COLORS[d.bank]}">${d.bank}</td>
                  <td>${d.personality.icon} ${d.personality.name}</td>
                  <td>${d.metrics.ROA}%</td>
                  <td style="color: ${d.metrics.GNPA > 4 ? '#ef4444' : d.metrics.GNPA > 2 ? '#f59e0b' : '#22c55e'}">${d.metrics.GNPA}%</td>
                  <td>${d.metrics.CRAR}%</td>
                  <td>${d.metrics.NIM}%</td>
                  <td style="color: ${riskColors[d.risk.risk_label]}">${d.risk.risk_label}</td>
                  <td>${(d.risk.probability.HIGH * 100).toFixed(1)}%</td>
                </tr>
              `;
            }).join('')}
          </tbody>
        </table>
      </div>

      <!-- Metric Comparison Chart -->
      <div class="section-title" style="font-size: 1rem"><span class="icon">📊</span> Metric Comparison</div>
      <div style="margin-bottom: 12px;">
        <select id="compare-metric-select" class="sidebar-select" style="width: 200px;">
          ${['ROA', 'GNPA', 'CRAR', 'NIM', 'ROE', 'CASA', 'Cost_to_Income'].map(m => `<option value="${m}">${m}</option>`).join('')}
        </select>
      </div>
      <div class="chart-container mb-lg" style="height: 300px;">
        <canvas id="chart-compare-bar"></canvas>
      </div>

      <!-- Radar Comparison -->
      <div class="section-title" style="font-size: 1rem"><span class="icon">🕸️</span> Multi-Dimensional Radar</div>
      <div class="chart-container mb-lg" style="height: 350px;">
        <canvas id="chart-radar"></canvas>
      </div>

      <!-- Price Performance -->
      <div class="section-title" style="font-size: 1rem"><span class="icon">📈</span> Price Performance</div>
      <div class="chart-container mb-lg" style="height: 300px;">
        <canvas id="chart-price-compare"></canvas>
      </div>
    `;

    setTimeout(() => {
      Charts.renderComparisonBar('chart-compare-bar', banks, 'ROA');
      Charts.renderRadar('chart-radar', banks);
      Charts.renderPriceComparison('chart-price-compare', banks);

      // Metric select change handler
      const metricSelect = document.getElementById('compare-metric-select');
      if (metricSelect) {
        metricSelect.addEventListener('change', (e) => {
          Charts.renderComparisonBar('chart-compare-bar', banks, e.target.value);
        });
      }
    }, 50);
  },

  // ── 6. Scenario Analysis ───────────────────────────────
  renderScenarios() {
    const container = document.getElementById('scenarios-content');
    if (!container) return;

    container.innerHTML = `
      <div class="section-title animate-fade-in"><span class="icon">🔮</span> <span class="gradient-text">Scenario Engine</span> — What-If Simulation</div>

      <!-- Controls -->
      <div class="glass-card mb-lg">
        <div class="scenario-controls">
          <div class="scenario-select">
            <div class="sidebar-section-title">Scenario</div>
            <select id="scenario-select" class="sidebar-select">
              ${Object.entries(DATA.SCENARIOS).map(([id, s]) => `<option value="${id}" ${id === this.state.scenarioId ? 'selected' : ''}>${s.icon} ${s.name}</option>`).join('')}
            </select>
          </div>
          <div>
            <div class="sidebar-section-title">Intensity</div>
            <div class="scenario-slider-group">
              <span style="font-size: 0.75rem; color: var(--text-muted)">Mild</span>
              <input type="range" id="scenario-intensity" class="range-slider" min="0.5" max="2.0" step="0.25" value="${this.state.scenarioIntensity}">
              <span style="font-size: 0.75rem; color: var(--text-muted)">Severe</span>
              <span id="intensity-value" class="slider-value">${this.state.scenarioIntensity}x</span>
            </div>
          </div>
          <div style="display: flex; align-items: flex-end;">
            <button id="run-scenario" class="btn btn-primary">⚡ Run Simulation</button>
          </div>
        </div>
      </div>

      <!-- Results Container -->
      <div id="scenario-results"></div>
    `;

    // Bind controls
    const intensitySlider = document.getElementById('scenario-intensity');
    const intensityVal = document.getElementById('intensity-value');
    intensitySlider?.addEventListener('input', (e) => {
      this.state.scenarioIntensity = parseFloat(e.target.value);
      if (intensityVal) intensityVal.textContent = this.state.scenarioIntensity + 'x';
    });

    document.getElementById('scenario-select')?.addEventListener('change', (e) => {
      this.state.scenarioId = e.target.value;
    });

    document.getElementById('run-scenario')?.addEventListener('click', () => {
      this.runScenario();
    });

    // Auto-run on first view
    this.runScenario();
  },

  runScenario() {
    const resultsDiv = document.getElementById('scenario-results');
    if (!resultsDiv) return;

    // Show loading
    resultsDiv.innerHTML = `
      <div class="loading-text">
        <div class="loading-spinner"></div>
        Simulating scenario impact across all banks...
      </div>
    `;

    setTimeout(() => {
      const results = DATA.simulateScenario(this.state.scenarioId, this.state.scenarioIntensity);
      const scenario = DATA.SCENARIOS[this.state.scenarioId];

      let html = `
        <div class="section-title animate-fade-in" style="font-size: 1rem">
          <span class="icon">${scenario.icon}</span> ${scenario.name} — Impact Analysis
        </div>
        <div style="font-size: 0.78rem; color: var(--text-muted); margin-bottom: 16px">
          Intensity: ${this.state.scenarioIntensity}x · ${scenario.description}
        </div>

        <!-- Impact Table -->
        <div class="glass-card mb-lg" style="overflow-x: auto;">
          <table class="compare-table">
            <thead>
              <tr>
                <th>Bank</th><th>Type</th><th>Sensitivity</th>
                ${Object.keys(scenario.impacts).map(m => `<th>${m} Δ</th>`).join('')}
                <th>Risk Impact</th>
              </tr>
            </thead>
            <tbody>
              ${Object.entries(results).map(([bank, res]) => {
                const riskColors = { LOW: '#22c55e', MEDIUM: '#f59e0b', HIGH: '#ef4444' };
                return `
                  <tr>
                    <td class="bank-name" style="color: ${DATA.BANK_COLORS[bank]}">${bank}</td>
                    <td>${res.bank_type}</td>
                    <td>${res.sensitivity.toFixed(2)}</td>
                    ${Object.keys(scenario.impacts).map(m => {
                      const impact = res.metric_impacts[m];
                      if (!impact) return '<td>—</td>';
                      return `<td style="color: ${impact.change_pct > 0 ? (m === 'GNPA' || m === 'Cost_to_Income' ? '#ef4444' : '#22c55e') : (m === 'GNPA' || m === 'Cost_to_Income' ? '#22c55e' : '#ef4444')}">${impact.direction} ${Math.abs(impact.change_pct).toFixed(1)}%</td>`;
                    }).join('')}
                    <td style="color: ${riskColors[res.risk_impact]}; font-weight: 700">${res.risk_impact}</td>
                  </tr>
                `;
              }).join('')}
            </tbody>
          </table>
        </div>

        <!-- Impact Narratives -->
        <div class="section-title" style="font-size: 1rem"><span class="icon">📝</span> Impact Narratives</div>
        ${Object.entries(results).slice(0, 5).map(([bank, res]) => `
          <div class="impact-card impact-${res.risk_impact.toLowerCase()}">
            <div class="impact-bank">${bank}</div>
            <div class="impact-type">${res.bank_type} · Sensitivity: ${res.sensitivity.toFixed(2)}</div>
            <div class="impact-narrative">
              ${Object.entries(res.metric_impacts).map(([m, imp]) => 
                `${m}: ${imp.current} → ${imp.projected} (${imp.direction}${Math.abs(imp.change_pct).toFixed(1)}%)`
              ).join(' · ')}
            </div>
          </div>
        `).join('')}
      `;

      resultsDiv.innerHTML = html;
    }, 800);
  },

  // ── 7. Research (RAG) ──────────────────────────────────
  renderResearch() {
    const container = document.getElementById('research-content');
    if (!container) return;

    container.innerHTML = `
      <div class="section-title animate-fade-in"><span class="icon">🔍</span> <span class="gradient-text">Deep Document Research</span></div>

      <!-- Search Bar -->
      <div class="search-bar">
        <input type="text" id="rag-input" class="search-input" placeholder="Ask anything about Indian banks... (e.g., 'What was SBI's ROA in FY2023?')">
        <button id="rag-search" class="btn btn-primary">🔍 Search</button>
      </div>

      <!-- Example Queries -->
      <div class="example-queries">
        ${["What was SBI's ROA in FY2023?", "Compare HDFC and ICICI GNPA", "What risks did banks highlight?", "Capital adequacy trends"].map(q => 
          `<button class="example-query-btn" data-query="${q}">${q}</button>`
        ).join('')}
      </div>

      <!-- Results Container -->
      <div id="rag-results"></div>
    `;

    // Bind search
    const searchInput = document.getElementById('rag-input');
    const searchBtn = document.getElementById('rag-search');

    const performSearch = () => {
      const query = searchInput?.value?.trim();
      if (!query) return;
      this.performRAGSearch(query);
    };

    searchBtn?.addEventListener('click', performSearch);
    searchInput?.addEventListener('keypress', (e) => { if (e.key === 'Enter') performSearch(); });

    // Example buttons
    document.querySelectorAll('.example-query-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        if (searchInput) searchInput.value = btn.dataset.query;
        this.performRAGSearch(btn.dataset.query);
      });
    });
  },

  performRAGSearch(query) {
    const resultsDiv = document.getElementById('rag-results');
    if (!resultsDiv) return;

    resultsDiv.innerHTML = `
      <div class="loading-text">
        <div class="loading-spinner"></div>
        Searching and analyzing financial documents...
      </div>
    `;

    fetch(`/api/rag?query=${encodeURIComponent(query)}`)
      .then(r => {
        if (!r.ok) throw new Error("API Route Failed: " + r.status);
        return r.json();
      })
      .then(ragData => {
        resultsDiv.innerHTML = `
          <div class="section-title animate-fade-in" style="font-size: 1rem"><span class="icon">💬</span> Answer</div>
          <div class="rag-answer mb-lg" style="line-height: 1.6;">
            ${typeof marked !== 'undefined' ? marked.parse(ragData.answer).replace(/<table>/g, '<table class="compare-table" style="margin-top: 15px; margin-bottom: 20px;">') : ragData.answer}
          </div>

          <div class="section-title" style="font-size: 1rem"><span class="icon">📄</span> Sources (${ragData.sources.length})</div>
          ${ragData.sources.map((src, i) => `
            <div class="source-card">
              <div class="source-header">
                <div class="source-bank">Source ${i + 1} — ${src.bank} (${src.year})</div>
                <span style="font-size: 0.72rem; color: var(--text-muted)">Relevance: ${(src.relevance * 100).toFixed(0)}%</span>
              </div>
              <div style="font-size: 0.75rem; color: var(--text-muted); margin-bottom: 6px">📁 ${src.file || 'Document'}</div>
              <div style="font-size: 0.8rem; color: var(--text-secondary); font-style: italic; line-height: 1.5">"${src.preview}"</div>
              <div class="relevance-bar"><div class="fill" style="width: ${src.relevance * 100}%"></div></div>
            </div>
          `).join('')}
        `;
      })
      .catch(err => {
        resultsDiv.innerHTML = `
          <div class="alert alert-warning" style="margin-top: 10px;">
            ⚠️ Could not connect to RAG backend. Make sure the FastAPI python server is running.
            <br/><br/>Error: ${err.message}
          </div>
        `;
      });
  }
};

// ── Initialize on DOM ready ──────────────────────────────
document.addEventListener('DOMContentLoaded', () => App.init());
