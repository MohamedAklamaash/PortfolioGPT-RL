import { useState, useEffect } from 'react';
import './App.css';
import { api } from './services/api';
import type { PortfolioMetrics, HistoryPoint, Trade } from './types';
import MetricsCard from './components/MetricsCard';
import PortfolioChart from './components/PortfolioChart';
import TradeHistory from './components/TradeHistory';

function App() {
  const [metrics, setMetrics] = useState<PortfolioMetrics | null>(null);
  const [history, setHistory] = useState<HistoryPoint[]>([]);
  const [trades, setTrades] = useState<Trade[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    try {
      const [metricsData, historyData, tradesData] = await Promise.all([
        api.getMetrics(),
        api.getHistory(),
        api.getTrades(),
      ]);
      setMetrics(metricsData);
      setHistory(historyData.history || []);
      setTrades(tradesData.trades || []);
    } catch (error) {
      console.error('Error fetching data:', error);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleStep = async () => {
    setLoading(true);
    try {
      await api.executeStep();
      await fetchData();
    } catch (error) {
      console.error('Error executing step:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async () => {
    setLoading(true);
    try {
      await api.reset();
      await fetchData();
    } catch (error) {
      console.error('Error resetting:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
      <h1>RL Portfolio Optimizer Dashboard</h1>
      <p style={{ color: '#666', marginBottom: '2rem' }}>
        Agentic Reinforcement Learning Portfolio Optimizer for Indian Equity Markets
      </p>

      <div style={{ marginBottom: '2rem', display: 'flex', gap: '1rem' }}>
        <button
          onClick={handleStep}
          disabled={loading}
          style={{
            padding: '0.75rem 1.5rem',
            fontSize: '1rem',
            backgroundColor: '#4CAF50',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: loading ? 'not-allowed' : 'pointer',
          }}
        >
          {loading ? 'Processing...' : 'Execute Step'}
        </button>
        <button
          onClick={handleReset}
          disabled={loading}
          style={{
            padding: '0.75rem 1.5rem',
            fontSize: '1rem',
            backgroundColor: '#f44336',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: loading ? 'not-allowed' : 'pointer',
          }}
        >
          Reset
        </button>
        <button
          onClick={fetchData}
          disabled={loading}
          style={{
            padding: '0.75rem 1.5rem',
            fontSize: '1rem',
            backgroundColor: '#2196F3',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: loading ? 'not-allowed' : 'pointer',
          }}
        >
          Refresh
        </button>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <MetricsCard metrics={metrics} />
        <PortfolioChart history={history} />
        <TradeHistory trades={trades} />
      </div>
    </div>
  );
}

export default App;
