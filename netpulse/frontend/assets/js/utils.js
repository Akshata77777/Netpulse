/**
 * NetPulse - shared utility functions used across every page.
 */

const NetPulseUtils = (() => {
  function formatBytes(bytes, decimals = 2) {
    if (!bytes || bytes <= 0) return "0 B";
    const k = 1024;
    const sizes = ["B", "KB", "MB", "GB", "TB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(decimals))} ${sizes[i]}`;
  }

  function formatBps(bytesPerSecond) {
    return `${formatBytes(bytesPerSecond)}/s`;
  }

  function formatNumber(num) {
    if (num === null || num === undefined) return "0";
    return new Intl.NumberFormat("en-US").format(Math.round(num));
  }

  function timeAgo(isoString) {
    const date = new Date(isoString);
    const seconds = Math.floor((Date.now() - date.getTime()) / 1000);
    if (seconds < 5) return "just now";
    if (seconds < 60) return `${seconds}s ago`;
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes}m ago`;
    const hours = Math.floor(minutes / 60);
    if (hours < 24) return `${hours}h ago`;
    const days = Math.floor(hours / 24);
    return `${days}d ago`;
  }

  function formatTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  }

  function formatDateTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleString([], {
      month: "short", day: "numeric", hour: "2-digit", minute: "2-digit",
    });
  }

  function debounce(fn, delay = 300) {
    let timer;
    return (...args) => {
      clearTimeout(timer);
      timer = setTimeout(() => fn(...args), delay);
    };
  }

  function qs(selector, scope = document) {
    return scope.querySelector(selector);
  }

  function qsa(selector, scope = document) {
    return Array.from(scope.querySelectorAll(selector));
  }

  function protocolBadgeClass(protocol) {
    const map = {
      TCP: "badge-tcp", UDP: "badge-udp", HTTP: "badge-http",
      DNS: "badge-dns", ICMP: "badge-icmp", ARP: "badge-arp",
    };
    return map[protocol] || "badge-other";
  }

  function severityClass(severity) {
    const map = {
      low: "severity-low", medium: "severity-medium",
      high: "severity-high", critical: "severity-critical",
    };
    return map[severity] || "severity-low";
  }

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str ?? "";
    return div.innerHTML;
  }

  return {
    formatBytes, formatBps, formatNumber, timeAgo, formatTime, formatDateTime,
    debounce, qs, qsa, protocolBadgeClass, severityClass, escapeHtml,
  };
})();
