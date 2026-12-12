/* MealMate SaaS Interactive JS */
document.addEventListener("DOMContentLoaded", () => {
  if (window.lucide) {
    window.lucide.createIcons();
  }

  // Sidebar collapse
  const sidebar = document.getElementById("sidebar");
  const toggleBtn = document.getElementById("sidebarToggle");
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("collapsed");
    });
  }

  // Light / Dark theme toggle
  const themeBtn = document.getElementById("themeToggle");
  const savedTheme = localStorage.getItem("mealmate-theme") || "light";
  document.documentElement.setAttribute("data-theme", savedTheme);
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme");
      const next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("mealmate-theme", next);
    });
  }

  // Auto-hide toast after 4 seconds
  const toast = document.getElementById("toast");
  if (toast) {
    setTimeout(() => {
      toast.style.display = "none";
    }, 4000);
  }
});

function openModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.add("open");
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove("open");
}
