"""Grounded allocation explanations."""
_REGIME_PHRASE = {
    "bull": "an uptrending market",
    "bear": "a declining market",
    "high_vol": "an elevated-volatility market",
    "neutral": "a directionless market",
}


class Explainer:
    """Numbers-grounded narrative."""

    def explain(self, decision):
        """Build factual explanation."""
        regime = decision["regime"]
        phrase = _REGIME_PHRASE.get(regime, "the current market")
        top_name, top_pct = decision["top_holding"]
        used = decision["used"]
        routed = decision["routed"]
        status = decision["status"]
        lines = [
            f"The router detected {phrase} (regime: {regime}, "
            f"confidence {decision['confidence']:.0%}) and selected the {routed} specialist.",
            f"After guardrail review the {used} allocation was applied; "
            f"largest position is {top_name} at {top_pct:.1f}%.",
        ]
        if status != "ok":
            lines.append(f"Guardrail action: {status}.")
        lines.append("Simulation only. Not investment advice.")
        return " ".join(lines)

    def verify(self, text, decision):
        """Check claims match decision."""
        top_name, top_pct = decision["top_holding"]
        checks = [
            decision["regime"] in text,
            decision["used"] in text,
            f"{top_pct:.1f}%" in text,
            top_name in text,
        ]
        return all(checks)
