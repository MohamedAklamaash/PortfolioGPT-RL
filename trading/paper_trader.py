import pandas as pd
from datetime import datetime

class PaperTrader:
    """Simulates portfolio trading without real capital."""
    
    def __init__(self, initial_cash=100000, transaction_cost=0.001):
        self.initial_cash = initial_cash
        self.transaction_cost = transaction_cost
        self.reset()
    
    def reset(self):
        """Reset portfolio to initial state."""
        self.cash = self.initial_cash
        self.holdings = {}  # {symbol: quantity}
        self.portfolio_value = self.initial_cash
        self.trade_history = []
        self.value_history = [{'timestamp': datetime.now(), 'value': self.initial_cash}]
    
    def execute_trade(self, symbol, target_weight, current_price):
        """
        Execute trade to reach target portfolio weight.
        
        Args:
            symbol: Asset symbol
            target_weight: Target weight (0-1)
            current_price: Current asset price
        """
        target_value = self.portfolio_value * target_weight
        current_value = self.holdings.get(symbol, 0) * current_price
        trade_value = target_value - current_value
        
        if abs(trade_value) < 1:  # Skip tiny trades
            return
        
        # Calculate shares and cost
        shares = trade_value / current_price if current_price > 0 else 0
        cost = abs(trade_value) * self.transaction_cost
        
        # Execute
        if trade_value > 0:  # Buy
            if self.cash >= trade_value + cost:
                self.holdings[symbol] = self.holdings.get(symbol, 0) + shares
                self.cash -= (trade_value + cost)
                action = "BUY"
            else:
                return  # Insufficient cash
        else:  # Sell
            self.holdings[symbol] = self.holdings.get(symbol, 0) + shares
            self.cash -= (trade_value - cost)
            action = "SELL"
        
        # Record trade
        self.trade_history.append({
            'timestamp': datetime.now(),
            'symbol': symbol,
            'action': action,
            'shares': abs(shares),
            'price': current_price,
            'value': abs(trade_value),
            'cost': cost
        })
    
    def update_portfolio_value(self, prices):
        """
        Update portfolio value based on current prices.
        
        Args:
            prices: Dict of {symbol: price}
        """
        holdings_value = sum(
            qty * prices.get(symbol, 0) 
            for symbol, qty in self.holdings.items()
        )
        self.portfolio_value = self.cash + holdings_value
        
        self.value_history.append({
            'timestamp': datetime.now(),
            'value': self.portfolio_value
        })
    
    def get_metrics(self):
        """Calculate performance metrics."""
        total_return = (self.portfolio_value / self.initial_cash) - 1
        
        values = [v['value'] for v in self.value_history]
        peak = max(values)
        drawdown = (peak - self.portfolio_value) / peak if peak > 0 else 0
        
        return {
            'portfolio_value': self.portfolio_value,
            'cash': self.cash,
            'total_return': total_return,
            'total_trades': len(self.trade_history),
            'max_drawdown': drawdown
        }
    
    def get_trade_history(self):
        """Return trade history as DataFrame."""
        return pd.DataFrame(self.trade_history) if self.trade_history else pd.DataFrame()
