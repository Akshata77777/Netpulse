/**
 * NetPulse - live dashboard page logic (dashboard.html).
 */

document.addEventListener("DOMContentLoaded", async () => {
  const U = NetPulseUtils;
  let protocolChart = null;
  let srcIpChart = null;
  let packetCount = 0;

  const els = {
    totalPackets: document.getElementById("stat-total-packets"),
    pps: document.getElementById("stat-pps"),
    connections: document.getElementById("stat-connections"),
    bandwidth: document.getElementById("stat-bandwidth"),
    recentPacketsBody: document.getElementById("recent-packets-body"),
    alertsList: document.getElementById("dashboard-alerts-list"),
    protocolChartCanvas: document.getElementById("protocol-chart"),
    srcIpChartCanvas: document.getElementById("src-ip-chart"),
  };

  function renderStatCards(data) {
    els.totalPackets.textContent = U.formatNumber(data.total_packets);
    els.pps.textContent = U.formatNumber(data.packets_per_second);
    els.connections.textContent = U.formatNumber(data.active_connections);
    els.bandwidth.textContent = U.formatBps(data.total_bandwidth_bytes);
  }

  function renderProtocolChart(topProtocols) {
    const labels = topProtocols.map((p) => p.protocol);
    const data = topProtocols.map((p) => p.count);
    if (protocolChart) {
      protocolChart.data.labels = labels;
      protocolChart.data.datasets[0].data = data;
      protocolChart.update();
    } else {
      protocolChart = NetPulseCharts.doughnutChart(els.protocolChartCanvas, labels, data);
    }
  }

  function renderSrcIpChart(topIps) {
    const labels = topIps.map((i) => i.ip);
    const data = topIps.map((i) => i.count);
    if (srcIpChart) {
      srcIpChart.data.labels = labels;
      srcIpChart.data.datasets[0].data = data;
      srcIpChart.update();
    } else {
      srcIpChart = NetPulseCharts.barChart(els.srcIpChartCanvas, labels, data);
    }
  }

  function renderAlerts(alerts) {
    if (!alerts.length) {
      els.alertsList.innerHTML = `<div class="empty-state"><p>No alerts yet.</p></div>`;
      return;
    }
    els.alertsList.innerHTML = alerts
      .map(
        (a) => `
        <div class="alert-item">
          <div class="alert-icon severity-${a.severity}" style="background: var(--bg-panel-alt);">⚠</div>
          <div class="alert-body">
            <div class="alert-message">${U.escapeHtml(a.message)}</div>
            <div class="alert-meta">${U.timeAgo(a.timestamp)} · <span class="severity-pill ${U.severityClass(a.severity)}">${a.severity}</span></div>
          </div>
        </div>`
      )
      .join("");
  }

  function packetRowHtml(p, isNew = false) {
    return `
      <tr class="${isNew ? "row-new" : ""}">
        <td>${U.formatTime(p.timestamp)}</td>
        <td>${U.escapeHtml(p.src_ip)}${p.src_port ? ":" + p.src_port : ""}</td>
        <td>${U.escapeHtml(p.dst_ip)}${p.dst_port ? ":" + p.dst_port : ""}</td>
        <td><span class="badge ${U.protocolBadgeClass(p.protocol)}">${p.protocol}</span></td>
        <td>${p.size} B</td>
      </tr>`;
  }

  function renderRecentPackets(packets) {
    els.recentPacketsBody.innerHTML = packets.map((p) => packetRowHtml(p)).join("");
  }

  function prependPacket(p) {
    const row = document.createElement("tr");
    row.className = "row-new";
    row.innerHTML = packetRowHtml(p).match(/<td.*<\/td>/s)[0];
    els.recentPacketsBody.prepend(row);
    while (els.recentPacketsBody.rows.length > 25) {
      els.recentPacketsBody.deleteRow(-1);
    }
    packetCount += 1;
    els.totalPackets.textContent = U.formatNumber(parseInt(els.totalPackets.textContent.replace(/,/g, "")) + 1 || packetCount);
  }

  async function loadDashboard() {
    try {
      const data = await NetPulseAPI.getDashboard();
      renderStatCards(data);
      renderProtocolChart(data.top_protocols);
      renderSrcIpChart(data.top_source_ips);
      renderAlerts(data.latest_alerts);
      renderRecentPackets(data.recent_packets);
    } catch (err) {
      console.error("Failed to load dashboard:", err);
    }
  }

  await loadDashboard();
  setInterval(loadDashboard, 15000);

  NetPulseSocket.on("packet", prependPacket);

  NetPulseSocket.on("stats", (stats) => {
    els.pps.textContent = U.formatNumber(stats.packets_per_second);
    els.bandwidth.textContent = U.formatBps(stats.bytes_per_second);
  });

  NetPulseSocket.on("alert", () => {
    // Refresh the alert panel and connection count shortly after a new alert.
    loadDashboard();
  });
});
