import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, Activity, DollarSign } from 'lucide-react';
import { Button } from './components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './components/ui/card';
import { Input } from './components/ui/input';
import { api } from './services/api';

function App() {
  const [loading, setLoading] = useState(false);
  const [investmentAmount, setInvestmentAmount] = useState<number>(10000);
  const [portfolioIdea, setPortfolioIdea] = useState<any>(null);
  const [marketSignals, setMarketSignals] = useState<any>(null);

  const fetchIntelligence = async () => {
    setLoading(true);
    try {
      const [signals, idea] = await Promise.all([
        api.getMarketSignals(),
        api.getPortfolioIdea(investmentAmount),
      ]);
      setMarketSignals(signals);
      setPortfolioIdea(idea);
    } catch (error) {
      console.error('Error fetching intelligence:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIntelligence();
  }, []);

  const getRegimeColor = (regime: string) => {
    switch (regime) {
      case 'bullish': return 'text-green-600';
      case 'bearish': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getVolatilityColor = (volatility: string) => {
    switch (volatility) {
      case 'low': return 'text-emerald-600';
      case 'high': return 'text-orange-600';
      default: return 'text-amber-600';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-4xl font-bold text-slate-900 mb-2">
            Portfolio Optimizer
          </h1>
          <p className="text-slate-600">
            Portfolio allocation powered by reinforcement learning
          </p>
        </motion.div>

        {/* Market Signals */}
        {marketSignals && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8"
          >
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-muted-foreground flex items-center gap-2">
                  <TrendingUp className="w-4 h-4" />
                  Market Regime
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className={`text-2xl font-bold capitalize ${getRegimeColor(marketSignals.market_regime)}`}>
                  {marketSignals.market_regime}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-muted-foreground flex items-center gap-2">
                  <Activity className="w-4 h-4" />
                  Volatility
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className={`text-2xl font-bold capitalize ${getVolatilityColor(marketSignals.volatility)}`}>
                  {marketSignals.volatility}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-muted-foreground flex items-center gap-2">
                  <DollarSign className="w-4 h-4" />
                  Momentum
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-slate-900">
                  {marketSignals.momentum.toFixed(3)}
                </div>
              </CardContent>
            </Card>
          </motion.div>
        )}

        {/* Portfolio Input */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <Card className="mb-8">
            <CardHeader>
              <CardTitle>Get Portfolio Allocation</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex gap-4">
                <div className="flex-1">
                  <label className="text-sm font-medium text-slate-700 mb-2 block">
                    Investment Amount (₹)
                  </label>
                  <Input
                    type="number"
                    value={investmentAmount}
                    onChange={(e) => setInvestmentAmount(Number(e.target.value))}
                    className="text-lg"
                  />
                </div>
                <div className="flex items-end">
                  <Button
                    onClick={fetchIntelligence}
                    disabled={loading}
                    size="lg"
                    className="min-w-[140px]"
                  >
                    {loading ? 'Analyzing...' : 'Analyze'}
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Portfolio Allocation */}
        {portfolioIdea && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <Card className="mb-8">
              <CardHeader>
                <CardTitle>Recommended Allocation</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
                  {Object.entries(portfolioIdea.portfolio.percentage).map(([asset, pct]: [string, any], index) => (
                    <motion.div
                      key={asset}
                      initial={{ opacity: 0, scale: 0.9 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ delay: 0.4 + index * 0.05 }}
                      className="p-4 rounded-lg border bg-card hover:shadow-md transition-shadow"
                    >
                      <div className="font-semibold text-slate-900 mb-2">{asset}</div>
                      <div className="text-2xl font-bold text-primary mb-1">
                        {pct.toFixed(1)}%
                      </div>
                      <div className="text-sm text-muted-foreground">
                        ₹{portfolioIdea.portfolio.rupees[asset].toLocaleString('en-IN', { maximumFractionDigits: 0 })}
                      </div>
                    </motion.div>
                  ))}
                </div>

                <div className="p-4 rounded-lg bg-amber-50 border border-amber-200">
                  <div className="font-semibold text-amber-900 mb-2">Reasoning</div>
                  <p className="text-amber-800 leading-relaxed">{portfolioIdea.explanation}</p>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        )}

        {/* Footer */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="text-center text-sm text-slate-500 mt-8"
        >
          <p>Educational platform • Not financial advice • For research purposes only</p>
        </motion.div>
      </div>
    </div>
  );
}

export default App;
