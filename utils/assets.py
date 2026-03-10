"""Asset universe configuration."""

# Full asset universe for portfolio allocation
ASSET_UNIVERSE = {
    # Indian Large Cap Equities
    "RELIANCE.BSE": {"name": "Reliance Industries", "type": "equity", "region": "India", "sector": "Energy"},
    "TCS.BSE": {"name": "Tata Consultancy Services", "type": "equity", "region": "India", "sector": "IT"},
    "INFY.BSE": {"name": "Infosys", "type": "equity", "region": "India", "sector": "IT"},
    "HDFCBANK.BSE": {"name": "HDFC Bank", "type": "equity", "region": "India", "sector": "Banking"},
    "ICICIBANK.BSE": {"name": "ICICI Bank", "type": "equity", "region": "India", "sector": "Banking"},
    "HINDUNILVR.BSE": {"name": "Hindustan Unilever", "type": "equity", "region": "India", "sector": "FMCG"},
    "BHARTIARTL.BSE": {"name": "Bharti Airtel", "type": "equity", "region": "India", "sector": "Telecom"},
    "ITC.BSE": {"name": "ITC Limited", "type": "equity", "region": "India", "sector": "FMCG"},
    "KOTAKBANK.BSE": {"name": "Kotak Mahindra Bank", "type": "equity", "region": "India", "sector": "Banking"},
    "LT.BSE": {"name": "Larsen & Toubro", "type": "equity", "region": "India", "sector": "Infrastructure"},
    "AXISBANK.BSE": {"name": "Axis Bank", "type": "equity", "region": "India", "sector": "Banking"},
    "WIPRO.BSE": {"name": "Wipro", "type": "equity", "region": "India", "sector": "IT"},
    "MARUTI.BSE": {"name": "Maruti Suzuki", "type": "equity", "region": "India", "sector": "Auto"},
    "SUNPHARMA.BSE": {"name": "Sun Pharma", "type": "equity", "region": "India", "sector": "Pharma"},
    "TITAN.BSE": {"name": "Titan Company", "type": "equity", "region": "India", "sector": "Consumer"},
    
    # Indian Indices
    "^NSEI": {"name": "Nifty 50", "type": "index", "region": "India", "sector": "Diversified"},
    "^BSESN": {"name": "BSE Sensex", "type": "index", "region": "India", "sector": "Diversified"},
    "NIFTYJR": {"name": "Nifty Next 50", "type": "index", "region": "India", "sector": "MidCap"},
    
    # Global Indices
    "^GSPC": {"name": "S&P 500", "type": "index", "region": "US", "sector": "Diversified"},
    "^DJI": {"name": "Dow Jones", "type": "index", "region": "US", "sector": "Diversified"},
    "^IXIC": {"name": "NASDAQ", "type": "index", "region": "US", "sector": "Tech"},
    "^FTSE": {"name": "FTSE 100", "type": "index", "region": "UK", "sector": "Diversified"},
    "^N225": {"name": "Nikkei 225", "type": "index", "region": "Japan", "sector": "Diversified"},
    
    # Commodities
    "GC=F": {"name": "Gold", "type": "commodity", "region": "Global", "sector": "Precious Metals"},
    "SI=F": {"name": "Silver", "type": "commodity", "region": "Global", "sector": "Precious Metals"},
    "CL=F": {"name": "Crude Oil", "type": "commodity", "region": "Global", "sector": "Energy"},
    "HG=F": {"name": "Copper", "type": "commodity", "region": "Global", "sector": "Industrial Metals"},
    
    # Cash
    "CASH": {"name": "Cash Reserve", "type": "cash", "region": "India", "sector": "Cash"}
}

# Scoring weights for asset selection
ASSET_SCORING = {
    "equity": {"base_score": 1.0, "volatility_penalty": 0.3},
    "index": {"base_score": 0.9, "volatility_penalty": 0.2},
    "commodity": {"base_score": 0.7, "volatility_penalty": 0.1},
    "cash": {"base_score": 0.5, "volatility_penalty": 0.0}
}

# Sector diversification preferences
SECTOR_WEIGHTS = {
    "IT": 1.2,
    "Banking": 1.1,
    "Energy": 1.0,
    "FMCG": 0.9,
    "Pharma": 0.9,
    "Diversified": 1.3,
    "Precious Metals": 0.8,
    "Cash": 1.0
}

# Default top-K selection
DEFAULT_TOP_K = 9
