from typing import Dict

class AllocationEngine:
    def convert_to_rupees(self, investment_amount: float, portfolio_weights: Dict[str, float]) -> Dict:
        """Convert portfolio weights to rupee allocations."""
        percentage_allocation = {k: v * 100 for k, v in portfolio_weights.items()}
        rupee_allocation = {k: investment_amount * v for k, v in portfolio_weights.items()}
        
        return {
            "investment_amount": investment_amount,
            "percentage_allocation": percentage_allocation,
            "rupee_allocation": rupee_allocation
        }
