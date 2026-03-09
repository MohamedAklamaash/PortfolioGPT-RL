from langchain_core.prompts import ChatPromptTemplate
from agents.llm_factory import LLMFactory
import json

class RiskAgent:
    """Risk management agent that validates and adjusts portfolio allocations."""
    
    def __init__(self):
        self.llm = LLMFactory.create_llm()
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a risk management expert for portfolio trading.
Your job is to evaluate proposed portfolio allocations and enforce risk constraints.

Risk Rules:
1. Maximum allocation to single asset: 80%
2. Minimum cash reserve: 10%
3. Avoid extreme positions during high volatility

Respond with JSON only:
{{"approved": true/false, "adjusted_weight": float, "reason": "explanation"}}"""),
            ("user", """Proposed allocation:
- Asset weight: {weight}
- Current volatility: {volatility}
- Portfolio value: ${portfolio_value}

Evaluate this allocation.""")
        ])
    
    def evaluate(self, weight: float, volatility: float, portfolio_value: float) -> dict:
        """Evaluate and potentially adjust portfolio weight."""
        chain = self.prompt | self.llm
        
        response = chain.invoke({
            "weight": weight,
            "volatility": volatility,
            "portfolio_value": portfolio_value
        })
        
        try:
            result = json.loads(response.content)
        except json.JSONDecodeError:
            # Fallback: apply simple rules
            adjusted = min(weight, 0.8)
            adjusted = max(adjusted, 0.0)
            result = {
                "approved": abs(weight - adjusted) < 0.01,
                "adjusted_weight": adjusted,
                "reason": "Applied default risk constraints"
            }
        
        return result
