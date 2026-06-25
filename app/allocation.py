"""Coordinator-backed allocation service."""
import numpy as np

from guardrails.verifier import Verifier
from interaction.explainer import Explainer

RISK_CAP = {"conservative": 0.35, "balanced": 0.6, "aggressive": 0.85}

_explainer = Explainer()


def allocate(coordinator, closes, capital=100000.0, risk="balanced", cash="CASH", top_n=12):
    """Produce an allocation snapshot."""
    coordinator.verifier = Verifier(max_weight=RISK_CAP.get(risk, 0.6), cash=cash)
    coordinator.reset()
    weights = np.asarray(coordinator.weights(closes), dtype=float)
    record = coordinator.provenance[-1]
    symbols = list(closes.columns)

    pairs = sorted(zip(symbols, weights), key=lambda x: x[1], reverse=True)
    holdings = [
        {"symbol": s, "weight": round(float(w), 4),
         "percentage": round(float(w) * 100, 2),
         "rupees": round(capital * float(w), 2)}
        for s, w in pairs if w > 1e-4
    ][:top_n]

    top_symbol, top_w = pairs[0]
    decision = {
        "regime": record["regime"],
        "confidence": record["confidence"],
        "routed": record["routed"],
        "used": record["used"],
        "status": record["status"],
        "top_holding": (top_symbol, float(top_w) * 100),
    }
    explanation = _explainer.explain(decision)
    return {
        "capital": capital,
        "risk": risk,
        "regime": record["regime"],
        "confidence": record["confidence"],
        "routed_specialist": record["routed"],
        "applied_specialist": record["used"],
        "guardrail_status": record["status"],
        "holdings": holdings,
        "explanation": explanation,
        "explanation_grounded": _explainer.verify(explanation, decision),
    }
