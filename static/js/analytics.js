/* ==========================================================================
   RailRiskAI — Operational Analytics Engine (analytics.js)
   Fetches /api/analytics and renders 4 Chart.js analytics deep dive charts
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  fetch('/api/analytics')
    .then(res => res.json())
    .then(data => {
      renderCategoryDelayChart(data.category_avg_delay);
      renderMonthlyDelayChart(data.monthly_avg_delay);
      renderTrackTypeChart(data.track_type_delay);
      renderJunctionDelayChart(data.junction_delay);
    })
    .catch(err => console.error("Analytics fetch error:", err));
});

// 1. Average Delay by Disruption Category
function renderCategoryDelayChart(catData) {
  const ctx = document.getElementById("categoryDelayChart");
  if (!ctx || !catData) return;

  const labels = Object.keys(catData);
  const values = Object.values(catData);

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Avg Delay (Mins)',
        data: values,
        backgroundColor: [
          '#FBBF24', // Fog
          '#22D3EE', // Monsoon
          '#F87171', // Festival
          '#34D399'  // Congestion
        ],
        borderRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#94A3B8' } },
        y: { grid: { color: 'rgba(148, 163, 184, 0.1)' }, ticks: { color: '#94A3B8' } }
      }
    }
  });
}

// 2. Monthly Seasonality Delay
function renderMonthlyDelayChart(monthData) {
  const ctx = document.getElementById("monthlyDelayChart");
  if (!ctx || !monthData) return;

  const labels = Object.keys(monthData);
  const values = Object.values(monthData);

  new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [{
        label: 'Fleet Avg Delay (Mins)',
        data: values,
        borderColor: '#22D3EE',
        backgroundColor: 'rgba(34, 211, 238, 0.12)',
        borderWidth: 3,
        fill: true,
        tension: 0.35
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: 'rgba(148, 163, 184, 0.1)' }, ticks: { color: '#94A3B8' } },
        y: { grid: { color: 'rgba(148, 163, 184, 0.1)' }, ticks: { color: '#94A3B8' } }
      }
    }
  });
}

// 3. Single vs Double Track Delay
function renderTrackTypeChart(trackData) {
  const ctx = document.getElementById("trackTypeChart");
  if (!ctx || !trackData) return;

  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: Object.keys(trackData),
      datasets: [{
        data: Object.values(trackData),
        backgroundColor: ['#F87171', '#22D3EE'],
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

// 4. Junction Station Count vs Delay
function renderJunctionDelayChart(juncData) {
  const ctx = document.getElementById("junctionDelayChart");
  if (!ctx || !juncData) return;

  const labels = Object.keys(juncData).map(k => `${k} Junctions`);
  const values = Object.values(juncData);

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Avg Delay (Mins)',
        data: values,
        backgroundColor: '#6366F1',
        borderRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#94A3B8' } },
        y: { grid: { color: 'rgba(148, 163, 184, 0.1)' }, ticks: { color: '#94A3B8' } }
      }
    }
  });
}
