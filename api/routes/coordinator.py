"""Coordinator allocation endpoints."""
import json
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api.core.state import app_state
from app.allocation import allocate
from interaction.supervisor import Supervisor

router = APIRouter(prefix="/coordinator", tags=["coordinator"])
supervisor = Supervisor()
LEADERBOARD = Path("runs/latest_leaderboard.json")


class AllocateRequest(BaseModel):
    prompt: Optional[str] = None
    capital: float = 100000.0
    risk: str = "balanced"


@router.post("/allocate")
def post_allocate(req: AllocateRequest):
    """Route, allocate, explain."""
    if app_state.coordinator is None:
        raise HTTPException(status_code=503, detail="Coordinator not ready")
    capital, risk = req.capital, req.risk
    if req.prompt:
        mandate = supervisor.parse(req.prompt, default_capital=req.capital, default_risk=req.risk)
        capital, risk = mandate.capital, mandate.risk
    result = allocate(app_state.coordinator, app_state.closes, capital=capital, risk=risk)
    result["mandate"] = {"capital": capital, "risk": risk, "from_prompt": bool(req.prompt)}
    return result


@router.get("/system")
def get_system():
    """Bank and asset status."""
    if app_state.coordinator is None:
        raise HTTPException(status_code=503, detail="Coordinator not ready")
    return {
        "ready": True,
        "specialists": list(app_state.coordinator.bank.keys()),
        "assets": list(app_state.closes.columns),
        "fallback": app_state.coordinator.fallback,
    }


@router.get("/leaderboard")
def get_leaderboard():
    """Cached out-of-sample metrics."""
    if not LEADERBOARD.exists():
        return {"available": False, "rows": {}}
    return {"available": True, "rows": json.loads(LEADERBOARD.read_text())}
