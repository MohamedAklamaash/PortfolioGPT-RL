import type { Leaderboard as LeaderboardData } from '../types';
import { formatPct, titleize } from '../lib/format';

export function Leaderboard({ data }: { data: LeaderboardData }) {
  if (!data.available) {
    return <p className="text-sm text-muted-foreground">Run <code>make backtest</code> to populate out-of-sample metrics.</p>;
  }
  const rows = Object.entries(data.rows).sort((a, b) => b[1].sharpe - a[1].sharpe);

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-slate-100 text-left text-xs uppercase tracking-wider text-muted-foreground">
            <th className="py-2 pr-4 font-medium">Strategy</th>
            <th className="py-2 pr-4 text-right font-medium">Annual</th>
            <th className="py-2 pr-4 text-right font-medium">Sharpe</th>
            <th className="py-2 pr-4 text-right font-medium">Max DD</th>
            <th className="py-2 text-right font-medium">Turnover</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(([name, m], i) => (
            <tr key={name} className={`border-b border-slate-50 ${i === 0 ? 'bg-emerald-50/40' : ''}`}>
              <td className="py-2.5 pr-4 font-medium text-slate-800">{titleize(name)}</td>
              <td className="py-2.5 pr-4 text-right tabular-nums">{formatPct(m.annual_return * 100)}</td>
              <td className={`py-2.5 pr-4 text-right font-semibold tabular-nums ${m.sharpe >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                {m.sharpe.toFixed(2)}
              </td>
              <td className="py-2.5 pr-4 text-right tabular-nums text-rose-600">{formatPct(m.max_drawdown * 100)}</td>
              <td className="py-2.5 text-right tabular-nums text-muted-foreground">{m.turnover.toFixed(3)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
