import { useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import { motion } from 'framer-motion';
import { Activity, BrainCircuit, Loader2, ShieldCheck, TrendingUp, Wallet } from 'lucide-react';
import { Button } from './components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './components/ui/card';
import { Input } from './components/ui/input';
import { Badge } from './components/ui/badge';
import { CoordinationFlow } from './components/CoordinationFlow';
import { AllocationDonut } from './components/AllocationDonut';
import { HoldingsTable } from './components/HoldingsTable';
import { ExplanationCard } from './components/ExplanationCard';
import { Leaderboard } from './components/Leaderboard';
import { api } from './services/api';
import { regimeMeta } from './lib/theme';
import { formatINR, titleize } from './lib/format';
import type { AllocationResult, Leaderboard as LeaderboardData, RiskLevel, SystemInfo } from './types';

const RISKS: RiskLevel[] = ['conservative', 'balanced', 'aggressive'];

function Kpi({ icon, label, value, tint }: { icon: ReactNode; label: string; value: string; tint?: string }) {
  return (
    <div className="glass-card flex items-center gap-3 p-4">
      <div className={`flex h-10 w-10 items-center justify-center rounded-xl bg-accent ${tint ?? 'text-primary'}`}>{icon}</div>
      <div>
        <div className="stat-label">{label}</div>
        <div className="text-lg font-bold text-slate-900">{value}</div>
      </div>
    </div>
  );
}

export default function App() {
  const [prompt, setPrompt] = useState('');
  const [capital, setCapital] = useState(100000);
  const [risk, setRisk] = useState<RiskLevel>('balanced');
  const [result, setResult] = useState<AllocationResult | null>(null);
  const [system, setSystem] = useState<SystemInfo | null>(null);
  const [board, setBoard] = useState<LeaderboardData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const analyze = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.allocate({ prompt: prompt || undefined, capital, risk });
      setResult(res);
      setCapital(res.mandate.capital);
      setRisk(res.mandate.risk as RiskLevel);
    } catch {
      setError('Could not reach the coordinator API. Is the backend running on :8000?');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    api.getSystem().then(setSystem).catch(() => undefined);
    api.getLeaderboard().then(setBoard).catch(() => undefined);
    analyze();
  }, []);

  const meta = result ? regimeMeta(result.regime) : null;

  return (
    <div className="min-h-screen">
      <div className="mx-auto max-w-6xl px-4 py-8 sm:py-12">
        <motion.header
          initial={{ opacity: 0, y: -12 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between"
        >
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-primary text-primary-foreground shadow-glow">
              <BrainCircuit className="h-6 w-6" />
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight text-slate-900">PortfolioGPT-RL</h1>
              <p className="text-sm text-muted-foreground">Regime-routed allocation with guardrails</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {system?.ready && (
              <Badge variant="success">
                <ShieldCheck className="h-3.5 w-3.5" />
                {system.specialists.length} specialists online
              </Badge>
            )}
            <Badge variant="neutral">Simulation only</Badge>
          </div>
        </motion.header>

        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}>
          <Card className="glass-card mb-6 border-0">
            <CardContent className="p-5">
              <label className="stat-label mb-2 block">Describe your goal</label>
              <div className="flex flex-col gap-3 lg:flex-row">
                <Input
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && analyze()}
                  placeholder='e.g. "invest 5 lakh aggressively"'
                  className="h-11 flex-1"
                />
                <div className="flex items-center gap-2 rounded-xl border border-input bg-white px-3">
                  <Wallet className="h-4 w-4 text-muted-foreground" />
                  <input
                    type="number"
                    value={capital}
                    onChange={(e) => setCapital(Number(e.target.value))}
                    className="w-32 bg-transparent py-2 text-sm outline-none"
                  />
                </div>
                <div className="inline-flex rounded-xl border border-input bg-white p-1">
                  {RISKS.map((r) => (
                    <button
                      key={r}
                      onClick={() => setRisk(r)}
                      className={`rounded-lg px-3 py-1.5 text-xs font-medium capitalize transition ${
                        risk === r ? 'bg-primary text-primary-foreground shadow-sm' : 'text-muted-foreground hover:text-slate-900'
                      }`}
                    >
                      {r}
                    </button>
                  ))}
                </div>
                <Button onClick={analyze} disabled={loading} size="lg" className="h-11 min-w-[130px]">
                  {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Allocate'}
                </Button>
              </div>
              {error && <p className="mt-3 text-sm text-rose-600">{error}</p>}
            </CardContent>
          </Card>
        </motion.div>

        {result && meta && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
            <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
              <Kpi icon={<TrendingUp className="h-5 w-5" />} label="Market Regime" value={meta.label} tint={meta.tint} />
              <Kpi icon={<Activity className="h-5 w-5" />} label="Confidence" value={`${Math.round(result.confidence * 100)}%`} />
              <Kpi icon={<BrainCircuit className="h-5 w-5" />} label="Applied Strategy" value={titleize(result.applied_specialist)} />
              <Kpi icon={<Wallet className="h-5 w-5" />} label="Capital" value={formatINR(result.capital)} />
            </div>

            <Card className="glass-card border-0">
              <CardHeader>
                <CardTitle className="text-base">Coordination Pipeline</CardTitle>
              </CardHeader>
              <CardContent>
                <CoordinationFlow result={result} />
              </CardContent>
            </Card>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-5">
              <Card className="glass-card border-0 lg:col-span-2">
                <CardHeader>
                  <CardTitle className="text-base">Allocation</CardTitle>
                </CardHeader>
                <CardContent>
                  <AllocationDonut holdings={result.holdings} />
                </CardContent>
              </Card>
              <Card className="glass-card border-0 lg:col-span-3">
                <CardHeader>
                  <CardTitle className="text-base">Holdings · {result.holdings.length}</CardTitle>
                </CardHeader>
                <CardContent>
                  <HoldingsTable holdings={result.holdings} />
                </CardContent>
              </Card>
            </div>

            <ExplanationCard result={result} />

            <Card className="glass-card border-0">
              <CardHeader>
                <CardTitle className="text-base">Out-of-Sample Leaderboard</CardTitle>
                <p className="text-xs text-muted-foreground">Walk-forward, after realistic costs · Sharpe vs benchmarks</p>
              </CardHeader>
              <CardContent>{board && <Leaderboard data={board} />}</CardContent>
            </Card>
          </motion.div>
        )}

        <p className="mt-10 text-center text-xs text-muted-foreground">
          Research & simulation only · Not investment advice · Synthetic data
        </p>
      </div>
    </div>
  );
}
