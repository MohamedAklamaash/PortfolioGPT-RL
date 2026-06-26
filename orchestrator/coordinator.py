"""Supervised multi-specialist coordinator."""
import numpy as np

from guardrails.verifier import Verifier
from routing.router import REGIME_MAP, Router
from routing.soft_regime import REGIMES, SoftRegimeDetector
from strategies.bank import build_specialists
from strategies.base import Strategy


class Coordinator(Strategy):
    """Route, verify, degrade safely."""

    name = "coordinator"

    def __init__(self, specialists=None, router=None, verifier=None,
                 fallback="defensive_cash", cash="CASH", timesteps=15000, seed=7, lookback=20,
                 blend=False, regime_model=None):
        self.specialists = specialists or build_specialists(timesteps, seed, lookback)
        self.router = router or Router()
        self.verifier = verifier or Verifier(cash=cash)
        self.fallback = fallback
        self.cash = cash
        self.blend = blend
        self.regime_model = regime_model or (SoftRegimeDetector(cash=cash) if blend else None)
        self.bank = {}
        self.provenance = []
        self._prev = None

    def fit(self, prices):
        self.bank = {s.name: s.fit(prices) for s in self.specialists}
        if self.regime_model is not None:
            self.regime_model.fit(prices)
        return self

    def reset(self):
        for s in self.bank.values():
            s.reset()
        if hasattr(self.router, "reset"):
            self.router.reset()
        if self.regime_model is not None:
            self.regime_model.reset()
        self._prev = None
        self.provenance = []

    def weights(self, history):
        return self._blend_weights(history) if self.blend else self._hard_weights(history)

    def _hard_weights(self, history):
        k = history.shape[1]
        prev = self._prev if self._prev is not None else np.zeros(k)
        decision = self.router.route(history)
        w, used, status = self._safe_weights(decision.specialist, history, k)
        result = self.verifier.check(prev, w, history)
        if not result.accepted:
            w, used, status = self._revise(prev, w, used, result, history, k)
        self._prev = w
        self.provenance.append({
            "regime": decision.regime.label,
            "confidence": round(decision.regime.confidence, 3),
            "routed": decision.specialist,
            "used": used,
            "status": status,
        })
        return w

    def _blend_weights(self, history):
        k = history.shape[1]
        prev = self._prev if self._prev is not None else np.zeros(k)
        post = self.regime_model.posterior(history)
        blended = np.zeros(k)
        for regime in REGIMES:
            p = post.get(regime, 0.0)
            if p < 1e-3:
                continue
            w, _, _ = self._safe_weights(REGIME_MAP.get(regime, self.fallback), history, k)
            blended += p * w
        if blended.sum() <= 0:
            blended, used, status = self._safe_weights(self.fallback, history, k)
        else:
            blended, used, status = blended / blended.sum(), "blend", "blend"
        result = self.verifier.check(prev, blended, history)
        if not result.accepted:
            blended, used, status = self._revise(prev, blended, used, result, history, k)
        self._prev = blended
        dominant = max(REGIMES, key=lambda r: post.get(r, 0.0))
        self.provenance.append({
            "regime": dominant,
            "confidence": round(post[dominant], 3),
            "routed": "blend",
            "used": used,
            "status": status,
            "posterior": {r: round(post[r], 3) for r in REGIMES},
        })
        return blended

    def _revise(self, prev, w, used, result, history, k):
        if result.reason == "concentration_breach":
            repaired = self.verifier.repair(w, history)
            if self.verifier.check(prev, repaired, history).accepted:
                return repaired, used, f"repaired:{used}"
        w, used, _ = self._safe_weights(self.fallback, history, k)
        return w, used, f"reject:{result.reason}->{used}"

    def _safe_weights(self, name, history, k):
        spec = self.bank.get(name)
        if spec is not None:
            try:
                w = self._clean(spec.weights(history), k)
                return w, name, "ok"
            except Exception:
                pass
        fb = self.bank.get(self.fallback)
        if fb is not None and name != self.fallback:
            try:
                return self._clean(fb.weights(history), k), self.fallback, "specialist_fail"
            except Exception:
                pass
        return self._hard_fallback(history, k), "cash", "hard_fallback"

    def _clean(self, weights, k):
        w = np.asarray(weights, dtype=float).reshape(-1)
        if w.shape[0] != k or not np.isfinite(w).all() or w.sum() <= 0:
            raise ValueError("invalid weights")
        w = np.clip(w, 0.0, None)
        return w / w.sum()

    def _hard_fallback(self, history, k):
        w = np.zeros(k)
        cols = list(history.columns)
        if self.cash in cols:
            w[cols.index(self.cash)] = 1.0
        else:
            w[:] = 1.0 / k
        return w
