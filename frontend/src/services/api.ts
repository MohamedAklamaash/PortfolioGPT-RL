const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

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

  getMarketSignals: async () => {
    const res = await fetch(`${API_BASE}/intelligence/market-signals`);
    return res.json();
  },

  getPortfolioIdea: async (investmentAmount: number) => {
    const res = await fetch(`${API_BASE}/intelligence/portfolio-idea`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ investment_amount: investmentAmount }),
    });
    return res.json();
  },
};
