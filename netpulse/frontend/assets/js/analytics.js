/**
 * NetPulse - Analytics page logic (analytics.html).
 */

document.addEventListener("DOMContentLoaded", () => {
  const U = NetPulseUtils;
  let trendChart = null;
  let protocolChart = null;
  let topSrcChart = null;
  let topDstChart = null;
  let currentRange = "1h";

  const els = {
    peakTime: document.getElementById("peak-traffic-time"),
    trendCanvas: document.getElementById("trend-chart"),
    protocolCanvas: document.getElementById("protocol-distribution-chart"),
    topSrcCanvas: document.getElementById("top-src-chart"),
    topDstCanvas: document.getElementById("top-dst-chart"),
  };

  async function loadAnalytics(range) {
    NetPulseUtils.qsa(".range-tab").forEach((tab) => tab.classList.toggle("active", tab.dataset.range === range));

    try {
      const data = await NetPulseAPI.getAnalytics(range);

      const labels = data.traffic_trend.map((t) => U.formatDateTime(t.timestamp));
      const packetData = data.traffic_trend.map((t) => t.packets);

      if (trendChart) {
        trendChart.data.labels = labels;
        trendChart.data.datasets[0].data = packetData;
        trendChart.update();
      } else {
        trendChart = NetPulseCharts.lineChart(els.trendCanvas, labels, { label: "Packets", data: packetData });
      }

      const protoLabels = data.protocol_distribution.map((p) => p.protocol);
      const protoData = data.protocol_distribution.map((p) => p.count);
      if (protocolChart) {
        protocolChart.data.labels = protoLabels;
        protocolChart.data.datasets[0].data = protoData;
        protocolChart.update();
      } else {
        protocolChart = NetPulseCharts.doughnutChart(els.protocolCanvas, protoLabels, protoData);
      }

      const srcLabels = data.top_source_ips.map((i) => i.ip);
      const srcData = data.top_source_ips.map((i) => i.count);
      if (topSrcChart) {
        topSrcChart.data.labels = srcLabels;
        topSrcChart.data.datasets[0].data = srcData;
        topSrcChart.update();
      } else {
        topSrcChart = NetPulseCharts.barChart(els.topSrcCanvas, srcLabels, srcData, NetPulseCharts.palette.cyan);
      }

      const dstLabels = data.top_destination_ips.map((i) => i.ip);
      const dstData = data.top_destination_ips.map((i) => i.count);
      if (topDstChart) {
        topDstChart.data.labels = dstLabels;
        topDstChart.data.datasets[0].data = dstData;
        topDstChart.update();
      } else {
        topDstChart = NetPulseCharts.barChart(els.topDstCanvas, dstLabels, dstData, NetPulseCharts.palette.violet);
      }

      els.peakTime.textContent = data.peak_traffic_time ? U.formatDateTime(data.peak_traffic_time) : "No data yet";
    } catch (err) {
      console.error("Failed to load analytics:", err);
    }
  }

  NetPulseUtils.qsa(".range-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      currentRange = tab.dataset.range;
      loadAnalytics(currentRange);
    });
  });

  loadAnalytics(currentRange);
  setInterval(() => loadAnalytics(currentRange), 30000);
});
