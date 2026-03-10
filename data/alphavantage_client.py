import os
import requests
import pandas as pd
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class AlphaVantageClient:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or os.getenv("ALPHA_VANTAGE_API_KEY")
        self.base_url = base_url or os.getenv("ALPHA_VANTAGE_BASE_URL", "https://www.alphavantage.co/query")
        if not self.api_key:
            raise ValueError("Alpha Vantage API key required")
    
    def fetch_daily(self, symbol: str, outputsize: str = "full") -> pd.DataFrame:
        """Fetch daily OHLCV data for a symbol."""
        params = {
            "function": "TIME_SERIES_DAILY",
            "symbol": symbol,
            "outputsize": outputsize,
            "apikey": self.api_key
        }
        
        response = requests.get(self.base_url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if "Error Message" in data:
            raise ValueError(f"API Error: {data['Error Message']}")
        
        if "Information" in data:
            raise ValueError(f"Rate limit: {data['Information']}")
        
        if "Time Series (Daily)" not in data:
            raise ValueError(f"Unexpected response: {list(data.keys())}")
        
        ts = data["Time Series (Daily)"]
        df = pd.DataFrame.from_dict(ts, orient="index")
        df.columns = ["open", "high", "low", "close", "volume"]
        df.index = pd.to_datetime(df.index)
        df = df.sort_index()
        df = df.astype(float)
        
        return df
