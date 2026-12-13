/* ==========================================================================
   RailRiskAI — Shared Master JavaScript (main.js)
   Navbar scroll effects, counter animations, hero telemetry chart, ticker
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  // 1. Initialize Lucide Icons
  if (window.lucide) {
    lucide.createIcons();
  }

  // 2. Navbar Scroll Blur Effect
  const navbar = document.getElementById("mainNavbar");
  if (navbar) {
    window.addEventListener("scroll", () => {
      if (window.scrollY > 30) {
        navbar.classList.add("scrolled");
      } else {
        navbar.classList.remove("scrolled");
      }
    });
  }

  // 3. Scroll-Triggered Fade-In Animations
  const animatedElements = document.querySelectorAll(".fade-in-up");
  if (animatedElements.length > 0) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry, index) => {
        if (entry.isIntersecting) {
          setTimeout(() => {
            entry.target.classList.add("visible");
          }, index * 80);
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1 });

    animatedElements.forEach(el => observer.observe(el));
  }

  // 4. Counter Animations for Stat Cards
  const counterElements = document.querySelectorAll(".counter-num");
  if (counterElements.length > 0) {
    const counterObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const target = parseFloat(entry.target.getAttribute("data-target") || 0);
          const prefix = entry.target.getAttribute("data-prefix") || "";
          const suffix = entry.target.getAttribute("data-suffix") || "";
          const decimals = parseInt(entry.target.getAttribute("data-decimals") || 0);
          
          animateCounter(entry.target, target, prefix, suffix, decimals);
          counterObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.2 });

    counterElements.forEach(el => counterObserver.observe(el));
  }

  // 5. Hero Telemetry Bar Chart Initialization
  renderHeroTelemetryChart();

  // 6. Hero Ticker Live Animation
  initHeroTicker();
});

function animateCounter(el, target, prefix, suffix, decimals) {
  let startTime = null;
  const duration = 800; // ~800ms count up rule

  function step(timestamp) {
    if (!startTime) startTime = timestamp;
    const progress = Math.min((timestamp - startTime) / duration, 1);
    
    // Ease out cubic
    const easedProgress = 1 - Math.pow(1 - progress, 3);
    const currentValue = (target * easedProgress).toFixed(decimals);
    
    el.textContent = `${prefix}${Number(currentValue).toLocaleString()}${suffix}`;

    if (progress < 1) {
      window.requestAnimationFrame(step);
    } else {
      el.textContent = `${prefix}${target.toLocaleString()}${suffix}`;
    }
  }

  window.requestAnimationFrame(step);
}

function renderHeroTelemetryChart() {
  const ctx = document.getElementById("heroTelemetryChart");
  if (!ctx) return;

  const corridors = [
    "Amritsar Shatabdi (#12013)",
    "Lucknow Shatabdi (#12004)",
    "Howrah Rajdhani (#12302)",
    "Konkan Kanya (#10111)",
    "Deccan Queen (#12123)",
    "Guwahati Shatabdi (#12086)",
    "Sampoorna Kranti (#12394)",
    "Mahanagari Exp (#22177)",
    "Chennai Shatabdi (#12007)",
    "Howrah Duronto (#12273)",
    "Ahmedabad Shatabdi (#12009)"
  ];

  const avgDelays = [115, 68, 72, 135, 42, 92, 185, 120, 22, 58, 18];
  // Risk colors matching rules (Emerald #34D399, Amber #FBBF24, Orange #FB923C, Red #F87171)
  const barColors = [
    '#FB923C', '#FB923C', '#FB923C', '#F87171', '#FBBF24', '#FB923C', '#F87171', '#F87171', '#34D399', '#FBBF24', '#34D399'
  ];

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: corridors,
      datasets: [{
        label: 'Baseline Average Delay Mins',
        data: avgDelays,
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
            label: c => `Baseline Avg Delay: ${c.parsed.x} Mins`
          }
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94A3B8' },
          title: { display: true, text: 'Average Delay Minutes', color: '#94A3B8' }
        },
        y: {
          grid: { display: false },
          ticks: { color: '#F1F5F9', font: { family: 'Inter', size: 11, weight: '600' } }
        }
      }
    }
  });
}

function initHeroTicker() {
  const tickerEl = document.getElementById("heroLiveTickerDelay");
  if (!tickerEl) return;

  setInterval(() => {
    const baseMins = 115;
    const variation = Math.floor(Math.random() * 7) - 3;
    const currentMins = baseMins + variation;
    tickerEl.textContent = `+${currentMins} Mins`;
  }, 3500);
}
