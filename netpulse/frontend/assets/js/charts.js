/**
 * NetPulse - Chart.js helpers with a consistent NOC-console visual theme.
 */

const NetPulseCharts = (() => {
  const palette = {
    cyan: "#33d6dd",
    violet: "#8b7cf6",
    amber: "#f5a623",
    green: "#2dd4a7",
    red: "#f0596b",
    grid: "rgba(143, 160, 191, 0.12)",
    text: "#8fa0bf",
  };

  Chart.defaults.font.family = "'Inter', sans-serif";
  Chart.defaults.color = palette.text;
  Chart.defaults.borderColor = palette.grid;

  function lineChart(ctx, labels, dataset, color = palette.cyan) {
    return new Chart(ctx, {
      type: "line",
      data: {
        labels,
        datasets: [{
          label: dataset.label,
          data: dataset.data,
          borderColor: color,
          backgroundColor: `${color}22`,
          fill: true,
          tension: 0.35,
          pointRadius: 0,
          borderWidth: 2,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false }, ticks: { maxRotation: 0, autoSkip: true } },
          y: { grid: { color: palette.grid }, beginAtZero: true },
        },
      },
    });
  }

  function doughnutChart(ctx, labels, data) {
    const colors = [palette.cyan, palette.violet, palette.green, palette.amber, palette.red, "#5c6d8f"];
    return new Chart(ctx, {
      type: "doughnut",
      data: {
        labels,
        datasets: [{ data, backgroundColor: colors, borderWidth: 0 }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "68%",
        plugins: {
          legend: { position: "bottom", labels: { boxWidth: 10, padding: 14, font: { size: 11 } } },
        },
      },
    });
  }

  function barChart(ctx, labels, data, color = palette.violet) {
    return new Chart(ctx, {
      type: "bar",
      data: {
        labels,
        datasets: [{ data, backgroundColor: color, borderRadius: 5, maxBarThickness: 28 }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        indexAxis: "y",
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { color: palette.grid }, beginAtZero: true },
          y: { grid: { display: false } },
        },
      },
    });
  }

  return { palette, lineChart, doughnutChart, barChart };
})();
