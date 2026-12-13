/* ==========================================================================
   RailRiskAI — Interactive Dashboard Engine (dashboard.js)
   Radial Meter, Mini SHAP Impact Bars, Connected 3-Period Forecast, Threshold Bands
   ========================================================================== */

let activeTrainNumber = "12013";
let historicalChartInstance = null;
let riskDonutChartInstance = null;
let forecastTrendChartInstance = null;

document.addEventListener("DOMContentLoaded", () => {
  fetchSummarySnapshot();
  initRouteSelector();
  initTrainSearch();
  initFormListeners();
  initCharts(activeTrainNumber);
  runPrediction();
});

// --- 1. Summary Snapshot ---
function fetchSummarySnapshot() {
  fetch('/api/route-status')
    .then(res => res.json())
    .then(data => {
      if (data.summary) {
        document.getElementById("cntHighRisk").textContent = data.summary.high_risk || 0;
        document.getElementById("cntElevated").textContent = data.summary.elevated || 0;
        document.getElementById("cntModerate").textContent = data.summary.moderate || 0;
        document.getElementById("cntLowRisk").textContent = data.summary.low_risk || 0;
      }
    })
    .catch(err => console.error("Error fetching status summary:", err));
}

// --- 2. Route Card Selector ---
function initRouteSelector() {
  const routeCards = document.querySelectorAll(".route-card");
  routeCards.forEach(card => {
    card.addEventListener("click", () => {
      routeCards.forEach(c => c.classList.remove("selected", "glow-emerald", "glow-amber", "glow-orange", "glow-red"));
      
      const trainNum = card.getAttribute("data-train-number");
      activeTrainNumber = trainNum;

      card.classList.add("selected");
      selectTrainByNumber(trainNum, card);
    });
  });
}

function selectTrainByNumber(trainNum, cardEl) {
  if (!cardEl) {
    cardEl = document.querySelector(`.route-card[data-train-number="${trainNum}"]`);
  }
  if (!cardEl) return;

  const tName = cardEl.getAttribute("data-train-name");
  const cat = cardEl.getAttribute("data-category");
  const track = cardEl.getAttribute("data-track-type");
  const junc = cardEl.getAttribute("data-junctions");
  const ontime = cardEl.getAttribute("data-ontime");
  const desc = cardEl.getAttribute("data-desc");

  // Update Detail Panel
  document.getElementById("detailCategoryBadge").textContent = cat + " Corridor";
  document.getElementById("detailRouteTitle").textContent = `${tName} (#${trainNum})`;
  document.getElementById("detailOntimeVal").textContent = `${ontime}%`;
  document.getElementById("detailTrackVal").textContent = track;
  document.getElementById("detailJunctionVal").textContent = `${junc} Stations`;
  document.getElementById("detailRiskDesc").textContent = desc;

  // Update Search Input
  const searchInput = document.getElementById("paramTrainSearch");
  if (searchInput) searchInput.value = `#${trainNum} — ${tName}`;

  // Synchronize Form Fields
  document.getElementById("paramTrackType").value = track;
  document.getElementById("paramJunctions").value = junc;
  document.getElementById("paramOntime").value = ontime;
  document.getElementById("ontimeValDisplay").textContent = `${ontime}%`;

  document.getElementById("chkFog").checked = cat.includes("Fog");
  document.getElementById("chkMonsoon").checked = cat.includes("Monsoon");
  document.getElementById("chkFestival").checked = cat.includes("Festival");

  runPrediction();
  updateCharts(trainNum);
}

// --- 3. Search Autocomplete ---
function initTrainSearch() {
  const input = document.getElementById("paramTrainSearch");
  const dropdown = document.getElementById("searchDropdown");
  if (!input || !dropdown) return;

  input.addEventListener("focus", () => dropdown.classList.add("show"));
  
  document.addEventListener("click", (e) => {
    if (!input.contains(e.target) && !dropdown.contains(e.target)) {
      dropdown.classList.remove("show");
    }
  });

  input.addEventListener("input", (e) => {
    const q = e.target.value.toLowerCase().trim();
    const items = dropdown.querySelectorAll(".search-item");
    dropdown.classList.add("show");

    items.forEach(item => {
      const text = item.textContent.toLowerCase();
      if (text.includes(q)) {
        item.style.display = "flex";
      } else {
        item.style.display = "none";
      }
    });
  });

  const items = dropdown.querySelectorAll(".search-item");
  items.forEach(item => {
    item.addEventListener("click", () => {
      const trainNum = item.getAttribute("data-train-number");
      activeTrainNumber = trainNum;
      dropdown.classList.remove("show");
      selectTrainByNumber(trainNum, null);
    });
  });
}

