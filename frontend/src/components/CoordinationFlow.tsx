import type { ReactNode } from 'react';
import { ArrowRight, Compass, ShieldCheck, ShieldAlert, Cpu } from 'lucide-react';
import type { AllocationResult } from '../types';
import { regimeMeta } from '../lib/theme';
import { titleize } from '../lib/format';

function Node({ icon, label, value, accent }: { icon: ReactNode; label: string; value: string; accent?: string }) {
  return (
    <div className="flex min-w-[140px] flex-1 flex-col items-center rounded-xl border border-slate-100 bg-white px-4 py-3 text-center shadow-sm">
      <div className={`mb-1.5 flex h-9 w-9 items-center justify-center rounded-lg bg-slate-50 ${accent ?? 'text-primary'}`}>
        {icon}
      </div>
      <span className="stat-label">{label}</span>
      <span className="mt-0.5 text-sm font-semibold text-slate-900">{value}</span>
    </div>
  );
}

function Arrow() {
  return <ArrowRight className="hidden h-5 w-5 shrink-0 text-slate-300 sm:block" />;
}

export function CoordinationFlow({ result }: { result: AllocationResult }) {
  const meta = regimeMeta(result.regime);
  const passed = result.guardrail_status === 'ok';
  const repaired = result.guardrail_status.startsWith('repaired');

  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-stretch">
      <Node
        icon={<Compass className="h-5 w-5" />}
        label="Regime Router"
        value={`${meta.label} · ${Math.round(result.confidence * 100)}%`}
        accent={meta.tint}
      />
      <Arrow />
      <Node
        icon={<Cpu className="h-5 w-5" />}
        label="Routed Specialist"
        value={titleize(result.routed_specialist)}
      />
      <Arrow />
      <Node
        icon={passed ? <ShieldCheck className="h-5 w-5" /> : <ShieldAlert className="h-5 w-5" />}
        label="Guardrail"
        value={passed ? 'Passed' : repaired ? 'Repaired' : 'Fallback'}
        accent={passed ? 'text-emerald-600' : 'text-amber-600'}
      />
      <Arrow />
      <Node
        icon={<Cpu className="h-5 w-5" />}
        label="Applied"
        value={titleize(result.applied_specialist)}
        accent="text-primary"
      />
    </div>
  );
}
