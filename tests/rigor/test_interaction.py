from interaction.explainer import Explainer
from interaction.supervisor import Supervisor


def test_supervisor_parses_amount_and_risk():
    m = Supervisor().parse("invest 50000 aggressively")
    assert m.capital == 50000
    assert m.risk == "aggressive"


def test_supervisor_handles_lakh_suffix():
    m = Supervisor().parse("put 2 lakh in safe assets")
    assert m.capital == 200000
    assert m.risk == "conservative"


def test_supervisor_defaults():
    m = Supervisor().parse("")
    assert m.capital == 100000.0
    assert m.risk == "balanced"


def _decision():
    return {
        "regime": "bull",
        "confidence": 0.8,
        "routed": "momentum",
        "used": "momentum",
        "status": "ok",
        "top_holding": ("TCS.BSE", 42.0),
    }


def test_explainer_is_grounded():
    text = Explainer().explain(_decision())
    assert Explainer().verify(text, _decision())
    assert "42.0%" in text


def test_explainer_detects_hallucination():
    tampered = "The market is bearish and we bought nothing."
    assert not Explainer().verify(tampered, _decision())