// --- 4. Form Listeners ---
function initFormListeners() {
  const rangeInput = document.getElementById("paramOntime");
  if (rangeInput) {
    rangeInput.addEventListener("input", (e) => {
      document.getElementById("ontimeValDisplay").textContent = `${e.target.value}%`;
    });
  }

  const btnPredict = document.getElementById("btnPredict");
  if (btnPredict) {
    btnPredict.addEventListener("click", () => runPrediction());
  }

  ["paramMonth", "paramDayOfWeek", "paramTrackType", "paramJunctions", "chkFog", "chkMonsoon", "chkFestival"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener("change", () => runPrediction());
  });
}

// --- 5. Prediction API Call & Dynamic Outcome Render ---
function runPrediction() {
  const shimmer = document.getElementById("shimmerLoader");
  const realView = document.getElementById("realPredictionView");

  if (shimmer && realView) {
    shimmer.style.display = "flex";
    realView.style.opacity = "0.2";
  }

  const payload = {
    route: activeTrainNumber,
    month: parseInt(document.getElementById("paramMonth").value),
    day_of_week: parseInt(document.getElementById("paramDayOfWeek").value),
    track_type: document.getElementById("paramTrackType").value,
    junction_count: parseInt(document.getElementById("paramJunctions").value),
    historical_ontime_pct: parseFloat(document.getElementById("paramOntime").value),
    is_fog_season: document.getElementById("chkFog").checked ? 1 : 0,
    is_monsoon_season: document.getElementById("chkMonsoon").checked ? 1 : 0,
    is_festival_window: document.getElementById("chkFestival").checked ? 1 : 0
  };

  const startT = performance.now();

  fetch('/api/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
    .then(res => res.json())
    .then(data => {
      const elapsed = Math.round(performance.now() - startT);
      setTimeout(() => {
        if (shimmer && realView) {
          shimmer.style.display = "none";
          realView.style.opacity = "1";
        }
        renderPredictionOutcome(data, elapsed);
      }, 150);
    })
    .catch(err => {
      console.error("Prediction Error:", err);
      if (shimmer && realView) {
        shimmer.style.display = "none";
        realView.style.opacity = "1";
      }
    });
}

function renderPredictionOutcome(data, fetchTimeMs) {
  const cardEl = document.getElementById("predictionResultCard");
  const badgeEl = document.getElementById("resultBadge");
  const confEl = document.getElementById("resultConfidence");
  const rangeEl = document.getElementById("resultDelayRange");
  const advisoryBanner = document.getElementById("resultAdvisoryBanner");
  const advisoryText = document.getElementById("resultAdvisoryText");
  const modelBadge = document.getElementById("bestModelBadge");
  const timerEl = document.getElementById("resultTimeMs");
  const driversContainer = document.getElementById("resultTopDrivers");
  const fillArc = document.getElementById("radialFillArc");

  const clsId = data.risk_category_id;
  const color = data.color;

  // Dynamic risk card glow
  cardEl.classList.remove("glow-emerald", "glow-amber", "glow-orange", "glow-red");
  const glowMap = { 0: "glow-emerald", 1: "glow-amber", 2: "glow-orange", 3: "glow-red" };
  if (glowMap[clsId]) cardEl.classList.add(glowMap[clsId]);

  // Scale pop animated badge
  badgeEl.className = "badge scale-pop";
  const badgeClassMap = { 0: "badge-on-time", 1: "badge-minor-delay", 2: "badge-major-delay", 3: "badge-cancelled" };
  badgeEl.classList.add(badgeClassMap[clsId] || "badge-major-delay");
  badgeEl.textContent = data.risk_category.toUpperCase();

  // Text values
  confEl.textContent = `${data.confidence_pct}%`;
  rangeEl.textContent = data.estimated_delay_range;
  rangeEl.style.color = color;
  modelBadge.textContent = `(Evaluated via ${data.best_model_used})`;
  timerEl.textContent = `${data.response_time_ms || fetchTimeMs}ms`;

  // Advisory Banner
  advisoryText.textContent = data.advisory_text;
  const bgMap = { 0: "var(--emerald-bg)", 1: "var(--amber-bg)", 2: "var(--orange-bg)", 3: "var(--red-bg)" };
  advisoryBanner.style.background = bgMap[clsId] || "var(--orange-bg)";
  advisoryBanner.style.borderColor = `${color}50`;

  // Radial Meter Arc Animation
  if (fillArc) {
    const strokeDash = 565;
    const offset = strokeDash - (strokeDash * (data.confidence_pct / 100));
    fillArc.style.stroke = color;
    fillArc.style.strokeDashoffset = offset;
  }

  // Render Mini SHAP Horizontal Driver Impact Bars
  driversContainer.innerHTML = "";
  if (data.top_drivers && data.top_drivers.length > 0) {
    data.top_drivers.forEach(d => {
      const pctMatch = d.impact.match(/([0-9.]+)%/);
      const pctVal = pctMatch ? parseFloat(pctMatch[1]) : 20;

      const item = document.createElement("div");
      item.className = "shap-bar-item";
      
      const barColorClass = d.level === 'high' ? 'red' : (d.level === 'medium' ? 'orange' : 'emerald');
      
      item.innerHTML = `
        <div class="shap-bar-row">
          <span>${d.feature}</span>
          <span style="color: ${d.level === 'high' ? 'var(--accent-red)' : 'var(--accent-amber)'};">${d.impact}</span>
        </div>
        <div class="shap-bar-track">
          <div class="shap-bar-fill ${barColorClass}" style="width: ${Math.min(pctVal * 2.2, 100)}%;"></div>
        </div>
      `;
      driversContainer.appendChild(item);
    });
  }

  // Render Connected 3-Period Forecast Trend Line
  renderForecastTrendChart(data.confidence_pct, clsId);
}

// --- 6. Connected 3-Period Disruption Forecast Chart ---
function renderForecastTrendChart(confidencePct, clsId) {
  const ctx = document.getElementById("forecastTrendChart");
  if (!ctx) return;

  if (forecastTrendChartInstance) forecastTrendChartInstance.destroy();

  // Trajectory simulation
  const todayVal = confidencePct;
  const tomorrowVal = Math.min(99, Math.max(10, todayVal + (clsId >= 2 ? 8 : -5)));
  const day2Val = Math.min(99, Math.max(10, tomorrowVal + (clsId >= 2 ? -12 : -8)));

  const chartColor = clsId === 3 ? '#F87171' : (clsId === 2 ? '#FB923C' : (clsId === 1 ? '#FBBF24' : '#34D399'));

  forecastTrendChartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: ['Today (Dep)', 'Tomorrow', 'Day +2'],
      datasets: [{
        label: 'Risk % Trajectory',
        data: [todayVal, tomorrowVal, day2Val],
        borderColor: chartColor,
        backgroundColor: `${chartColor}20`,
        borderWidth: 2.5,
        fill: true,
        tension: 0.35,
        pointRadius: 4,
        pointBackgroundColor: chartColor
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#94A3B8', font: { size: 10 } } },
        y: {
          min: 0,
          max: 100,
          grid: { color: 'rgba(148, 163, 184, 0.08)' },
          ticks: { color: '#94A3B8', callback: v => `${v}%`, font: { size: 10 } }
        }
      }
    }
  });
}

