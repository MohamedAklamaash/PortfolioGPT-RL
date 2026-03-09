from agents.risk_agent import RiskAgent
import numpy as np

class DecisionEngine:
    """Orchestrates RL policy with AI agents to produce final allocations."""
    
    def __init__(self, rl_model, risk_agent=None):
        self.rl_model = rl_model
        self.risk_agent = risk_agent or RiskAgent()
    
    def decide(self, observation, volatility, portfolio_value):
        """
        Generate final portfolio allocation.
        
        Args:
            observation: Current state for RL model
            volatility: Current market volatility
            portfolio_value: Current portfolio value
            
        Returns:
            dict with final_weight, rl_weight, risk_approved, reason
        """
        # Get RL policy recommendation
        rl_action, _ = self.rl_model.predict(observation, deterministic=True)
        rl_weight = float(rl_action[0])
        
        # Risk agent evaluation
        risk_result = self.risk_agent.evaluate(
            weight=rl_weight,
            volatility=volatility,
            portfolio_value=portfolio_value
        )
        
        # Final decision
        final_weight = risk_result['adjusted_weight']
        
        return {
            'final_weight': final_weight,
            'rl_weight': rl_weight,
            'risk_approved': risk_result['approved'],
            'risk_reason': risk_result['reason'],
            'adjustment': final_weight - rl_weight
        }
