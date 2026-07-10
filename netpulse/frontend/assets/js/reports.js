/**
 * NetPulse - Reports page logic (reports.html).
 */

document.addEventListener("DOMContentLoaded", () => {
  const rangeSelect = document.getElementById("report-range");
  const statusEl = document.getElementById("report-status");

  async function download(format) {
    statusEl.textContent = `Generating ${format.toUpperCase()} report…`;
    statusEl.className = "auth-subtitle";
    try {
      await NetPulseAPI.downloadReport(format, rangeSelect.value);
      statusEl.textContent = `${format.toUpperCase()} report downloaded.`;
    } catch (err) {
      statusEl.textContent = `Failed to generate report: ${err.message}`;
    }
  }

  document.getElementById("export-pdf-btn").addEventListener("click", () => download("pdf"));
  document.getElementById("export-csv-btn").addEventListener("click", () => download("csv"));
});
