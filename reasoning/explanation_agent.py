from typing import Dict
from utils.llm_factory import LLMFactory
from utils.prompts import EXPLANATION_SYSTEM_PROMPT, format_explanation_prompt

class ExplanationAgent:
    def __init__(self):
        self.llm = LLMFactory.create_llm()
    
    def generate_explanation(self, signals: Dict, portfolio: Dict) -> str:
        """Generate natural language explanation from signals and portfolio."""
        prompt = format_explanation_prompt(signals, portfolio)
        response = self.llm.invoke(prompt)
        return response.content if hasattr(response, 'content') else str(response)
