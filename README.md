# PortfolioGPT-RL

**Describe an investment goal in plain English and get a diversified, risk-checked portfolio
allocation — produced by a team of AI agents that detect the market regime, pick the best-fit
strategy, enforce risk guardrails, and explain every decision.**

PortfolioGPT-RL is a multi-agent reinforcement-learning platform for portfolio allocation. A
regime-aware supervisor routes capital across a bank of specialist strategies, a deterministic
verifier enforces risk limits, and every strategy — including the coordinator itself — is
scored with a rigorous walk-forward backtest. It ships with a FastAPI backend and a React
dashboard.

> **Research & simulation only. Not investment advice. No live trading.** All prices are
> synthetic; the system is designed to never place a real order.

---

## What it does

You type a goal like **"invest 5 lakh aggressively"**. Behind the scenes:

1. **Supervisor** parses it into a mandate — capital (₹500,000) and risk level (aggressive).
2. **Regime router** reads the market (trend + volatility), classifies the regime
   (bull / bear / high-vol / neutral) with a confidence score, and routes to the specialist
   best suited for it.
3. **Specialist** (e.g. momentum in a bull market) proposes target weights.
4. **Verifier** checks the proposal against your risk limits — and either passes it, repairs
   an over-concentrated position, or falls back to a safe default. It never emits an invalid
   or crashing allocation.
5. **Explainer** writes a plain-English rationale that is automatically **verified against the
   actual numbers** (anti-hallucination).

You get a complete allocation (weights + rupee amounts), the full decision trail, and an
out-of-sample leaderboard showing how every strategy performs after realistic costs.

## Key features

- 🧭 **Regime-aware routing** — a supervisor classifies the market and dispatches to the
  right specialist, with confidence and hysteresis to avoid whipsaw.
- 🤖 **Six heterogeneous specialists** — momentum, Markowitz mean-variance, risk-parity,
  min-variance, defensive-cash, and a learned PPO policy.
- 🛡️ **Deterministic guardrails** — a verifier enforces feasibility, concentration, and
  turnover limits, with repair-or-fallback and full failure handling.
- 📈 **Rigorous evaluation** — purged walk-forward backtesting, realistic transaction costs
  (spread + commission + market impact), and honest benchmarks (buy-and-hold, 1/N, Markowitz).
- 🗣️ **Natural-language interface** — describe goals in English; get grounded explanations
  back. Runs with **no API key** (LLM is optional/pluggable).
- 📊 **Live dashboard** — regime, routing pipeline, allocation donut, holdings, explanation,
  and the out-of-sample leaderboard.
- 🔁 **Reproducible** — seeded end-to-end; the same seed gives identical results. 57 tests.

## How it works

Two cleanly separated planes. Money decisions are deterministic and validated; the
language layer only parses goals and explains — it never decides allocations.

```
INTERACTION PLANE  (post-hoc, never decides money)
  Supervisor      "invest 5 lakh aggressively"  ->  mandate(capital, risk)
  Explainer       grounded rationale, verified against the actual numbers
        |
        v   structured request
DECISION PLANE  (RL + deterministic, fully validated)
  Router          regime detection (trend / vol) + confidence + hysteresis
        v
  Specialist Bank momentum | markowitz | risk_parity | min_variance | defensive_cash | rl_ppo
        v
  Verifier        feasibility · concentration cap · turnover · repair-or-fallback
        v
  Allocation + provenance (regime, specialist, guardrail status)
```

The **coordinator** ties it together and is itself a strategy, so it can be backtested head-to
-head against the individuals. Routing maps `bull→momentum`, `bear→defensive_cash`,
`high_vol→risk_parity`, `neutral→markowitz`, and diversifies (`risk_parity`) when confidence
is low.

### The specialist bank

| Specialist | Idea | Shines when |
|------------|------|-------------|
| `momentum` | Overweight recent winners | Strong trends |
| `markowitz` | Mean-variance optimal (max Sharpe) | Stable correlations |
| `risk_parity` | Inverse-volatility weights | Choppy / high-vol markets |
| `min_variance` | Lowest-variance portfolio | You want minimal swings |
| `defensive_cash` | Park in cash / risk-free | Downturns |
| `rl_ppo` | Learned PPO policy | Data-dependent |

