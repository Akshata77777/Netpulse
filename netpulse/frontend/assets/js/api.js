/**
 * NetPulse - REST API client.
 * Wraps the Fetch API, attaches the JWT bearer token, and redirects to the
 * login page automatically on 401 responses.
 */

const NetPulseAPI = (() => {
  const BASE_URL = window.location.origin.includes("8000")
    ? window.location.origin
    : "http://localhost:8000";

  function getToken() {
    return localStorage.getItem("netpulse_token");
  }

  function setToken(token) {
    localStorage.setItem("netpulse_token", token);
  }

  function clearToken() {
    localStorage.removeItem("netpulse_token");
  }

  function isAuthenticated() {
    return !!getToken();
  }

  async function request(path, options = {}) {
    const token = getToken();
    const headers = {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    };
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const response = await fetch(`${BASE_URL}${path}`, { ...options, headers });

    if (response.status === 401) {
      clearToken();
      if (!window.location.pathname.endsWith("login.html")) {
        window.location.href = "login.html";
      }
      throw new Error("Unauthorized");
    }

    if (!response.ok) {
      let detail = "Request failed";
      try {
        const body = await response.json();
        detail = body.detail || detail;
      } catch (_) {
        /* no-op: response had no JSON body */
      }
      throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
    }

    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
      return response.json();
    }
    return response;
  }

  return {
    BASE_URL,
    getToken,
    setToken,
    clearToken,
    isAuthenticated,

    login: (username, password) =>
      request("/api/auth/login", { method: "POST", body: JSON.stringify({ username, password }) }),

    register: (username, email, password) =>
      request("/api/auth/register", { method: "POST", body: JSON.stringify({ username, email, password }) }),

    getDashboard: () => request("/api/dashboard"),

    getPackets: (limit = 50) => request(`/api/packets?limit=${limit}`),

    searchPackets: (params) => {
      const query = new URLSearchParams(
        Object.fromEntries(Object.entries(params).filter(([, v]) => v !== "" && v !== null && v !== undefined))
      ).toString();
      return request(`/api/packets/search?${query}`);
    },

    getStatistics: () => request("/api/statistics"),

    getAnalytics: (range) => request(`/api/analytics?range=${range}`),

    getAlerts: (limit = 100, severity = null) =>
      request(`/api/alerts?limit=${limit}${severity ? `&severity=${severity}` : ""}`),

    downloadReport: async (format, range) => {
      const token = getToken();
      const response = await fetch(`${BASE_URL}/api/reports/${format}?range=${range}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!response.ok) throw new Error("Report generation failed");
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `netpulse_report_${range}.${format}`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    },
  };
})();
