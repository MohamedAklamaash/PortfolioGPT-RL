# PortfolioGPT-RL

A **simulation-only multi-agent reinforcement-learning research platform** for portfolio
allocation. A regime-aware *supervisor* routes capital across a bank of specialist
strategies, a deterministic *verifier* enforces risk guardrails, and every decision is
evaluated with walk-forward rigor and explained in grounded natural language.

> **Research & simulation only. Not investment advice. No live trading.** All data here is
> synthetic. The platform is designed to never place real orders.

---

## Why this exists

Most RL-trading demos report in-sample returns from a single asset and call it a day. This
project is built the other way around: **the evaluation harness comes first**, and every
strategy — including the multi-agent coordinator — is judged out-of-sample, after realistic
costs, against honest benchmarks. When routing *doesn't* beat a simple baseline, the system
says so.

## Architecture

Two cleanly separated planes. Money decisions are deterministic and validated; the LLM layer
only parses goals and explains — it never decides allocations.

```
INTERACTION PLANE  (post-hoc, never decides money)
  Supervisor      parse "invest 5 lakh aggressively" -> mandate(capital, risk)
  Explainer       grounded rationale, verified against the actual numbers
        |
        v   structured request
DECISION PLANE  (RL + deterministic, fully validated)
  Router          regime detection (trend/vol) + confidence + hysteresis
        v
  Specialist Bank rl_ppo | markowitz | risk_parity | momentum | min_variance | defensive_cash
        v
  Verifier        feasibility, concentration, turnover, repair-or-fallback
        v
  Allocation + provenance (regime, specialist, guardrail status)
```

The router maps regimes to specialists (`bull->momentum`, `bear->defensive_cash`,
`high_vol->risk_parity`, `neutral->markowitz`) and diversifies (`risk_parity`) when
confidence is low. The verifier repairs concentration breaches once, then falls back to a
safe default; specialist failures, NaNs, and stale data all degrade gracefully.

## Rigor harness (Phase 0)

- **Walk-forward** splits with purge + embargo (`backtesting/walk_forward.py`)
- **Realistic costs**: spread + commission + square-root market impact (`execution/cost_model.py`)
- **Benchmarks**: buy-and-hold, equal-weight (1/N), Markowitz
- **Metrics**: frequency-aware Sharpe/Sortino/MaxDD/Calmar/turnover on excess-over-rf returns
- **Reproducibility**: seeded; same seed -> identical results
- **Loud data quality**: NaN/inf raises instead of silently zero-filling

## Honest results

On the bundled synthetic data, evaluated out-of-sample after costs:

- **Single-trend data**: routing beats the monolithic PPO; loses to the best single
  specialist *in hindsight* (momentum). Beating the monolith is the fair real-time
  comparison; "best in hindsight" is a look-ahead upper bound.
- **Regime-switching data** (`--regime-switching`): routing does **not** beat equal-weight
  (1/N). Regime-timing lag causes whipsaw, and 1/N is a famously hard benchmark. The
  ablation reports this truthfully rather than hiding it.

The value of the system is its engineering — fault-tolerant coordination, deterministic
guardrails, provenance, and an evaluation harness you can trust — not a claim that routing
always wins.

## Quick start

```bash
make install        # venv + python deps + frontend npm install
make data           # generate deterministic synthetic price panel
make test           # full test suite (tests/rigor)
make backtest       # walk-forward leaderboard -> runs/latest_leaderboard.json
make ablation       # routed vs monolith vs best-single vs 1/N
make api            # FastAPI backend on :8000
make web            # React dashboard on :5173
```

Regime-switching ablation:

```bash
./venv/bin/python -m training.ablation --regime-switching --timesteps 15000
```

## Documentation

The [`docs/`](docs/) folder explains how to read the dashboard and the numbers:

- [`docs/dashboard-guide.md`](docs/dashboard-guide.md) — panel-by-panel walkthrough
- [`docs/metrics-glossary.md`](docs/metrics-glossary.md) — every metric and term defined
- [`docs/interpreting-results.md`](docs/interpreting-results.md) — what the output does and does not prove

## Project layout

```
backtesting/   walk-forward splitter, causal engine, metrics
execution/     realistic cost model
strategies/    Strategy interface + specialist bank
routing/       regime detector + supervisor router
guardrails/    deterministic verifier
orchestrator/  coordinator (routing + verification + failure handling)
interaction/   goal supervisor + grounded explainer
app/           allocation service
api/           FastAPI backend (/coordinator/*)
training/      walk_forward_eval, ablation
data/          synthetic generators, panel loading, quality checks
frontend/      React + Tailwind dashboard
```

## Disclaimer

Educational research platform. Synthetic data only. Not investment advice. Not for live
trading. No allocation shown here should be relied upon for real capital.
