# Metrics & Terms Glossary

## Market & routing

**Regime** — the market state the router infers from the recent cross-asset average return:
- `bull` — uptrend (positive trend, normal volatility) → routes to **momentum**
- `bear` — downtrend (negative trend) → routes to **defensive_cash** (preserve capital)
- `high_vol` — elevated volatility without a clear down-trend → routes to **risk_parity**
- `neutral` — no strong signal → routes to **markowitz**

**Confidence** — how decisively the regime was detected, 0–100%. Derived from how far the
measured trend/volatility sits beyond the decision threshold. Below ~35% the router stops
trusting the signal and **diversifies** (risk_parity) instead of committing.

**Hysteresis** — the router will not flip to a new regime on a single reading; the new regime
must persist for a couple of decisions. This dampens "whipsaw" (costly back-and-forth
switching) near regime boundaries.

## Specialists (the strategy bank)

| Specialist | Idea | Tends to win when |
|------------|------|-------------------|
| `momentum` | Overweight recent winners | Strong trends |
| `markowitz` | Mean-variance optimal (max Sharpe) | Stable correlations |
| `risk_parity` | Inverse-volatility weights | Choppy / high-vol markets |
| `min_variance` | Lowest-variance portfolio | Want minimal swings |
| `defensive_cash` | Park in cash / risk-free | Downturns |
| `rl_ppo` | Learned PPO policy | (data-dependent) |

## Guardrail (verifier) status

- **Passed** — the allocation satisfied all limits (feasible, within concentration cap,
  within turnover budget).
- **Repaired** — a single asset exceeded the risk-based concentration cap; the verifier
  capped it and redistributed the excess, then re-checked. (Cash is exempt from the cap.)
- **Fallback** — the pick failed (error, NaN, or an unrepairable breach); a safe default
  (diversify, or 100% cash in the worst case) was substituted. The system never crashes or
  emits an invalid allocation.

**Concentration cap** — max weight per risky asset, set by the risk level:
Conservative 35% · Balanced 60% · Aggressive 85%.

**Turnover budget** — max total weight change allowed in one rebalance (default 1.2). Catches
pathological churn; full deployment from cash (~1.0) is allowed.

## Performance metrics (leaderboard)

All computed **out-of-sample** (walk-forward) and **after realistic costs** (spread +
commission + square-root market impact).

**Annual return** — geometric annualized return over the evaluation window.

**Sharpe ratio** — average *excess* return (over the risk-free rate) divided by its
volatility, annualized. Higher is better. Rule of thumb: <0 bad, ~1 good, >2 excellent. It is
computed on excess-over-risk-free returns, which is why a pure-cash strategy scores ~0 or
slightly negative rather than artificially high.

**Sortino ratio** — like Sharpe but only penalizes *downside* volatility. Rewards strategies
whose swings are mostly upward.

**Max DD (maximum drawdown)** — the worst peak-to-trough loss over the window, as a negative
percent. Closer to 0% is safer. A high return with a deep drawdown means the ride was rough.

**Calmar ratio** — annual return ÷ |max drawdown|. Return earned per unit of worst-case pain.

**Turnover** — average fraction of the portfolio traded each step. Higher turnover = more
transaction cost dragging on returns.

## Evaluation methodology terms

**Walk-forward** — train on a past window, test on the *next* unseen window, then roll
forward. Prevents the model from being scored on data it trained on.

**Embargo / purge** — a gap left between train and test windows so overlapping feature
look-backs cannot leak future information across the boundary.

**Out-of-sample (OOS)** — performance on data the strategy never saw during fitting. The only
performance worth trusting.

**Benchmark** — a naive reference (Buy-and-Hold, Equal-Weight / 1/N, Markowitz). A strategy is
only interesting if it beats these after costs.

**Best single in hindsight** — the specialist that turned out best over the test period. It is
an *unfair* upper bound (you could not have known in advance which one to pick), used in the
ablation as a stress comparison for the router.
