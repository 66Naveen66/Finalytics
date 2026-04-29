/* ═══════════════════════════════════════════════════════════
   FINALYTICS — Mock Data Layer
   Mirrors Python backend structures for the static UI demo
   ═══════════════════════════════════════════════════════════ */

const DATA = {

  // ── Bank Registry ──────────────────────────────────────
  BANK_LIST: ['SBI', 'HDFC', 'ICICI', 'Axis', 'Kotak', 'BoB', 'PNB', 'Canara', 'IndusInd', 'YES Bank'],

  BANK_COLORS: {
    'SBI': '#1a73e8', 'HDFC': '#004b87', 'ICICI': '#f37021', 'Axis': '#97144d',
    'Kotak': '#ed1c24', 'BoB': '#f58220', 'PNB': '#00529b', 'Canara': '#1c3a6b',
    'IndusInd': '#6366f1', 'YES Bank': '#3b82f6'
  },

  BANK_TICKERS: {
    'SBI': 'SBIN.NS', 'HDFC': 'HDFCBANK.NS', 'ICICI': 'ICICIBANK.NS', 'Axis': 'AXISBANK.NS',
    'Kotak': 'KOTAKBANK.NS', 'BoB': 'BANKBARODA.NS', 'PNB': 'PNB.NS', 'Canara': 'CANBK.NS',
    'IndusInd': 'INDUSINDBK.NS', 'YES Bank': 'YESBANK.NS'
  },

  // ── Financial Metrics per Bank (FY2024) ────────────────
  BANK_METRICS: {
    'SBI':      { ROA: 1.04, ROE: 20.32, GNPA: 2.78, NNPA: 0.67, CRAR: 14.28, NIM: 3.28, CASA: 44.62, Cost_to_Income: 54.32 },
    'HDFC':     { ROA: 2.03, ROE: 16.45, GNPA: 1.24, NNPA: 0.33, CRAR: 19.41, NIM: 3.67, CASA: 38.15, Cost_to_Income: 40.68 },
    'ICICI':    { ROA: 2.35, ROE: 17.92, GNPA: 2.16, NNPA: 0.44, CRAR: 16.84, NIM: 4.53, CASA: 43.82, Cost_to_Income: 38.94 },
    'Axis':     { ROA: 1.81, ROE: 18.56, GNPA: 1.58, NNPA: 0.36, CRAR: 17.69, NIM: 4.07, CASA: 42.12, Cost_to_Income: 42.18 },
    'Kotak':    { ROA: 2.61, ROE: 14.82, GNPA: 1.39, NNPA: 0.35, CRAR: 22.35, NIM: 5.22, CASA: 52.67, Cost_to_Income: 39.24 },
    'BoB':      { ROA: 1.12, ROE: 18.24, GNPA: 3.01, NNPA: 0.68, CRAR: 15.87, NIM: 3.18, CASA: 39.48, Cost_to_Income: 49.86 },
    'PNB':      { ROA: 0.64, ROE: 12.83, GNPA: 5.73, NNPA: 0.96, CRAR: 15.48, NIM: 2.94, CASA: 43.15, Cost_to_Income: 56.42 },
    'Canara':   { ROA: 0.89, ROE: 16.71, GNPA: 3.82, NNPA: 1.12, CRAR: 14.67, NIM: 2.87, CASA: 33.88, Cost_to_Income: 48.16 },
    'IndusInd': { ROA: 1.67, ROE: 14.96, GNPA: 1.92, NNPA: 0.57, CRAR: 18.23, NIM: 4.28, CASA: 41.73, Cost_to_Income: 44.91 },
    'YES Bank': { ROA: 0.42, ROE: 4.12, GNPA: 2.02, NNPA: 0.53, CRAR: 17.55, NIM: 2.55, CASA: 30.21, Cost_to_Income: 63.85 }
  },

  // ── Risk Predictions ───────────────────────────────────
  RISK_PREDICTIONS: {
    'SBI':      { risk_label: 'LOW', confidence: 0.82, probability: { LOW: 0.82, MEDIUM: 0.14, HIGH: 0.04 }, risk_score: 22 },
    'HDFC':     { risk_label: 'LOW', confidence: 0.91, probability: { LOW: 0.91, MEDIUM: 0.07, HIGH: 0.02 }, risk_score: 12 },
    'ICICI':    { risk_label: 'LOW', confidence: 0.88, probability: { LOW: 0.88, MEDIUM: 0.09, HIGH: 0.03 }, risk_score: 15 },
    'Axis':     { risk_label: 'LOW', confidence: 0.85, probability: { LOW: 0.85, MEDIUM: 0.12, HIGH: 0.03 }, risk_score: 18 },
    'Kotak':    { risk_label: 'LOW', confidence: 0.94, probability: { LOW: 0.94, MEDIUM: 0.05, HIGH: 0.01 }, risk_score: 8 },
    'BoB':      { risk_label: 'MEDIUM', confidence: 0.68, probability: { LOW: 0.24, MEDIUM: 0.68, HIGH: 0.08 }, risk_score: 42 },
    'PNB':      { risk_label: 'HIGH', confidence: 0.73, probability: { LOW: 0.08, MEDIUM: 0.19, HIGH: 0.73 }, risk_score: 72 },
    'Canara':   { risk_label: 'MEDIUM', confidence: 0.62, probability: { LOW: 0.18, MEDIUM: 0.62, HIGH: 0.20 }, risk_score: 48 },
    'IndusInd': { risk_label: 'LOW', confidence: 0.78, probability: { LOW: 0.78, MEDIUM: 0.17, HIGH: 0.05 }, risk_score: 25 },
    'YES Bank': { risk_label: 'HIGH', confidence: 0.71, probability: { LOW: 0.06, MEDIUM: 0.23, HIGH: 0.71 }, risk_score: 78 }
  },

  // ── Feature Importance (SHAP-style) ────────────────────
  FEATURE_IMPORTANCE: {
    'GNPA': 0.28, 'ROA': 0.22, 'CRAR': 0.18, 'NIM': 0.12,
    'Cost_to_Income': 0.08, 'NNPA': 0.06, 'ROE': 0.04, 'CASA': 0.02
  },

  // ── Personality Profiles ───────────────────────────────
  PERSONALITIES: {
    'SBI':      { id: 'STABLE_GIANT', name: 'Stable Giant', icon: '🏛️', color: '#3b82f6', tagline: 'Large, resilient, and consistently profitable', description: 'India\'s largest bank with massive balance sheet, strong government backing, moderate growth, and systemic importance. Built for stability.' },
    'HDFC':     { id: 'HIGH_GROWTH', name: 'High Growth Performer', icon: '🚀', color: '#22c55e', tagline: 'Aggressive growth with strong execution', description: 'Post-merger powerhouse showing rapid improvement across profitability and asset quality. Best-in-class ROA among large banks.' },
    'ICICI':    { id: 'EFFICIENCY_KING', name: 'Efficiency King', icon: '⚡', color: '#a855f7', tagline: 'Best-in-class operating efficiency', description: 'Lowest cost-to-income ratio among peers, strong NIM, and superior capital allocation. Extracts maximum value per rupee of assets.' },
    'Axis':     { id: 'HIGH_GROWTH', name: 'High Growth Performer', icon: '🚀', color: '#22c55e', tagline: 'Aggressive growth with strong execution', description: 'Strong turnaround story with improving asset quality, rising ROA, and expanding NIM. Outpacing several peers on profitability.' },
    'Kotak':    { id: 'EFFICIENCY_KING', name: 'Efficiency King', icon: '⚡', color: '#a855f7', tagline: 'Best-in-class capital adequacy', description: 'Highest CRAR and CASA ratio in the industry. Conservative risk management with premium valuation. The gold standard of efficiency.' },
    'BoB':      { id: 'TURNAROUND_STORY', name: 'Turnaround Story', icon: '🔄', color: '#f59e0b', tagline: 'Recovering from past challenges', description: 'Shows significant improvement in asset quality over last 3 years. Declining GNPA trend with rising profitability. Watch for sustained recovery.' },
    'PNB':      { id: 'UNDER_PRESSURE', name: 'Under Pressure', icon: '⚠️', color: '#ef4444', tagline: 'Elevated risk, needs monitoring', description: 'Highest GNPA among peers, weak ROA, and rising cost-to-income ratio. May face regulatory scrutiny on asset quality.' },
    'Canara':   { id: 'STEADY_PERFORMER', name: 'Steady Performer', icon: '📊', color: '#06b6d4', tagline: 'Reliable middle-of-the-pack', description: 'Consistent and predictable. No major red flags but no breakthrough performance. A safe, conservative public sector bank.' },
    'IndusInd': { id: 'STEADY_PERFORMER', name: 'Steady Performer', icon: '📊', color: '#06b6d4', tagline: 'Reliable private sector performer', description: 'Consistent growth metrics but faces some asset quality pressure in specific segments. Balanced franchise with moderate risk.' },
    'YES Bank': { id: 'UNDER_PRESSURE', name: 'Under Pressure', icon: '⚠️', color: '#ef4444', tagline: 'Post-restructuring recovery phase', description: 'Still recovering from 2020 crisis. Weak ROA, low CASA, high cost-to-income ratio. Under RBI monitoring with restructured ownership.' }
  },

  // ── Cluster Data ───────────────────────────────────────
  CLUSTERS: {
    'Strong Performers': { banks: ['HDFC', 'ICICI', 'Kotak'], color: '#22c55e', icon: '🏆' },
    'Stable Mid-Tier':   { banks: ['SBI', 'Axis', 'IndusInd', 'BoB'], color: '#3b82f6', icon: '📊' },
    'Recovery Watch':    { banks: ['PNB', 'Canara', 'YES Bank'], color: '#f59e0b', icon: '⚠️' }
  },

  // ── AI Insights ────────────────────────────────────────
  AI_INSIGHTS: {
    'SBI': {
      summary: 'SBI maintains strong fundamentals as India\'s largest bank. Post-pandemic recovery has strengthened asset quality significantly, with GNPA declining from 6.15% to 2.78% over 3 years.',
      insights: [
        { icon: '📈', text: 'ROA improved 42% YoY — strongest growth among PSU banks', type: 'positive' },
        { icon: '🛡️', text: 'CRAR at 14.28% provides adequate capital buffer for growth', type: 'info' },
        { icon: '⚡', text: 'NIM compression of 15bps QoQ due to rate cycle shift', type: 'warning' },
        { icon: '🔍', text: 'SME book growing at 18% CAGR — monitor asset quality in this segment', type: 'info' },
        { icon: '🎯', text: 'Cost-to-Income ratio improving but still above private peer average', type: 'warning' }
      ],
      anomalies: [
        { title: 'Divergent Signal: Market vs Fundamentals', detail: 'Stock price declined 4.2% despite strong Q3 results, suggesting market concerns about NIM outlook in falling rate environment.' },
        { title: 'Treasury Income Spike', detail: 'Unusually high treasury gains (₹4,200 Cr) in Q3 may not be sustainable. Core operating profit remains flat.' }
      ],
      conflicts: [
        { market: 'Bearish (RSI: 38)', news: 'Positive (4 of 5 articles)', fundamental: 'Strong (ROA: 1.04%)', summary: 'Market sentiment diverges from positive news and strong fundamentals' }
      ]
    },
    'HDFC': {
      summary: 'HDFC Bank continues to be the benchmark for Indian private banking post-merger. Industry-leading asset quality with GNPA at just 1.24%.',
      insights: [
        { icon: '🏆', text: 'Lowest GNPA (1.24%) among all major Indian banks', type: 'positive' },
        { icon: '📊', text: 'ROA at 2.03% — top quartile performance sustained over 5 years', type: 'positive' },
        { icon: '⚠️', text: 'CASA ratio declined to 38.15% post-merger — needs monitoring', type: 'warning' },
        { icon: '🔄', text: 'Post-merger integration on track, synergies expected to materialize by FY25', type: 'info' },
        { icon: '💡', text: 'Digital transaction volume up 35% YoY — best-in-class digital adoption', type: 'positive' }
      ],
      anomalies: [
        { title: 'CASA Ratio Below Threshold', detail: 'CASA ratio at 38.15% is below the historical average of 44%. Post-merger deposit integration is the key factor.' }
      ],
      conflicts: []
    },
    'PNB': {
      summary: 'PNB continues to face structural challenges with the highest GNPA among major banks at 5.73%. Asset quality remediation remains the top priority.',
      insights: [
        { icon: '🔴', text: 'GNPA at 5.73% — highest among top 10 Indian banks', type: 'critical' },
        { icon: '⚠️', text: 'ROA at 0.64% indicates weak profitability per unit of asset', type: 'warning' },
        { icon: '📉', text: 'Cost-to-Income at 56.42% — operational inefficiency persists', type: 'critical' },
        { icon: '🔄', text: 'GNPA improved from 9.76% two years ago — recovery trend intact', type: 'positive' },
        { icon: '🛡️', text: 'CRAR at 15.48% provides safety margin above regulatory minimum', type: 'info' }
      ],
      anomalies: [
        { title: 'High Slippage Ratio', detail: 'Fresh slippages to NPAs remain elevated at 2.1% of advances, significantly above private bank peers.' },
        { title: 'PCR Below Industry', detail: 'Provision coverage ratio at 82% is below peer average of 88%, indicating potential for more provisioning.' }
      ],
      conflicts: [
        { market: 'Neutral (RSI: 52)', news: 'Negative (fraud concerns)', fundamental: 'Weak (high GNPA)', summary: 'All signals align — structural weakness confirmed across market, news, and fundamentals' }
      ]
    }
  },

  // ── News Data ──────────────────────────────────────────
  NEWS: {
    'SBI': [
      { title: 'SBI Reports Record Quarterly Profit of ₹18,331 Crore in Q3', source: 'Economic Times', time: '2h ago', sentiment: 'POSITIVE', summary: 'Net interest income grew 5.2% YoY to ₹41,426 crore, driven by strong retail and SME loan growth.' },
      { title: 'SBI Plans ₹20,000 Crore Infrastructure Bond Issue', source: 'Bloomberg Quint', time: '5h ago', sentiment: 'NEUTRAL', summary: 'The bank aims to raise long-term funds for infrastructure lending. Expected to bolster the capital base.' },
      { title: 'RBI Flags Concerns Over PSU Banking Sector NPA Trends', source: 'Reuters', time: '1d ago', sentiment: 'RISK', summary: 'While SBI is relatively insulated, the overall PSU banking sector faces headwinds from agricultural loan defaults.' },
      { title: 'SBI Card Business Expansion Drives Fee Income Growth', source: 'Mint', time: '1d ago', sentiment: 'POSITIVE', summary: 'Credit card market share rose to 19.2%, with fee-based income growing 22% YoY.' },
      { title: 'SBI YONO App Crosses 75 Million Downloads', source: 'NDTV Profit', time: '2d ago', sentiment: 'POSITIVE', summary: 'Digital banking platform continues aggressive user acquisition with 3.2 million monthly active users.' }
    ],
    'HDFC': [
      { title: 'HDFC Bank Merger Integration Ahead of Schedule', source: 'Economic Times', time: '3h ago', sentiment: 'POSITIVE', summary: 'Technology platform consolidation completed for retail banking. Full integration expected by Q1 FY26.' },
      { title: 'HDFC Bank Raises FD Rates by 25bps on Select Tenures', source: 'Mint', time: '8h ago', sentiment: 'NEUTRAL', summary: 'Move aimed at boosting CASA ratio post-merger. Competitive rates to attract retail deposits.' },
      { title: 'Fitch Affirms HDFC Bank at AAA with Stable Outlook', source: 'Bloomberg', time: '1d ago', sentiment: 'POSITIVE', summary: 'Rating agency cites strong capitalization, diversified funding mix, and superior asset quality.' },
      { title: 'HDFC Bank Rural Push: 500 New Branches in Tier-3 Cities', source: 'Financial Express', time: '2d ago', sentiment: 'POSITIVE', summary: 'Expansion into semi-urban markets expected to drive deposit growth and financial inclusion mandate.' }
    ],
    'ICICI': [
      { title: 'ICICI Bank Q3 Profit Beats Estimates, Rises 23% YoY', source: 'Mint', time: '1h ago', sentiment: 'POSITIVE', summary: 'Robust core operating profit and strong retail deposit growth drove the massive earnings beat.' },
      { title: 'New Digital Mortgage Product Launched by ICICI', source: 'Economic Times', time: '5h ago', sentiment: 'POSITIVE', summary: 'Bank claims the new product will reduce home loan processing time to under 4 hours.' },
      { title: 'ICICI Secures Corporate Tie-up With Major Tech Giant', source: 'Reuters', time: '1d ago', sentiment: 'POSITIVE', summary: 'Strategic partnership expected to bring in billions of low-cost CASA deposits.' }
    ],
    'Axis': [
      { title: 'Axis Bank Completes Citi Consumer Business Integration', source: 'Bloomberg', time: '2h ago', sentiment: 'POSITIVE', summary: 'Management confirms margin expansion following the successful portfolio acquisition.' },
      { title: 'Axis Revises Upwards Credit Card Fees', source: 'Financial Express', time: '6h ago', sentiment: 'NEUTRAL', summary: 'Move aimed at protecting margins amidst rising deposit costs across the system.' },
      { title: 'Cyber Intrusion Attempt Thwarted at Axis Bank', source: 'NDTV', time: '1d ago', sentiment: 'RISK', summary: 'No data compromised, but highlights the intense digital threat landscape banks face.' }
    ],
    'Kotak': [
      { title: 'Kotak Mahindra Announces Management Restructuring', source: 'Economic Times', time: '4h ago', sentiment: 'NEUTRAL', summary: 'New retail banking heads appointed following recent departures in upper management.' },
      { title: 'RBI Lifts Specific Digital Onboarding Curbs on Kotak', source: 'Mint', time: '1d ago', sentiment: 'POSITIVE', summary: 'Bank can resume issuing fresh credit cards and onboarding customers through digital channels.' },
      { title: 'Kotak Unveils New High-Net-Worth Advisory Wing', source: 'Reuters', time: '2d ago', sentiment: 'POSITIVE', summary: 'Dedicated wealth management push to capitalize on India\'s rising ultra-rich population.' }
    ],
    'BoB': [
      { title: 'Bank of Baroda Sees Rapid Decline in Rural NPAs', source: 'Mint', time: '3h ago', sentiment: 'POSITIVE', summary: 'Better monsoon and targeted loan recovery drives dramatically improved asset quality.' },
      { title: 'BoB App Drops to 3.2 Stars Amid User Complaints', source: 'TechCrunch', time: '1d ago', sentiment: 'NEGATIVE', summary: 'Digital banking application facing severe downtime and login issues.' },
      { title: 'International Operations Propel BoB Topline', source: 'Economic Times', time: '2d ago', sentiment: 'POSITIVE', summary: 'Gulf and UK branches report 35% higher operating margins than domestic book.' }
    ],
    'PNB': [
      { title: 'PNB NPAs Remain Elevated Despite Recovery Efforts', source: 'Economic Times', time: '4h ago', sentiment: 'NEGATIVE', summary: 'GNPA at 5.73% continues to be the highest among major banks. Fresh slippages from MSME sector are concerning.' },
      { title: 'PNB Board Approves ₹5,000 Crore QIP to Bolster Capital', source: 'Mint', time: '1d ago', sentiment: 'NEUTRAL', summary: 'Capital raise aimed at strengthening Tier-1 capital. Current CRAR of 15.48% still above regulatory minimum.' },
      { title: 'Moody\'s Downgrades Outlook on PNB from Stable to Negative', source: 'Reuters', time: '2d ago', sentiment: 'NEGATIVE', summary: 'Concerns over asset quality deterioration and weak profitability metrics prompted the outlook revision.' },
      { title: 'PNB Digital Transformation: AI-Based Loan Processing Goes Live', source: 'NDTV Profit', time: '3d ago', sentiment: 'POSITIVE', summary: 'New AI system reduces retail loan processing time by 60%. Expected to drive operational efficiency improvements.' }
    ],
    'Canara': [
      { title: 'Canara Bank Consolidates IT Infrastructure', source: 'Economic Times', time: '5h ago', sentiment: 'NEUTRAL', summary: 'Expected to save ₹1,500 Cr annually post full deployment.' },
      { title: 'Stable Dividends Announced by Canara Board', source: 'Bloomberg', time: '1d ago', sentiment: 'POSITIVE', summary: 'Payout ratio maintained at 20%, inline with conservative capital distribution policy.' },
      { title: 'Regional Exposure Leads to Marginal SME Stress for Canara', source: 'Reuters', time: '2d ago', sentiment: 'RISK', summary: 'Southern state SME portfolios showing early signs of 30-day delinquencies.' }
    ],
    'IndusInd': [
      { title: 'IndusInd Microfinance Portfolio Demonstrates Resilience', source: 'Mint', time: '2h ago', sentiment: 'POSITIVE', summary: 'Despite industry headwinds, MFI collection efficiency stands strong at 99.2%.' },
      { title: 'IndusInd Target Price Downgraded by Foreign Brokerage', source: 'Financial Express', time: '1d ago', sentiment: 'NEGATIVE', summary: 'Concerns cited regarding the sluggish pace of CASA deposit accretion.' },
      { title: 'Pioneer Banking Segment Reaches $10B AUM', source: 'Economic Times', time: '2d ago', sentiment: 'POSITIVE', summary: 'High-net-worth franchise grows aggressively, doubling in size over 3 years.' }
    ],
    'YES Bank': [
      { title: 'YES Bank Successfully Offloads Final NPA Tranche to ARC', source: 'Economic Times', time: '1h ago', sentiment: 'POSITIVE', summary: 'Bank finally cleans up legacy stress, clearing path for structural margin improvements.' },
      { title: 'Significant Stake Sale Blocked by Promoters', source: 'Bloomberg', time: '15h ago', sentiment: 'NEGATIVE', summary: 'Proposed equity dilution stalled due to disagreements on valuation metrics.' },
      { title: 'YES Bank Launches "Future Ready" Digital Savings Account', source: 'Mint', time: '1d ago', sentiment: 'POSITIVE', summary: 'Aggressive marketing campaign aims to rebuild core retail deposit base.' }
    ]
  },

  // ── Stock Data Generator ───────────────────────────────
  generateStockData(bank, days = 250) {
    const basePrices = {
      'SBI': 1018, 'HDFC': 1445, 'ICICI': 1085, 'Axis': 1050, 'Kotak': 1760,
      'BoB': 275, 'PNB': 128, 'Canara': 118, 'IndusInd': 1480, 'YES Bank': 26
    };

    const volatilities = {
      'SBI': 0.015, 'HDFC': 0.012, 'ICICI': 0.014, 'Axis': 0.016, 'Kotak': 0.015,
      'BoB': 0.022, 'PNB': 0.025, 'Canara': 0.023, 'IndusInd': 0.021, 'YES Bank': 0.030
    };

    const base = basePrices[bank] || 500;
    const vol = volatilities[bank] || 0.02;
    const data = [];
    let price = base;

    const now = new Date();
    for (let i = days; i >= 0; i--) {
      const date = new Date(now);
      date.setDate(date.getDate() - i);
      if (date.getDay() === 0 || date.getDay() === 6) continue;

      const change = (Math.random() - 0.48) * vol * price;
      price += change;
      price = Math.max(price * 0.5, price);

      const high = price * (1 + Math.random() * 0.015);
      const low = price * (1 - Math.random() * 0.015);
      const open = price + (Math.random() - 0.5) * vol * price * 0.5;
      const volume = Math.floor(5000000 + Math.random() * 15000000);

      data.push({
        date: date.toISOString().split('T')[0],
        open: +open.toFixed(2),
        high: +high.toFixed(2),
        low: +low.toFixed(2),
        close: +price.toFixed(2),
        volume
      });
    }
    return data;
  },

  // ── Technical Indicators ───────────────────────────────
  computeSMA(data, period) {
    const sma = [];
    for (let i = 0; i < data.length; i++) {
      if (i < period - 1) { sma.push(null); continue; }
      let sum = 0;
      for (let j = i - period + 1; j <= i; j++) sum += data[j].close;
      sma.push(+(sum / period).toFixed(2));
    }
    return sma;
  },

  computeRSI(data, period = 14) {
    const rsi = [];
    for (let i = 0; i < data.length; i++) {
      if (i < period) { rsi.push(null); continue; }
      let gains = 0, losses = 0;
      for (let j = i - period + 1; j <= i; j++) {
        const diff = data[j].close - data[j - 1].close;
        if (diff > 0) gains += diff; else losses -= diff;
      }
      const avgGain = gains / period;
      const avgLoss = losses / period;
      const rs = avgLoss === 0 ? 100 : avgGain / avgLoss;
      rsi.push(+(100 - 100 / (1 + rs)).toFixed(2));
    }
    return rsi;
  },

  computeBollinger(data, period = 20, multiplier = 2) {
    const upper = [], lower = [], middle = [];
    for (let i = 0; i < data.length; i++) {
      if (i < period - 1) { upper.push(null); lower.push(null); middle.push(null); continue; }
      let sum = 0;
      for (let j = i - period + 1; j <= i; j++) sum += data[j].close;
      const mean = sum / period;
      let variance = 0;
      for (let j = i - period + 1; j <= i; j++) variance += Math.pow(data[j].close - mean, 2);
      const std = Math.sqrt(variance / period);
      middle.push(+mean.toFixed(2));
      upper.push(+(mean + multiplier * std).toFixed(2));
      lower.push(+(mean - multiplier * std).toFixed(2));
    }
    return { upper, middle, lower };
  },

  // ── Scenario Definitions ───────────────────────────────
  SCENARIOS: {
    rate_hike: {
      name: 'Interest Rate Hike', description: 'RBI increases repo rate by 50bps', icon: '📈',
      impacts: { NIM: { direction: 'up', magnitude: 0.15 }, GNPA: { direction: 'up', magnitude: 0.08 }, ROA: { direction: 'mixed', magnitude: 0.05 }, CASA: { direction: 'down', magnitude: 0.03 } }
    },
    rate_cut: {
      name: 'Interest Rate Cut', description: 'RBI decreases repo rate by 50bps', icon: '📉',
      impacts: { NIM: { direction: 'down', magnitude: 0.12 }, GNPA: { direction: 'down', magnitude: 0.05 }, ROA: { direction: 'up', magnitude: 0.04 }, CASA: { direction: 'up', magnitude: 0.02 } }
    },
    market_crash: {
      name: 'Market Crash (-20%)', description: 'Broad market decline of 20%', icon: '💥',
      impacts: { ROA: { direction: 'down', magnitude: 0.15 }, ROE: { direction: 'down', magnitude: 0.20 }, GNPA: { direction: 'up', magnitude: 0.15 }, CRAR: { direction: 'down', magnitude: 0.05 } }
    },
    inflation_spike: {
      name: 'Inflation Spike (+3%)', description: 'CPI inflation rises above 7%', icon: '🔥',
      impacts: { NIM: { direction: 'up', magnitude: 0.08 }, GNPA: { direction: 'up', magnitude: 0.10 }, Cost_to_Income: { direction: 'up', magnitude: 0.06 }, ROA: { direction: 'down', magnitude: 0.06 } }
    },
    credit_tightening: {
      name: 'Credit Tightening', description: 'RBI tightens lending norms', icon: '🔒',
      impacts: { GNPA: { direction: 'down', magnitude: 0.08 }, NIM: { direction: 'down', magnitude: 0.05 }, ROE: { direction: 'down', magnitude: 0.10 } }
    }
  },

  BANK_SENSITIVITY: {
    'SBI':      { type: 'Public Large', rate_sens: 0.8, market_sens: 0.6, credit_sens: 0.7 },
    'HDFC':     { type: 'Private Large', rate_sens: 0.5, market_sens: 0.7, credit_sens: 0.4 },
    'ICICI':    { type: 'Private Large', rate_sens: 0.5, market_sens: 0.8, credit_sens: 0.5 },
    'Axis':     { type: 'Private Large', rate_sens: 0.6, market_sens: 0.7, credit_sens: 0.5 },
    'Kotak':    { type: 'Private Mid', rate_sens: 0.4, market_sens: 0.6, credit_sens: 0.3 },
    'BoB':      { type: 'Public Large', rate_sens: 0.9, market_sens: 0.5, credit_sens: 0.8 },
    'PNB':      { type: 'Public Large', rate_sens: 0.9, market_sens: 0.5, credit_sens: 0.9 },
    'Canara':   { type: 'Public Large', rate_sens: 0.85, market_sens: 0.5, credit_sens: 0.8 },
    'IndusInd': { type: 'Private Mid', rate_sens: 0.6, market_sens: 0.8, credit_sens: 0.6 },
    'YES Bank': { type: 'Private Weak', rate_sens: 0.7, market_sens: 0.9, credit_sens: 0.9 }
  },

  // ── Scenario Simulator ────────────────────────────────
  simulateScenario(scenarioId, intensity = 1.0) {
    const scenario = this.SCENARIOS[scenarioId];
    if (!scenario) return {};

    const results = {};
    for (const bank of this.BANK_LIST) {
      const metrics = this.BANK_METRICS[bank];
      const sensitivity = this.BANK_SENSITIVITY[bank] || { rate_sens: 0.5, market_sens: 0.5, credit_sens: 0.5 };

      let bankSens = scenarioId.includes('rate') ? sensitivity.rate_sens :
                     scenarioId.includes('market') || scenarioId.includes('crash') ? sensitivity.market_sens :
                     sensitivity.credit_sens;

      const metricImpacts = {};
      let overallRiskChange = 0;

      for (const [metric, impact] of Object.entries(scenario.impacts)) {
        const currentVal = metrics[metric] || 0;
        if (currentVal === 0) continue;

        const magnitude = impact.magnitude * bankSens * intensity;
        let changePct, projected;

        if (impact.direction === 'up') {
          projected = currentVal * (1 + magnitude);
          changePct = magnitude * 100;
        } else if (impact.direction === 'down') {
          projected = currentVal * (1 - magnitude);
          changePct = -magnitude * 100;
        } else {
          projected = currentVal * (1 + magnitude * 0.3);
          changePct = magnitude * 0.3 * 100;
        }

        if (['GNPA', 'NNPA', 'Cost_to_Income'].includes(metric) && changePct > 0) overallRiskChange += Math.abs(changePct) * 0.3;
        else if (['ROA', 'ROE', 'CRAR', 'NIM'].includes(metric) && changePct < 0) overallRiskChange += Math.abs(changePct) * 0.2;

        metricImpacts[metric] = {
          current: +currentVal.toFixed(2),
          projected: +projected.toFixed(2),
          change_pct: +changePct.toFixed(1),
          direction: changePct > 0 ? '↑' : '↓'
        };
      }

      const riskImpact = overallRiskChange > 5 ? 'HIGH' : overallRiskChange > 2 ? 'MEDIUM' : 'LOW';

      results[bank] = {
        bank, bank_type: sensitivity.type,
        sensitivity: bankSens, metric_impacts: metricImpacts,
        overall_risk_change: +overallRiskChange.toFixed(1), risk_impact: riskImpact
      };
    }

    return Object.fromEntries(Object.entries(results).sort((a, b) => b[1].overall_risk_change - a[1].overall_risk_change));
  },

  // ── RAG Mock Answers ───────────────────────────────────
  RAG_ANSWERS: {
    'What was SBI\'s ROA in FY2023?': {
      answer: 'SBI\'s Return on Assets (ROA) in FY2023 was <strong>0.96%</strong>, marking a significant improvement from 0.67% in FY2022. This 43% year-over-year improvement was driven by strong net interest income growth and improved asset quality. The bank has maintained an upward trajectory in ROA over the past 4 years, reflecting the success of its asset quality cleanup and operational efficiency programs.',
      sources: [
        { bank: 'SBI', year: 2023, file: 'SBI_Annual_Report_2023.pdf', relevance: 0.94, preview: '...Return on Assets improved to 0.96% in FY2023 compared to 0.67% in FY2022, primarily due to higher net interest income...' },
        { bank: 'SBI', year: 2023, file: 'SBI_Quarterly_Results_Q4.pdf', relevance: 0.87, preview: '...Annualized ROA for Q4 FY2023 stood at 1.04%, indicating further acceleration in profitability...' },
        { bank: 'SBI', year: 2022, file: 'SBI_Annual_Report_2022.pdf', relevance: 0.72, preview: '...ROA of 0.67% for FY2022 reflects the bank\'s recovery from pandemic-era provisioning...' }
      ]
    },
    'default': {
      answer: 'Based on the indexed financial documents, the analysis suggests strong overall performance across key metrics. Indian banking sector continues to show resilience with improving asset quality and profitability metrics across most institutions.',
      sources: [
        { bank: 'Multiple', year: 2024, file: 'Banking_Sector_Overview.pdf', relevance: 0.82, preview: '...Overall banking sector net interest margin improved to 3.5% in FY2024...' },
        { bank: 'RBI', year: 2024, file: 'Financial_Stability_Report.pdf', relevance: 0.76, preview: '...Gross NPA ratio of scheduled commercial banks declined to 3.2% in March 2024...' }
      ]
    }
  },

  // ── Metric Tooltips ────────────────────────────────────
  METRIC_TOOLTIPS: {
    ROA: 'Return on Assets — measures how efficiently a bank uses its assets to generate profit',
    ROE: 'Return on Equity — measures profitability relative to shareholders\' equity',
    GNPA: 'Gross Non-Performing Assets — percentage of total loans that are classified as non-performing',
    NNPA: 'Net Non-Performing Assets — NPAs after deducting provisions from gross NPAs',
    CRAR: 'Capital to Risk-weighted Assets Ratio — measures bank\'s capital adequacy',
    NIM: 'Net Interest Margin — difference between interest earned and interest paid as % of assets',
    CASA: 'Current Account Savings Account ratio — low-cost deposit ratio',
    Cost_to_Income: 'Operating expenses as a percentage of operating income — lower is better'
  }
};
