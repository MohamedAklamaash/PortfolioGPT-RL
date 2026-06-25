# Dashboard Guide

A panel-by-panel walkthrough, top to bottom. Example values in **bold** come from a run of
`invest 10000 rs indian` at **Aggressive** risk.

---

## 1. Header

`PortfolioGPT-RL · Regime-routed allocation with guardrails`

- **`6 specialists online`** — the strategy bank is loaded and the coordinator trained
  successfully at startup. The six are `rl_ppo`, `markowitz`, `risk_parity`, `momentum`,
  `min_variance`, `defensive_cash`.
- **`Simulation only`** — a permanent reminder that nothing here touches real markets or
  real money.

**Infer:** if the badge does not say "online", the backend did not finish training; the
allocation panels will be empty.

---

## 2. Describe Your Goal

The input row: a free-text prompt, a capital box, a risk segmented control
(Conservative / Balanced / **Aggressive**), and **Allocate**.

- The prompt is parsed by the **supervisor** — it extracts an amount (understands `k`,
  `lakh`, `crore`) and a risk word (`safe`/`conservative`, `balanced`, `aggressive`).
- The risk level maps to a **concentration cap** enforced by the verifier:
  Conservative = 35%, Balanced = 60%, **Aggressive = 85%** max weight per risky asset.

**Infer:** risk is not cosmetic — it changes the allocation. At Aggressive, a single asset
may run up to 85% before the guardrail intervenes; at Conservative the same pick would be
capped at 35% and **repaired**.

---

## 3. KPI Row

Four summary cards.

| Card | Example | Meaning |
|------|---------|---------|
| Market Regime | **Bullish** | The regime the router detected from recent trend + volatility. |
| Confidence | **100%** | How decisively the regime was detected (distance from the decision thresholds). |
| Applied Strategy | **Momentum** | The specialist whose weights were actually used after guardrail review. |
| Capital | **₹10,000** | The mandate capital (parsed from the prompt or the capital box). |

**Infer (from the example):** a *Bullish* regime at *100% confidence* means a strong, clear
uptrend, so the router confidently chose **Momentum** (chase recent winners). "Applied =
Momentum" (not a fallback) tells you the guardrail accepted momentum's allocation.

---

## 4. Coordination Pipeline

The core of the multi-agent system, left to right:

```
Regime Router  →  Routed Specialist  →  Guardrail  →  Applied
Bullish · 100%     Momentum              Passed        Momentum
```

- **Regime Router** — classifies the regime and reports confidence. Maps
  `bull→momentum`, `bear→defensive_cash`, `high_vol→risk_parity`, `neutral→markowitz`; if
  confidence is low it diversifies via `risk_parity`.
- **Routed Specialist** — the strategy the router selected.
- **Guardrail** — the verifier's verdict: **Passed** (clean), **Repaired** (a concentration
  breach was capped and renormalized), or **Fallback** (the pick failed/violated limits and
  a safe default was substituted).
- **Applied** — the strategy whose weights ended up being used.

**Infer:** when *Routed* and *Applied* match **and** Guardrail says *Passed*, the system used
the specialist's allocation untouched. If you saw *Repaired* or *Applied ≠ Routed*, the
guardrail intervened — read the Decision Rationale to see why. At Conservative risk this same
momentum pick would likely show **Repaired** (GC=F capped from 38.6% down to 35%).

---

## 5. Allocation (donut) & Holdings (table)

- **Donut** — the portfolio weights; the center labels the **top holding** (**GC=F, 38.6%**).
- **Holdings · N** — every position with its weight bar, percentage, and rupee amount
  (weight × capital). Sorted largest first.

Example holdings: `GC=F 38.6% ₹3,864 · INFY.BSE 27.8% · RELIANCE.BSE 13.4% · HDFCBANK.BSE
9.7% · TCS.BSE 3.5% · ^NSEI 3.3% · ITC.BSE 3.1% · CASH 0.6%`.

**Infer:**
- The portfolio is **concentrated in recent winners** (Gold + Infosys ≈ 66%) — that is what
  Momentum does, and Aggressive risk lets it.
- **CASH 0.6%** — almost fully invested. Momentum in a bull regime holds minimal cash. A
  *bear* regime would route to `defensive_cash` and you would see CASH dominate instead.
- Rupee amounts always sum to the capital; weights always sum to 1.

---

## 6. Decision Rationale

A natural-language explanation of the decision, with a **`Verified vs numbers`** badge.

> "The router detected an uptrending market (regime: bull, confidence 100%) and selected the
> momentum specialist. After guardrail review the momentum allocation was applied; largest
> position is GC=F at 38.6%. Simulation only. Not investment advice."

- The text is generated **from the actual decision record** (regime, specialist, top
  holding), not free-form.
- **`Verified vs numbers`** means an automatic check confirmed the regime, strategy, and the
  top-holding percentage stated in the text match the real allocation. This is the
  anti-hallucination guard — if an LLM rephrase ever invented a number, the badge would
  disappear and the grounded template would be shown instead.

**Infer:** the badge being present is your guarantee that the prose is consistent with the
data above it.

---

## 7. Out-of-Sample Leaderboard

> Walk-forward, after realistic costs · Sharpe vs benchmarks

**This is the most important panel for judging the system, and it is separate from the live
allocation above.** It is not the forward performance of your ₹10,000 — it is how every
strategy performed historically, evaluated out-of-sample (trained on past data, scored on
unseen later data) with realistic transaction costs.

Columns: **Annual** (annualized return), **Sharpe** (risk-adjusted return, higher better),
**Max DD** (worst peak-to-trough drawdown, less negative is better), **Turnover** (how much
it trades; higher = more cost).

Example leaderboard (sorted by Sharpe):

| Strategy | Annual | Sharpe | Max DD | Turnover |
|----------|-------:|-------:|-------:|---------:|
| Momentum | 35.3% | 1.27 | −16.1% | 0.078 |
| Buy And Hold | 18.0% | 1.11 | −9.1% | 0.008 |
| Markowitz | 25.3% | 1.09 | −13.6% | 0.076 |
| Min Variance | 14.0% | 0.83 | −9.6% | 0.016 |
| Equal Weight | 14.0% | 0.83 | −9.6% | 0.016 |
| Risk Parity | 6.9% | 0.80 | −1.8% | 0.012 |
| Rl Ppo | −9.6% | −0.76 | −32.6% | 0.018 |
| Defensive Cash | 4.0% | −1.46 | −0.0% | 0.008 |

**Infer:**
- **Momentum leads** on this (trending) synthetic data — highest Sharpe, but also a deep
  −16.1% drawdown. High reward came with high risk.
- **Risk Parity** earns less (6.9%) but barely draws down (−1.8%) — the defensive trade-off.
- **RL PPO is the worst** (Sharpe −0.76). The system reports this honestly rather than hiding
  its own RL agent's weakness — that is the point of the harness.
- **Defensive Cash** shows ~0% drawdown but a negative Sharpe (−1.46): it only earns the
  risk-free rate, so its *excess* return over cash is slightly negative after costs.
- Why is the highlighted top row not the coordinator? The leaderboard ranks the individual
  strategies + benchmarks. To compare the **coordinator (routed)** against the monolith and
  the best single strategy, run `make ablation` — that is where the honest routed-vs-baseline
  verdict lives.

---

## What the whole screen tells you at a glance

Reading the example top-to-bottom: a confident bull regime → Momentum chosen and applied
cleanly → an aggressive, winner-concentrated portfolio with almost no cash → an explanation
verified against those exact numbers → and a leaderboard showing Momentum is indeed the
strongest single strategy on this data, though not without drawdown risk.
