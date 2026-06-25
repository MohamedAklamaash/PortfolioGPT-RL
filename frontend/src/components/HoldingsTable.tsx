import type { Holding } from '../types';
import { DONUT_COLORS } from '../lib/theme';
import { formatINR, formatPct } from '../lib/format';

export function HoldingsTable({ holdings }: { holdings: Holding[] }) {
  const max = Math.max(...holdings.map((h) => h.percentage), 1);
  return (
    <div className="space-y-2.5">
      {holdings.map((h, i) => (
        <div key={h.symbol} className="flex items-center gap-3">
          <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ background: DONUT_COLORS[i % DONUT_COLORS.length] }} />
          <span className="w-28 shrink-0 truncate text-sm font-medium text-slate-700">{h.symbol}</span>
          <div className="h-2 flex-1 overflow-hidden rounded-full bg-slate-100">
            <div
              className="h-full rounded-full"
              style={{ width: `${(h.percentage / max) * 100}%`, background: DONUT_COLORS[i % DONUT_COLORS.length] }}
            />
          </div>
          <span className="w-14 shrink-0 text-right text-sm font-semibold text-slate-900">{formatPct(h.percentage)}</span>
          <span className="w-28 shrink-0 text-right text-sm text-muted-foreground">{formatINR(h.rupees)}</span>
        </div>
      ))}
    </div>
  );
}
