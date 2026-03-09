from langchain_core.prompts import ChatPromptTemplate
from utils.llm_factory import LLMFactory
from utils.prompts import RISK_AGENT_SYSTEM_PROMPT, RISK_AGENT_USER_PROMPT
import json

class RiskAgent:
    """Risk management agent that validates and adjusts portfolio allocations."""
    
    def __init__(self):
        self.llm = LLMFactory.create_llm()
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", RISK_AGENT_SYSTEM_PROMPT),
            ("user", RISK_AGENT_USER_PROMPT)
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
