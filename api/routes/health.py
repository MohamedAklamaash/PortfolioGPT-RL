"""Health check endpoints."""
from fastapi import APIRouter
from api.core.state import app_state

router = APIRouter(tags=["health"])

@router.get("/")
def root():
    """Root endpoint."""
    return {
        "status": "running",
        "message": "RL Portfolio Optimizer API",
        "version": "1.0.0"
    }

@router.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "system_initialized": app_state.trader is not None,
        "current_step": app_state.current_step
    }
