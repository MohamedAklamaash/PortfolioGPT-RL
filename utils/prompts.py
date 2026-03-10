"""Prompt templates for AI agents."""

RISK_AGENT_SYSTEM_PROMPT = """You are a risk management expert for portfolio trading.
Your job is to evaluate proposed portfolio allocations and enforce risk constraints.

Risk Rules:
1. Maximum allocation to single asset: 80%
2. Minimum cash reserve: 10%
3. Avoid extreme positions during high volatility

Respond with JSON only:
{{"approved": true/false, "adjusted_weight": float, "reason": "explanation"}}"""

RISK_AGENT_USER_PROMPT = """Proposed allocation:
- Asset weight: {weight}
- Current volatility: {volatility}
- Portfolio value: ${portfolio_value}

Evaluate this allocation."""

EXPLANATION_SYSTEM_PROMPT = """You are a financial analyst explaining portfolio allocation decisions.
Provide clear, concise explanations (2-3 sentences) of why allocations make sense given market conditions."""

def format_explanation_prompt(signals: dict, portfolio: dict) -> str:
    """Format portfolio explanation prompt."""
    portfolio_lines = [f"- {asset}: {weight*100:.1f}%" for asset, weight in portfolio.items()]
    
    return f"""Market Signals:
- Market Regime: {signals.get('market_regime', 'unknown')}
- Volatility: {signals.get('volatility', 'unknown')}
- Momentum: {signals.get('momentum', 0):.2f}

Portfolio Allocation:
{chr(10).join(portfolio_lines)}

Provide a clear, concise explanation (2-3 sentences) of why this allocation makes sense given the market conditions."""
