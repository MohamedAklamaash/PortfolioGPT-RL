import type { PortfolioMetrics } from '../types';

interface Props {
  metrics: PortfolioMetrics | null;
}

export default function MetricsCard({ metrics }: Props) {
  if (!metrics) return <div>Loading...</div>;

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
      <div style={{ padding: '1rem', border: '1px solid #ddd', borderRadius: '8px' }}>
        <h3>Portfolio Value</h3>
        <p style={{ fontSize: '1.5rem', fontWeight: 'bold' }}>
          ${metrics.portfolio_value.toLocaleString('en-US', { minimumFractionDigits: 2 })}
        </p>
      </div>
      
      <div style={{ padding: '1rem', border: '1px solid #ddd', borderRadius: '8px' }}>
        <h3>Cash</h3>
        <p style={{ fontSize: '1.5rem', fontWeight: 'bold' }}>
          ${metrics.cash.toLocaleString('en-US', { minimumFractionDigits: 2 })}
        </p>
      </div>
      
      <div style={{ padding: '1rem', border: '1px solid #ddd', borderRadius: '8px' }}>
        <h3>Total Return</h3>
        <p style={{ fontSize: '1.5rem', fontWeight: 'bold', color: metrics.total_return >= 0 ? 'green' : 'red' }}>
          {(metrics.total_return * 100).toFixed(2)}%
        </p>
      </div>
      
      <div style={{ padding: '1rem', border: '1px solid #ddd', borderRadius: '8px' }}>
        <h3>Total Trades</h3>
        <p style={{ fontSize: '1.5rem', fontWeight: 'bold' }}>{metrics.total_trades}</p>
      </div>
      
      <div style={{ padding: '1rem', border: '1px solid #ddd', borderRadius: '8px' }}>
        <h3>Max Drawdown</h3>
        <p style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'red' }}>
          {(metrics.max_drawdown * 100).toFixed(2)}%
        </p>
      </div>
    </div>
  );
}
