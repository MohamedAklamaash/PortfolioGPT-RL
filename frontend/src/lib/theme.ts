export const REGIME_META: Record<string, { label: string; variant: 'success' | 'danger' | 'warning' | 'neutral'; tint: string }> = {
  bull: { label: 'Bullish', variant: 'success', tint: 'text-emerald-600' },
  bear: { label: 'Bearish', variant: 'danger', tint: 'text-rose-600' },
  high_vol: { label: 'High Volatility', variant: 'warning', tint: 'text-amber-600' },
  neutral: { label: 'Neutral', variant: 'neutral', tint: 'text-slate-600' },
};

export const DONUT_COLORS = [
  '#4f46e5', '#0ea5e9', '#10b981', '#f59e0b', '#ef4444',
  '#8b5cf6', '#14b8a6', '#ec4899', '#84cc16', '#f97316',
  '#06b6d4', '#a855f7',
];

export function regimeMeta(regime: string) {
  return REGIME_META[regime] ?? REGIME_META.neutral;
}
