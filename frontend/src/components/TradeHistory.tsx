import type { Trade } from '../types';

interface Props {
  trades: Trade[];
}

export default function TradeHistory({ trades }: Props) {
  return (
    <div style={{ padding: '1rem', border: '1px solid #ddd', borderRadius: '8px' }}>
      <h3>Trade History</h3>
      {trades.length === 0 ? (
        <p>No trades yet</p>
      ) : (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '2px solid #ddd' }}>
                <th style={{ padding: '0.5rem', textAlign: 'left' }}>Action</th>
                <th style={{ padding: '0.5rem', textAlign: 'left' }}>Symbol</th>
                <th style={{ padding: '0.5rem', textAlign: 'right' }}>Shares</th>
                <th style={{ padding: '0.5rem', textAlign: 'right' }}>Price</th>
                <th style={{ padding: '0.5rem', textAlign: 'right' }}>Value</th>
                <th style={{ padding: '0.5rem', textAlign: 'right' }}>Cost</th>
              </tr>
            </thead>
            <tbody>
              {trades.map((trade, i) => (
                <tr key={i} style={{ borderBottom: '1px solid #eee' }}>
                  <td style={{ padding: '0.5rem', color: trade.action === 'BUY' ? 'green' : 'red' }}>
                    {trade.action}
                  </td>
                  <td style={{ padding: '0.5rem' }}>{trade.symbol}</td>
                  <td style={{ padding: '0.5rem', textAlign: 'right' }}>{trade.shares.toFixed(2)}</td>
                  <td style={{ padding: '0.5rem', textAlign: 'right' }}>${trade.price.toFixed(2)}</td>
                  <td style={{ padding: '0.5rem', textAlign: 'right' }}>${trade.value.toFixed(2)}</td>
                  <td style={{ padding: '0.5rem', textAlign: 'right' }}>${trade.cost.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
