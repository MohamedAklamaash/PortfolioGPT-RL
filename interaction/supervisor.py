"""Natural-language goal parsing."""
import re
from dataclasses import dataclass

RISK_LEVELS = ("conservative", "balanced", "aggressive")

_RISK_WORDS = {
    "conservative": ("conservative", "safe", "low risk", "low-risk", "defensive",
                     "preserve", "cautious"),
    "aggressive": ("aggressive", "high risk", "high-risk", "growth", "risky",
                   "maximize", "maximise"),
    "balanced": ("balanced", "moderate", "medium"),
}

_SUFFIX = {"k": 1e3, "thousand": 1e3, "lakh": 1e5, "lac": 1e5, "l": 1e5,
           "cr": 1e7, "crore": 1e7, "m": 1e6, "million": 1e6}


@dataclass(frozen=True)
class Mandate:
    """Parsed investment intent."""

    capital: float
    risk: str


class Supervisor:
    """Interprets the user's request."""

    def parse(self, text, default_capital=100000.0, default_risk="balanced"):
        """Goal text to mandate."""
        text = (text or "").lower()
        return Mandate(self._amount(text, default_capital), self._risk(text, default_risk))

    def _amount(self, text, default):
        match = re.search(r"([0-9][0-9,]*\.?[0-9]*)\s*(crore|cr|lakh|lac|million|thousand|[klm])?",
                          text)
        if not match:
            return default
        value = float(match.group(1).replace(",", ""))
        unit = match.group(2)
        if unit in _SUFFIX:
            value *= _SUFFIX[unit]
        return value if value > 0 else default

    def _risk(self, text, default):
        for level in ("aggressive", "conservative", "balanced"):
            if any(word in text for word in _RISK_WORDS[level]):
                return level
        return default
