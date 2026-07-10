/**
 * NetPulse - Packet Explorer page logic (packets.html).
 */

document.addEventListener("DOMContentLoaded", () => {
  const U = NetPulseUtils;
  const form = document.getElementById("packet-filter-form");
  const tableBody = document.getElementById("packets-table-body");
  const paginationInfo = document.getElementById("pagination-info");
  const prevBtn = document.getElementById("prev-page");
  const nextBtn = document.getElementById("next-page");
  const sortSelect = document.getElementById("sort-by");
  const sortOrderBtn = document.getElementById("sort-order-btn");
  const liveToggle = document.getElementById("live-toggle");
  const resultCount = document.getElementById("result-count");

  let state = {
    page: 1,
    page_size: 25,
    sort_by: "timestamp",
    sort_order: "desc",
  };
  let liveMode = false;

  function currentFilters() {
    const data = new FormData(form);
    return {
      src_ip: data.get("src_ip") || "",
      dst_ip: data.get("dst_ip") || "",
      protocol: data.get("protocol") || "",
      src_port: data.get("src_port") || "",
      dst_port: data.get("dst_port") || "",
      min_size: data.get("min_size") || "",
      max_size: data.get("max_size") || "",
      start_time: data.get("start_time") ? new Date(data.get("start_time")).toISOString() : "",
      end_time: data.get("end_time") ? new Date(data.get("end_time")).toISOString() : "",
    };
  }

  function renderRows(items) {
    if (!items.length) {
      tableBody.innerHTML = `<tr><td colspan="9"><div class="empty-state">No packets match these filters.</div></td></tr>`;
      return;
    }
    tableBody.innerHTML = items
      .map(
        (p) => `
      <tr>
        <td>${U.formatDateTime(p.timestamp)}</td>
        <td>${U.escapeHtml(p.src_ip)}</td>
        <td>${p.src_port ?? "-"}</td>
        <td>${U.escapeHtml(p.dst_ip)}</td>
        <td>${p.dst_port ?? "-"}</td>
        <td><span class="badge ${U.protocolBadgeClass(p.protocol)}">${p.protocol}</span></td>
        <td>${p.size} B</td>
        <td>${p.ttl ?? "-"}</td>
        <td>${p.tcp_flags ?? "-"}</td>
      </tr>`
      )
      .join("");
  }

  async function search() {
    tableBody.innerHTML = `<tr><td colspan="9"><div class="loading-overlay"><span class="spinner"></span> Loading packets…</div></td></tr>`;
    try {
      const params = { ...currentFilters(), ...state };
      const result = await NetPulseAPI.searchPackets(params);
      renderRows(result.items);
      resultCount.textContent = `${U.formatNumber(result.total)} packets found`;
      const totalPages = Math.max(1, Math.ceil(result.total / state.page_size));
      paginationInfo.textContent = `Page ${state.page} of ${totalPages}`;
      prevBtn.disabled = state.page <= 1;
      nextBtn.disabled = state.page >= totalPages;
    } catch (err) {
      tableBody.innerHTML = `<tr><td colspan="9"><div class="empty-state">Failed to load packets: ${U.escapeHtml(err.message)}</div></td></tr>`;
    }
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    state.page = 1;
    search();
  });

  document.getElementById("reset-filters").addEventListener("click", () => {
    form.reset();
    state.page = 1;
    search();
  });

  prevBtn.addEventListener("click", () => {
    if (state.page > 1) { state.page -= 1; search(); }
  });

  nextBtn.addEventListener("click", () => {
    state.page += 1;
    search();
  });

  sortSelect.addEventListener("change", () => {
    state.sort_by = sortSelect.value;
    search();
  });

  sortOrderBtn.addEventListener("click", () => {
    state.sort_order = state.sort_order === "desc" ? "asc" : "desc";
    sortOrderBtn.textContent = state.sort_order === "desc" ? "↓ Newest first" : "↑ Oldest first";
    search();
  });

  liveToggle.addEventListener("change", () => {
    liveMode = liveToggle.checked;
  });

  NetPulseSocket.on("packet", (packet) => {
    if (!liveMode || state.page !== 1) return;
    const row = document.createElement("tr");
    row.className = "row-new";
    row.innerHTML = `
      <td>${U.formatDateTime(packet.timestamp)}</td>
      <td>${U.escapeHtml(packet.src_ip)}</td>
      <td>${packet.src_port ?? "-"}</td>
      <td>${U.escapeHtml(packet.dst_ip)}</td>
      <td>${packet.dst_port ?? "-"}</td>
      <td><span class="badge ${U.protocolBadgeClass(packet.protocol)}">${packet.protocol}</span></td>
      <td>${packet.size} B</td>
      <td>${packet.ttl ?? "-"}</td>
      <td>${packet.tcp_flags ?? "-"}</td>`;
    tableBody.prepend(row);
    while (tableBody.rows.length > state.page_size) {
      tableBody.deleteRow(-1);
    }
  });

  search();
});
