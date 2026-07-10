/**
 * NetPulse - WebSocket client.
 * Connects to /ws/live, auto-reconnects with backoff, and dispatches
 * typed events (packet / stats / alert) to any registered listeners.
 */

const NetPulseSocket = (() => {
  let socket = null;
  let reconnectDelay = 1000;
  const MAX_DELAY = 15000;
  const listeners = { packet: [], stats: [], alert: [], open: [], close: [] };

  function wsUrl() {
    const base = NetPulseAPI.BASE_URL.replace("http://", "ws://").replace("https://", "wss://");
    return `${base}/ws/live`;
  }

  function connect() {
    socket = new WebSocket(wsUrl());

    socket.onopen = () => {
      reconnectDelay = 1000;
      listeners.open.forEach((cb) => cb());
    };

    socket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        const type = message.type;
        if (listeners[type]) {
          listeners[type].forEach((cb) => cb(message.data));
        }
      } catch (err) {
        console.error("NetPulseSocket: failed to parse message", err);
      }
    };

    socket.onclose = () => {
      listeners.close.forEach((cb) => cb());
      setTimeout(connect, reconnectDelay);
      reconnectDelay = Math.min(reconnectDelay * 1.5, MAX_DELAY);
    };

    socket.onerror = () => {
      socket.close();
    };
  }

  function on(eventType, callback) {
    if (!listeners[eventType]) listeners[eventType] = [];
    listeners[eventType].push(callback);
  }

  function isConnected() {
    return socket && socket.readyState === WebSocket.OPEN;
  }

  return { connect, on, isConnected };
})();
