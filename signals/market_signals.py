import numpy as np
import pandas as pd
from typing import Dict, Literal

MarketRegime = Literal["bullish", "bearish", "sideways"]
VolatilityState = Literal["low", "moderate", "high"]

class MarketSignals:
    def detect_regime(self, df: pd.DataFrame) -> MarketRegime:
        """Detect market regime from price data."""
        if df.empty or len(df) < 20:
            return "sideways"
        
        returns = df['close'].pct_change().dropna()
        if len(returns) < 20:
            return "sideways"
            
        recent_return = float(returns.tail(20).mean())
        
        if recent_return > 0.001:
            return "bullish"
        elif recent_return < -0.001:
            return "bearish"
        return "sideways"
    
    def detect_volatility(self, df: pd.DataFrame) -> VolatilityState:
        """Detect volatility state."""
        if df.empty or len(df) < 20:
            return "moderate"
        
        returns = df['close'].pct_change().dropna()
        if len(returns) < 20:
            return "moderate"
            
        volatility = float(returns.tail(20).std())
        
        if volatility < 0.015:
            return "low"
        elif volatility > 0.03:
            return "high"
        return "moderate"
    
    def momentum_signal(self, df: pd.DataFrame) -> float:
        """Calculate momentum signal (-1 to 1)."""
        if df.empty or len(df) < 10:
            return 0.0
        
        returns = df['close'].pct_change().dropna()
        if len(returns) < 10:
            return 0.0
            
        momentum = float(returns.tail(10).mean() * 100)
        return float(np.clip(momentum, -1, 1))
    
    def extract_signals(self, df: pd.DataFrame) -> Dict:
        """Extract all market signals."""
        return {
            "market_regime": self.detect_regime(df),
            "volatility": self.detect_volatility(df),
            "momentum": self.momentum_signal(df)
        }
