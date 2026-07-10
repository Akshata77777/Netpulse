/**
 * NetPulse - shared layout behavior included on every authenticated page:
 * auth guard, dark/light theme toggle, notification popup, toast alerts,
 * live capture status pill, and logout handling.
 */

const NetPulseCommon = (() => {
  const notifState = { items: [], unread: 0 };

  function requireAuth() {
    if (!NetPulseAPI.isAuthenticated()) {
      window.location.href = "login.html";
    }
  }

  function initTheme() {
    const saved = localStorage.getItem("netpulse_theme") || "dark";
    document.documentElement.setAttribute("data-theme", saved);
    const toggle = document.getElementById("theme-toggle");
    if (toggle) {
      toggle.checked = saved === "light";
      toggle.addEventListener("change", () => {
        const theme = toggle.checked ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", theme);
        localStorage.setItem("netpulse_theme", theme);
      });
    }
  }

  function initSidebarActiveLink() {
    const current = window.location.pathname.split("/").pop() || "dashboard.html";
    NetPulseUtils.qsa(".nav-link").forEach((link) => {
      if (link.getAttribute("href") === current) {
        link.classList.add("active");
      }
    });
  }

  function initMobileSidebar() {
    const menuBtn = document.getElementById("menu-toggle");
    const sidebar = document.querySelector(".sidebar");
    if (menuBtn && sidebar) {
      menuBtn.addEventListener("click", () => sidebar.classList.toggle("open"));
    }
  }

  function initLogout() {
    const logoutBtn = document.getElementById("logout-btn");
    if (logoutBtn) {
      logoutBtn.addEventListener("click", () => {
        NetPulseAPI.clearToken();
        window.location.href = "login.html";
      });
    }
  }

  function toastContainer() {
    let el = document.querySelector(".toast-stack");
    if (!el) {
      el = document.createElement("div");
      el.className = "toast-stack";
      document.body.appendChild(el);
    }
    return el;
  }

  function showToast(alert) {
    const container = toastContainer();
    const toast = document.createElement("div");
    toast.className = `toast severity-${alert.severity}`;
    toast.innerHTML = `
      <div class="toast-title">${NetPulseUtils.escapeHtml(alert.alert_type.replace(/_/g, " "))}</div>
      <div class="toast-message">${NetPulseUtils.escapeHtml(alert.message)}</div>
    `;
    toast.addEventListener("click", () => toast.remove());
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 6000);
  }

  function renderNotifPopup() {
    const popup = document.getElementById("notif-popup");
    if (!popup) return;
    if (notifState.items.length === 0) {
      popup.innerHTML = `
        <div class="notif-popup-header">Notifications</div>
        <div class="empty-state" style="padding:28px 16px;">
          <p>No alerts yet. NetPulse is watching quietly.</p>
        </div>`;
      return;
    }
    const rows = notifState.items
      .slice(0, 15)
      .map(
        (a) => `
        <div class="alert-item" style="padding:10px 16px;">
          <div class="alert-body">
            <div class="alert-message">${NetPulseUtils.escapeHtml(a.message)}</div>
            <div class="alert-meta">${NetPulseUtils.timeAgo(a.timestamp)} · <span class="severity-pill ${NetPulseUtils.severityClass(a.severity)}">${a.severity}</span></div>
          </div>
        </div>`
      )
      .join("");
    popup.innerHTML = `<div class="notif-popup-header">Notifications</div>${rows}`;
  }

  function pushNotification(alert) {
    notifState.items.unshift(alert);
    notifState.unread += 1;
    const dot = document.getElementById("notif-dot");
    if (dot) dot.classList.add("show");
    renderNotifPopup();
    showToast(alert);
  }

  function initNotifPopup() {
    const bell = document.getElementById("notif-bell");
    const popup = document.getElementById("notif-popup");
    const dot = document.getElementById("notif-dot");
    if (!bell || !popup) return;

    renderNotifPopup();

    bell.addEventListener("click", (e) => {
      e.stopPropagation();
      popup.classList.toggle("open");
      if (popup.classList.contains("open")) {
        notifState.unread = 0;
        if (dot) dot.classList.remove("show");
      }
    });

    document.addEventListener("click", (e) => {
      if (!popup.contains(e.target) && e.target !== bell) {
        popup.classList.remove("open");
      }
    });
  }

  function initLiveStatusPill() {
    const pill = document.getElementById("capture-status-text");
    NetPulseSocket.on("open", () => {
      if (pill) pill.textContent = "Live capture active";
    });
    NetPulseSocket.on("close", () => {
      if (pill) pill.textContent = "Reconnecting…";
    });
  }

  function init() {
    requireAuth();
    initTheme();
    initSidebarActiveLink();
    initMobileSidebar();
    initLogout();
    initNotifPopup();
    initLiveStatusPill();
    NetPulseSocket.connect();
    NetPulseSocket.on("alert", pushNotification);
  }

  return { init, showToast, pushNotification };
})();

document.addEventListener("DOMContentLoaded", NetPulseCommon.init);
