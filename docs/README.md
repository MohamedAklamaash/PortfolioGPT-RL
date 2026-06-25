# PortfolioGPT-RL — Documentation

Guides for reading the dashboard and understanding what the numbers mean.

| Doc | What it covers |
|-----|----------------|
| [dashboard-guide.md](dashboard-guide.md) | Panel-by-panel walkthrough of the dashboard — what each element shows, how it is computed, and what you can infer from it. |
| [metrics-glossary.md](metrics-glossary.md) | Definitions of every metric and term (Sharpe, Max DD, regime, confidence, guardrail status, turnover, …). |
| [interpreting-results.md](interpreting-results.md) | How to reason about the output honestly — what the system does and does *not* prove. |

## The 30-second version

1. You describe a goal ("invest 10000 rs aggressively"). A **supervisor** turns it into a
   mandate (capital + risk).
2. A **regime router** reads the market (trend + volatility), picks the best-fit
   **specialist** strategy, and reports its **confidence**.
3. A deterministic **verifier** checks the proposed allocation against risk limits and
   either passes it, repairs it, or falls back to a safe default.
4. The dashboard shows the resulting **allocation**, a **grounded explanation** (verified
   against the actual numbers), and an **out-of-sample leaderboard** that benchmarks every
   strategy honestly.

> Everything here is **simulation only on synthetic data**. Not investment advice.
