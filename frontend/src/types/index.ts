export interface Holding {
  symbol: string;
  weight: number;
  percentage: number;
  rupees: number;
}

export interface AllocationResult {
  capital: number;
  risk: string;
  regime: string;
  confidence: number;
  routed_specialist: string;
  applied_specialist: string;
  guardrail_status: string;
  holdings: Holding[];
  explanation: string;
  explanation_grounded: boolean;
  mandate: { capital: number; risk: string; from_prompt: boolean };
}

export interface SystemInfo {
  ready: boolean;
  specialists: string[];
  assets: string[];
  fallback: string;
}

export interface StrategyMetrics {
  annual_return: number;
  sharpe: number;
  sortino: number;
  max_drawdown: number;
  calmar: number;
  turnover: number;
  periods: number;
}

export interface Leaderboard {
  available: boolean;
  rows: Record<string, StrategyMetrics>;
}

export type RiskLevel = 'conservative' | 'balanced' | 'aggressive';
