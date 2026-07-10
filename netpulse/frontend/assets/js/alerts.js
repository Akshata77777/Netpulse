/**
 * NetPulse - Alerts page logic (alerts.html).
 */

document.addEventListener("DOMContentLoaded", () => {
  const U = NetPulseUtils;
  const listEl = document.getElementById("alerts-full-list");
  const severityFilter = document.getElementById("severity-filter");
  const summaryEls = {
    critical: document.getElementById("count-critical"),
    high: document.getElementById("count-high"),
    medium: document.getElementById("count-medium"),
    low: document.getElementById("count-low"),
  };

  function renderAlerts(alerts) {
    if (!alerts.length) {
      listEl.innerHTML = `<div class="empty-state"><p>No alerts match this filter.</p></div>`;
      return;
    }
    listEl.innerHTML = alerts
      .map(
        (a) => `
      <div class="alert-item">
        <div class="alert-icon" style="background: var(--bg-panel-alt);">⚠</div>
        <div class="alert-body">
          <div class="alert-message">${U.escapeHtml(a.message)}</div>
          <div class="alert-meta">
            ${U.formatDateTime(a.timestamp)}
            ${a.source_ip ? " · " + U.escapeHtml(a.source_ip) : ""}
            · <span class="severity-pill ${U.severityClass(a.severity)}">${a.severity}</span>
            · <span class="mono">${a.alert_type.replace(/_/g, " ")}</span>
          </div>
        </div>
      </div>`
      )
      .join("");
  }

  function updateSummary(alerts) {
    const counts = { critical: 0, high: 0, medium: 0, low: 0 };
    alerts.forEach((a) => { if (counts[a.severity] !== undefined) counts[a.severity] += 1; });
    Object.entries(counts).forEach(([sev, count]) => {
      if (summaryEls[sev]) summaryEls[sev].textContent = U.formatNumber(count);
    });
  }

  async function loadAlerts() {
    listEl.innerHTML = `<div class="loading-overlay"><span class="spinner"></span> Loading alerts…</div>`;
    try {
      const severity = severityFilter.value || null;
      const alerts = await NetPulseAPI.getAlerts(200, severity);
      renderAlerts(alerts);
      if (!severity) updateSummary(alerts);
    } catch (err) {
      listEl.innerHTML = `<div class="empty-state">Failed to load alerts: ${U.escapeHtml(err.message)}</div>`;
    }
  }

  severityFilter.addEventListener("change", loadAlerts);
  NetPulseSocket.on("alert", loadAlerts);

  loadAlerts();
});
