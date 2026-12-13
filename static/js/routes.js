/* ==========================================================================
   RailRiskAI — Route Directory Search & Filter Engine (routes.js)
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const searchInput = document.getElementById("routeSearchInput");
  const filterPills = document.querySelectorAll("#categoryFilterPills .filter-pill");
  const routeCards = document.querySelectorAll(".route-card-item");

  let activeCategory = "all";
  let searchQuery = "";

  function filterCards() {
    routeCards.forEach(card => {
      const cat = card.getAttribute("data-category");
      const searchStr = card.getAttribute("data-search").toLowerCase();

      const matchesCat = (activeCategory === "all" || cat === activeCategory);
      const matchesSearch = (searchQuery === "" || searchStr.includes(searchQuery));

      if (matchesCat && matchesSearch) {
        card.style.display = "block";
      } else {
        card.style.display = "none";
      }
    });
  }

  if (searchInput) {
    searchInput.addEventListener("input", (e) => {
      searchQuery = e.target.value.trim().toLowerCase();
      filterCards();
    });
  }

  filterPills.forEach(pill => {
    pill.addEventListener("click", () => {
      filterPills.forEach(p => {
        p.classList.remove("active", "badge-best");
        p.style.background = "rgba(255,255,255,0.05)";
        p.style.color = "var(--text-muted)";
      });

      pill.classList.add("active", "badge-best");
      pill.style.background = "";
      pill.style.color = "";

      activeCategory = pill.getAttribute("data-category");
      filterCards();
    });
  });
});
