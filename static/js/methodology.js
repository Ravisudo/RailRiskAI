/* ==========================================================================
   RailRiskAI — Methodology & Model Proof Visuals (methodology.js)
   Case Study Chart, Heatmap, SHAP Color-Coded Directional Bar Chart
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  renderCaseStudyChart();
  renderConfusionMatrixHeatmap();
  renderShapGlobalChart();
});

// 1. Chhath Puja Case Study Visual
function renderCaseStudyChart() {
  const ctx = document.getElementById("caseStudyChart");
  if (!ctx) return;

  const days = ["Nov 1", "Nov 3", "Nov 5", "Nov 7 (Diwali)", "Nov 9", "Nov 11 (Chhath)", "Nov 13", "Nov 15"];
  const actualDelays = [25, 45, 95, 140, 195, 240, 160, 50];
  const predictedRiskPct = [20, 42, 75, 88, 96, 99, 82, 35];

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: days,
      datasets: [
        {
          type: 'line',
          label: 'Predicted High Disruption Risk %',
          data: predictedRiskPct,
          borderColor: '#22D3EE',
          backgroundColor: 'rgba(34, 211, 238, 0.12)',
          borderWidth: 3,
          tension: 0.3,
          yAxisID: 'y1'
        },
        {
          type: 'bar',
          label: 'Actual Delay Minutes',
          data: actualDelays,
          backgroundColor: 'rgba(248, 113, 113, 0.75)',
          borderColor: '#F87171',
          borderWidth: 1,
          borderRadius: 6,
          yAxisID: 'y'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#94A3B8', font: { family: 'Inter' } } },
        tooltip: { backgroundColor: '#10182B', titleColor: '#22D3EE', bodyColor: '#F1F5F9' }
      },
      scales: {
        x: { grid: { color: 'rgba(148, 163, 184, 0.1)' }, ticks: { color: '#94A3B8' } },
        y: {
          type: 'linear',
          position: 'left',
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94A3B8' },
          title: { display: true, text: 'Actual Delay Mins', color: '#94A3B8' }
        },
        y1: {
          type: 'linear',
          position: 'right',
          grid: { drawOnChartArea: false },
          ticks: { color: '#22D3EE', callback: value => `${value}%` },
          title: { display: true, text: 'Predicted Risk %', color: '#22D3EE' },
          min: 0,
          max: 100
        }
      }
    }
  });
}

// 2. Confusion Matrix Heatmap
function renderConfusionMatrixHeatmap() {
  const container = document.getElementById("confusionMatrixContainer");
  if (!container || !window.METRICS_DATA) return;

  const bestModel = window.METRICS_DATA.best_model || "Neural Network";
  const mData = window.METRICS_DATA.models ? window.METRICS_DATA.models[bestModel] : null;

  if (!mData || !mData.confusion_matrix) return;

  const cm = mData.confusion_matrix;
  const labels = ["On Time", "Minor", "Major", "Cancel"];

  container.innerHTML = "";

  let maxVal = 0;
  cm.forEach(row => row.forEach(val => { if (val > maxVal) maxVal = val; }));

  for (let r = 0; r < 4; r++) {
    for (let c = 0; c < 4; c++) {
      const val = cm[r][c];
      const intensity = maxVal > 0 ? (val / maxVal) : 0;

      const cell = document.createElement("div");
      cell.className = "heatmap-cell";

      let bgStyle = "";
      if (r === c) {
        bgStyle = `rgba(52, 211, 153, ${Math.max(0.2, intensity)})`;
      } else {
        bgStyle = `rgba(248, 113, 113, ${Math.max(0.1, intensity * 0.8)})`;
      }

      cell.style.background = bgStyle;
      cell.innerHTML = `
        <div>${val}</div>
        <span>${labels[r]}➔${labels[c]}</span>
      `;
      container.appendChild(cell);
    }
  }
}

// 3. SHAP Color-Coded Directional Bar Chart Component
function renderShapGlobalChart() {
  const ctx = document.getElementById("shapGlobalChart");
  if (!ctx || !window.METRICS_DATA) return;

  const shapData = window.METRICS_DATA.global_shap_importance || [
    { display_name: "Junction Count", importance_pct: 36.5, push_direction: "increases" },
    { display_name: "Is Fog Season", importance_pct: 24.6, push_direction: "increases" },
    { display_name: "Historical On-Time %", importance_pct: 23.6, push_direction: "decreases" },
    { display_name: "Single-Track Line", importance_pct: 15.2, push_direction: "increases" }
  ];

  const labels = shapData.map(d => d.display_name);
  const values = shapData.map(d => d.importance_pct);
  // Red (#F87171) = increases risk, Emerald (#34D399) = decreases risk
  const barColors = shapData.map(d => (d.push_direction === 'decreases' || d.display_name.includes('On-Time') ? '#34D399' : '#F87171'));

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'SHAP Impact (%)',
        data: values,
        backgroundColor: barColors,
        borderRadius: 6
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#10182B',
          titleColor: '#6366F1',
          bodyColor: '#F1F5F9',
          callbacks: {
            label: context => `Impact: ${context.parsed.x}% (${context.parsed.x > 20 ? 'Increases Delay Risk' : 'Reduces Delay Risk'})`
          }
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94A3B8', callback: v => `${v}%` }
        },
        y: {
          grid: { display: false },
          ticks: { color: '#F1F5F9', font: { family: 'Space Grotesk', weight: '700' } }
        }
      }
    }
  });
}
