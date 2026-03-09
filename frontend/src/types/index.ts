export interface PortfolioMetrics {
  portfolio_value: number;
  cash: number;
  total_return: number;
  total_trades: number;
  max_drawdown: number;
}

export interface HistoryPoint {
  timestamp: string;
  value: number;
}

export interface Trade {
  timestamp: string;
  symbol: string;
  action: string;
  shares: number;
  price: number;
  value: number;
  cost: number;
}
