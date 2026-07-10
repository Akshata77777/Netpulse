/**
 * NetPulse - Settings page logic (settings.html).
 * Preferences are stored client-side (localStorage) since NetPulse is a
 * single-operator monitoring console.
 */

document.addEventListener("DOMContentLoaded", () => {
  const defaults = {
    autoRefresh: true,
    soundAlerts: false,
    denseTables: false,
    refreshInterval: "15",
  };

  function loadPrefs() {
    try {
      return { ...defaults, ...JSON.parse(localStorage.getItem("netpulse_prefs") || "{}") };
    } catch {
      return defaults;
    }
  }

  function savePrefs(prefs) {
    localStorage.setItem("netpulse_prefs", JSON.stringify(prefs));
  }

  const prefs = loadPrefs();

  const autoRefreshToggle = document.getElementById("pref-auto-refresh");
  const soundToggle = document.getElementById("pref-sound-alerts");
  const denseToggle = document.getElementById("pref-dense-tables");
  const intervalSelect = document.getElementById("pref-refresh-interval");
  const saveConfirm = document.getElementById("settings-saved-msg");

  autoRefreshToggle.checked = prefs.autoRefresh;
  soundToggle.checked = prefs.soundAlerts;
  denseToggle.checked = prefs.denseTables;
  intervalSelect.value = prefs.refreshInterval;

  function persist() {
    savePrefs({
      autoRefresh: autoRefreshToggle.checked,
      soundAlerts: soundToggle.checked,
      denseTables: denseToggle.checked,
      refreshInterval: intervalSelect.value,
    });
    saveConfirm.classList.add("show");
    setTimeout(() => saveConfirm.classList.remove("show"), 1800);
  }

  [autoRefreshToggle, soundToggle, denseToggle, intervalSelect].forEach((el) =>
    el.addEventListener("change", persist)
  );

  // Account info
  document.getElementById("account-username").textContent =
    localStorage.getItem("netpulse_username") || "Signed-in analyst";

  // Secondary theme toggle in the Account panel mirrors the topbar toggle.
  const themeToggleSettings = document.getElementById("theme-toggle-settings");
  const topbarThemeToggle = document.getElementById("theme-toggle");
  if (themeToggleSettings) {
    themeToggleSettings.checked = (localStorage.getItem("netpulse_theme") || "dark") === "light";
    themeToggleSettings.addEventListener("change", () => {
      const theme = themeToggleSettings.checked ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", theme);
      localStorage.setItem("netpulse_theme", theme);
      if (topbarThemeToggle) topbarThemeToggle.checked = themeToggleSettings.checked;
    });
  }
});
