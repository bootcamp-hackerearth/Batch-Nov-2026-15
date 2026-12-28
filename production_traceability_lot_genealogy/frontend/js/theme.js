(() => {
  const STORAGE_KEY = "mfg-theme";
  const root = document.documentElement;
  const toggleBtn = document.getElementById("theme-toggle");
  const statusEl = document.getElementById("theme-status");

  function readSavedTheme() {
    try {
      const saved = window.localStorage.getItem(STORAGE_KEY);
      return saved === "dark" || saved === "light" ? saved : "light";
    } catch {
      return "light";
    }
  }

  function saveTheme(theme) {
    try {
      window.localStorage.setItem(STORAGE_KEY, theme);
    } catch {
      // Storage may be unavailable in restricted contexts.
    }
  }

  function applyTheme(theme, announce = false) {
    const next = theme === "dark" ? "dark" : "light";
    root.setAttribute("data-bs-theme", next);

    if (toggleBtn) {
      const isDark = next === "dark";
      toggleBtn.textContent = isDark ? "Light mode" : "Dark mode";
      toggleBtn.setAttribute("aria-pressed", String(isDark));
      toggleBtn.setAttribute(
        "aria-label",
        isDark ? "Switch to light theme" : "Switch to dark theme"
      );
    }

    if (announce && statusEl) {
      statusEl.textContent = `${next === "dark" ? "Dark" : "Light"} theme enabled.`;
    }
  }

  applyTheme(readSavedTheme(), false);

  if (toggleBtn) {
    toggleBtn.addEventListener("click", () => {
      const current = root.getAttribute("data-bs-theme") === "dark" ? "dark" : "light";
      const next = current === "dark" ? "light" : "dark";
      saveTheme(next);
      applyTheme(next, true);
    });
  }
})();