// --- 7. Historical Analytics Line Chart with Threshold Bands ---
function initCharts(trainNum) {
  const pills = document.querySelectorAll("#chartRouteToggles .badge");
  pills.forEach(p => {
    p.addEventListener("click", () => {
      pills.forEach(pl => pl.classList.remove("badge-primary"));
      p.classList.add("badge-primary");
      const selectedNum = p.getAttribute("data-train-number");
      updateCharts(selectedNum);
    });
  });

  updateCharts(trainNum);
  renderRiskDonutChart();
}

function updateCharts(trainNum) {
  fetch(`/api/historical/${trainNum}`)
    .then(res => res.json())
    .then(data => renderHistoricalLineChart(data))
    .catch(err => console.error("Chart error:", err));
}

function renderHistoricalLineChart(data) {
  const ctx = document.getElementById("historicalDelayChart");
  if (!ctx) return;

  if (historicalChartInstance) historicalChartInstance.destroy();

  historicalChartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: data.labels,
      datasets: [
        {
          label: 'Avg Delay (Mins)',
          data: data.avg_delays,
          borderColor: '#6366F1',
          backgroundColor: 'rgba(99, 102, 241, 0.15)',
          borderWidth: 3,
          fill: true,
          tension: 0.35,
          pointBackgroundColor: '#22D3EE',
          pointRadius: 4
        },
        {
          label: 'Major Delay Threshold (60m)',
          data: Array(data.labels.length).fill(60),
          borderColor: '#F87171',
          borderWidth: 2,
          borderDash: [6, 6],
          fill: false,
          pointRadius: 0
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#94A3B8', font: { family: 'Inter' } } },
        tooltip: { backgroundColor: '#10182B', titleColor: '#6366F1', bodyColor: '#F1F5F9' }
      },
      scales: {
        x: { grid: { color: 'rgba(148, 163, 184, 0.1)' }, ticks: { color: '#94A3B8' } },
        y: { grid: { color: 'rgba(148, 163, 184, 0.1)' }, ticks: { color: '#94A3B8' } }
      }
    }
  });
}

function renderRiskDonutChart() {
  const ctx = document.getElementById("riskDistributionChart");
  if (!ctx) return;

  if (riskDonutChartInstance) riskDonutChartInstance.destroy();

  riskDonutChartInstance = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['On Time', 'Minor Delay', 'Major Delay', 'Likely Cancelled'],
      datasets: [{
        data: [60, 28, 8, 4],
        backgroundColor: ['#34D399', '#FBBF24', '#FB923C', '#F87171'],
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'bottom', labels: { color: '#94A3B8', font: { family: 'Inter' } } }
      }
    }
  });
}
