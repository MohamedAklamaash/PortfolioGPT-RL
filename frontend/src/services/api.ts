const API_BASE = 'http://localhost:8000';

export const api = {
  getMetrics: async () => {
    const res = await fetch(`${API_BASE}/portfolio/metrics`);
    return res.json();
  },

  getHistory: async () => {
    const res = await fetch(`${API_BASE}/portfolio/history`);
    return res.json();
  },

  getTrades: async () => {
    const res = await fetch(`${API_BASE}/trading/trades`);
    return res.json();
  },

  executeStep: async () => {
    const res = await fetch(`${API_BASE}/trading/step`, { method: 'POST' });
    return res.json();
  },

  reset: async () => {
    const res = await fetch(`${API_BASE}/trading/reset`, { method: 'POST' });
    return res.json();
  },
};
