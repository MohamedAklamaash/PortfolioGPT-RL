import pandas as pd
import numpy as np
from features import technical_indicators as ti

class FeatureBuilder:
    def __init__(self):
        self.feature_names = []
    
    def build(self, df: pd.DataFrame) -> pd.DataFrame:
        """Build feature matrix from OHLCV data."""
        features = pd.DataFrame(index=df.index)
        
        # Returns
        features['returns'] = ti.log_returns(df['close'])
        
        # Volatility
        features['volatility_20'] = ti.volatility(features['returns'], 20)
        
        # RSI
        features['rsi_14'] = ti.rsi(df['close'], 14)
        
        # MACD
        macd_df = ti.macd(df['close'])
        features['macd'] = macd_df['macd']
        features['macd_signal'] = macd_df['signal']
        features['macd_hist'] = macd_df['histogram']
        
        # Moving averages
        features['sma_20'] = ti.sma(df['close'], 20)
        features['sma_50'] = ti.sma(df['close'], 50)
        features['price_to_sma20'] = df['close'] / features['sma_20']
        
        # Volume
        features['volume_momentum'] = ti.volume_momentum(df['volume'], 20)
        
        # Drop NaN rows
        features = features.dropna()
        
        self.feature_names = features.columns.tolist()
        return features
