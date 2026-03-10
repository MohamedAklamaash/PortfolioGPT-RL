"""Dynamic asset selection and allocation."""
from typing import Dict, List, Tuple
from utils.assets import ASSET_UNIVERSE, ASSET_SCORING, SECTOR_WEIGHTS, DEFAULT_TOP_K

class AssetSelector:
    """Select top-K assets from N-asset universe based on market conditions."""
    
    def score_asset(self, asset_key: str, asset_info: Dict, signals: Dict) -> float:
        """Score an asset based on type, sector, and market conditions."""
        asset_type = asset_info["type"]
        sector = asset_info.get("sector", "Diversified")
        
        # Base score by asset type
        base_score = ASSET_SCORING.get(asset_type, {}).get("base_score", 0.5)
        
        # Sector preference
        sector_weight = SECTOR_WEIGHTS.get(sector, 1.0)
        
        # Market regime adjustment
        regime = signals.get("market_regime", "sideways")
        if regime == "bullish":
            if asset_type == "equity":
                base_score *= 1.3
            elif asset_type == "cash":
                base_score *= 0.7
        elif regime == "bearish":
            if asset_type == "cash":
                base_score *= 1.5
            elif asset_type == "equity":
                base_score *= 0.7
        
        # Volatility adjustment
        volatility = signals.get("volatility", "moderate")
        if volatility == "high":
            volatility_penalty = ASSET_SCORING.get(asset_type, {}).get("volatility_penalty", 0.2)
            base_score *= (1 - volatility_penalty)
        
        return base_score * sector_weight
    
    def select_top_k(self, signals: Dict, k: int = DEFAULT_TOP_K) -> List[Tuple[str, Dict, float]]:
        """Select top-K assets from universe based on scores."""
        # Score all assets
        scored_assets = []
        for asset_key, asset_info in ASSET_UNIVERSE.items():
            if asset_key == "CASH":
                # Always include cash
                scored_assets.append((asset_key, asset_info, 999.0))
            else:
                score = self.score_asset(asset_key, asset_info, signals)
                scored_assets.append((asset_key, asset_info, score))
        
        # Sort by score descending
        scored_assets.sort(key=lambda x: x[2], reverse=True)
        
        # Return top-K (including cash which has highest score)
        return scored_assets[:k]
    
    def allocate_weights(self, selected_assets: List[Tuple[str, Dict, float]], 
                        equity_allocation: float) -> Dict[str, float]:
        """Allocate weights to selected assets based on scores."""
        # Separate cash from other assets
        cash_weight = 1 - equity_allocation
        
        # Get non-cash assets
        non_cash_assets = [(k, info, score) for k, info, score in selected_assets if k != "CASH"]
        
        if not non_cash_assets or equity_allocation == 0:
            return {"Cash": 1.0}
        
        # Calculate total score for normalization
        total_score = sum(score for _, _, score in non_cash_assets)
        
        # Allocate equity portion based on scores
        portfolio = {}
        for asset_key, asset_info, score in non_cash_assets:
            weight = (score / total_score) * equity_allocation
            portfolio[asset_info["name"]] = weight
        
        portfolio["Cash"] = cash_weight
        
        return portfolio
