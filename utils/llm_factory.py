import os
from dotenv import load_dotenv

load_dotenv()

class LLMFactory:
    """Generic LLM factory supporting multiple providers."""
    
    @staticmethod
    def create_llm():
        """Create LLM instance based on environment configuration."""
        provider = os.getenv("LLM_PROVIDER", "openai")
        model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        temperature = float(os.getenv("LLM_TEMPERATURE", "0.0"))
        
        if provider == "openai":
            from langchain_openai import ChatOpenAI

            api_key = os.getenv("INTERNAL_OPENAI_KEY")
            if not api_key:
                raise ValueError("INTERNAL_OPENAI_KEY not found in environment")

            return ChatOpenAI(
                model=model,
                temperature=temperature,
                api_key=api_key
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
