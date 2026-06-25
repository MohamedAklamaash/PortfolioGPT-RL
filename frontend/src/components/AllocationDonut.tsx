import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts';
import type { Holding } from '../types';
import { DONUT_COLORS } from '../lib/theme';
import { formatPct } from '../lib/format';

export function AllocationDonut({ holdings }: { holdings: Holding[] }) {
  const data = holdings.map((h) => ({ name: h.symbol, value: h.percentage }));
  const top = holdings[0];

  return (
    <div className="relative h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            dataKey="value"
            nameKey="name"
            innerRadius={70}
            outerRadius={100}
            paddingAngle={2}
            stroke="none"
          >
            {data.map((_, i) => (
              <Cell key={i} fill={DONUT_COLORS[i % DONUT_COLORS.length]} />
            ))}
          </Pie>
          <Tooltip
            formatter={(value: number) => formatPct(value)}
            contentStyle={{ borderRadius: 12, border: '1px solid #e2e8f0', fontSize: 12 }}
          />
        </PieChart>
      </ResponsiveContainer>
      <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
        <span className="stat-label">Top Holding</span>
        <span className="text-lg font-bold text-slate-900">{top?.symbol}</span>
        <span className="text-sm text-primary">{top ? formatPct(top.percentage) : '-'}</span>
      </div>
    </div>
  );
}