Risk level sets the verifier's concentration cap: **Conservative 35% · Balanced 60% ·
Aggressive 85%** max weight per risky asset.

## The dashboard

Open the web app and the dashboard shows, top to bottom:

- **Goal bar** — plain-English prompt, capital, and risk selector.
- **KPI row** — detected regime, confidence, applied strategy, capital.
- **Coordination pipeline** — Router → Routed Specialist → Guardrail → Applied, so you can
  see exactly what each agent decided.
- **Allocation** — donut + holdings table with weights and rupee amounts.
- **Decision rationale** — the grounded explanation with a "Verified vs numbers" badge.
- **Out-of-sample leaderboard** — every strategy's walk-forward, after-cost Sharpe, return,
  drawdown, and turnover.

See [`docs/dashboard-guide.md`](docs/dashboard-guide.md) for a panel-by-panel walkthrough.

## Evaluation & honest results

The evaluation harness comes first — every strategy, including the coordinator, is judged
out-of-sample, after costs, against naive benchmarks. On the bundled synthetic data:

- **Single-trend data** — routing **beats** the monolithic PPO; loses to the best single
  specialist *in hindsight* (a look-ahead upper bound) and to 1/N.
- **Regime-switching data** (`--regime-switching`) — routing does **not** beat equal-weight
  (1/N). Regime-timing lag causes whipsaw, and 1/N is a famously hard benchmark. **The
  ablation reports this truthfully rather than hiding it.**

The value of the system is its engineering — fault-tolerant coordination, deterministic
guardrails, provenance, and an evaluation harness you can trust — not a claim that routing
always wins.

## Getting started

```bash
make install        # venv + python deps + frontend npm install
make data           # generate the deterministic synthetic price panel
make test           # run the full test suite (57 tests)
```

Run the platform (two terminals):

```bash
make api            # FastAPI backend  -> http://localhost:8000  (/docs for Swagger)
make web            # React dashboard  -> http://localhost:5173
```

Then open the dashboard and try a prompt like *"invest 5 lakh aggressively"*.

## Usage

**Backtesting & analysis**

```bash
make backtest                                   # walk-forward leaderboard
make ablation                                   # routed vs monolith vs best-single vs 1/N
python -m training.ablation --regime-switching  # ablation on regime-switching data
```

**API endpoints** (`/coordinator/*`)

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/coordinator/allocate` | Allocate from a prompt or `{capital, risk}` |
| `GET`  | `/coordinator/system` | Bank status and asset universe |
| `GET`  | `/coordinator/leaderboard` | Cached out-of-sample metrics |

```bash
curl -s -X POST localhost:8000/coordinator/allocate \
  -H 'Content-Type: application/json' \
  -d '{"prompt": "invest 5 lakh aggressively"}'
```

## Project structure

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
frontend/      React + Tailwind + shadcn dashboard
docs/          dashboard guide, metrics glossary, interpretation
tests/rigor/   end-to-end test suite
```

## Tech stack

- **RL & data**: Python, Stable-Baselines3 (PPO), Gymnasium, NumPy, pandas, SciPy
- **Backend**: FastAPI, Uvicorn, Pydantic
- **Frontend**: React, TypeScript, Vite, Tailwind CSS, shadcn/ui, Recharts
- **Tooling**: pytest, Makefile

## Documentation

- [`docs/dashboard-guide.md`](docs/dashboard-guide.md) — panel-by-panel dashboard walkthrough
- [`docs/metrics-glossary.md`](docs/metrics-glossary.md) — every metric and term defined
- [`docs/interpreting-results.md`](docs/interpreting-results.md) — what the output does and does not prove

## Disclaimer

Educational research platform. Synthetic data only. Not investment advice. Not for live
trading. No allocation shown here should be relied upon for real capital.
