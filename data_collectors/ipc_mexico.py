"""
IPC México Data Collector
Real-time tracking of Mexico's main stock index
With rate limiting and caching support
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import logging
from typing import Dict, Optional
import json
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import SYMBOLS, ALERT_THRESHOLDS

# Try to import utils, fallback if not available
try:
    from utils.rate_limiter import rate_limiter, data_cache, with_retry
    HAS_UTILS = True
except ImportError:
    HAS_UTILS = False
    def with_retry(max_retries=3, delay=2.0):
        def decorator(func):
            return func
        return decorator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IPCCollector:
    def __init__(self):
        self.symbol = SYMBOLS['ipc_mexico']
        self.data_cache = {}
        self.last_successful_data = None
        
    @with_retry(max_retries=3, delay=2.0)
    def get_current_data(self) -> Dict:
        """Fetch current IPC data with rate limiting and caching"""
        
        # Check cache first
        if HAS_UTILS:
            cached = data_cache.get(f'ipc_{self.symbol}')
            if cached:
                logger.info("Using cached IPC data")
                return cached
            
            # Rate limit before API call
            rate_limiter.wait()
        
        try:
            ticker = yf.Ticker(self.symbol)
            
            # Get current price
            info = ticker.info
            current_price = info.get('regularMarketPrice', 0)
            previous_close = info.get('previousClose', 0)
            
            # Handle missing data
            if not current_price:
                # Try getting from history
                hist = ticker.history(period="1d")
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                    previous_close = hist['Open'].iloc[0]
            
            if not current_price:
                raise ValueError("Could not fetch IPC price")
            
            # Calculate change
            change = current_price - previous_close
            change_percent = (change / previous_close * 100) if previous_close else 0
            
            # Get recent history for trend analysis (with separate rate limit)
            if HAS_UTILS:
                rate_limiter.wait()
            
            hist = ticker.history(period="5d")
            
            data = {
                'symbol': self.symbol,
                'current_price': float(current_price),
                'previous_close': float(previous_close),
                'change': float(change),
                'change_percent': float(change_percent),
                'volume': int(info.get('regularMarketVolume', 0)),
                'market_cap': int(info.get('marketCap', 0)),
                'timestamp': datetime.now().isoformat(),
                'currency': 'MXN',
                'market_state': info.get('marketState', 'unknown'),
                '5d_high': float(hist['High'].max()) if not hist.empty else 0,
                '5d_low': float(hist['Low'].min()) if not hist.empty else 0,
                'volatility_5d': float(hist['Close'].pct_change().std() * 100) if not hist.empty else 0,
                'data_source': 'yahoo_finance',
                'cached': False
            }
            
            # Cache successful result
            if HAS_UTILS:
                data_cache.set(f'ipc_{self.symbol}', data)
                rate_limiter.on_success()
            
            self.last_successful_data = data
            self.data_cache['latest'] = data
            
            logger.info(f"IPC: {current_price:.2f} ({change_percent:+.2f}%)")
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching IPC data: {e}")
            
            if HAS_UTILS:
                rate_limiter.on_rate_limit()
            
            # Return last successful data if available
            if self.last_successful_data:
                logger.warning("Returning last successful IPC data")
                data = self.last_successful_data.copy()
                data['cached'] = True
                data['cache_note'] = 'Using cached data due to API error'
                return data
            
            # Return demo data as last resort
            return self._get_fallback_data()
    
    def _get_fallback_data(self) -> Dict:
        """Generate fallback demo data when API is unavailable"""
        import random
        
        base_price = 67598
        change_pct = random.uniform(-1, 1)
        change = base_price * change_pct / 100
        
        logger.warning("Using fallback demo data for IPC")
        
        return {
            'symbol': self.symbol,
            'current_price': base_price + change,
            'previous_close': base_price,
            'change': change,
            'change_percent': change_pct,
            'volume': 0,
            'market_cap': 0,
            'timestamp': datetime.now().isoformat(),
            'currency': 'MXN',
            'market_state': 'fallback',
            '5d_high': base_price * 1.02,
            '5d_low': base_price * 0.98,
            'volatility_5d': 1.5,
            'data_source': 'fallback_demo',
            'cached': False,
            'fallback_note': 'API unavailable - using estimated data'
        }
    
    def get_historical_data(self, period: str = "1mo") -> pd.DataFrame:
        """Get historical IPC data"""
        if HAS_UTILS:
            rate_limiter.wait()
        
        try:
            ticker = yf.Ticker(self.symbol)
            hist = ticker.history(period=period)
            
            if hist.empty:
                logger.warning("No historical data returned")
                return pd.DataFrame()
            
            # Add technical indicators
            hist['sma_20'] = hist['Close'].rolling(window=20).mean()
            hist['volatility'] = hist['Close'].pct_change().rolling(window=20).std() * 100
            hist['daily_return'] = hist['Close'].pct_change() * 100
            
            if HAS_UTILS:
                rate_limiter.on_success()
            
            return hist
            
        except Exception as e:
            logger.error(f"Error fetching historical IPC data: {e}")
            if HAS_UTILS:
                rate_limiter.on_rate_limit()
            return pd.DataFrame()
    
    def check_alerts(self, data: Dict) -> list:
        """Check if current data triggers any alerts"""
        alerts = []
        
        if not data:
            return alerts
        
        change_pct = abs(data.get('change_percent', 0))
        
        if change_pct >= ALERT_THRESHOLDS['extreme_move']:
            alerts.append({
                'type': 'EXTREME_MOVE',
                'severity': 'urgent',
                'message': f"🚨 IPC moved {data['change_percent']:.2f}% - Extreme movement detected!",
                'data': data,
                'timestamp': datetime.now().isoformat()
            })
        elif change_pct >= ALERT_THRESHOLDS['major_move']:
            alerts.append({
                'type': 'MAJOR_MOVE', 
                'severity': 'high',
                'message': f"📈 IPC moved {data['change_percent']:.2f}% - Significant movement",
                'data': data,
                'timestamp': datetime.now().isoformat()
            })
        
        # Add data source warning if using fallback
        if data.get('data_source') == 'fallback_demo':
            alerts.append({
                'type': 'DATA_WARNING',
                'severity': 'info',
                'message': '⚠️ Using estimated data - API temporarily unavailable',
                'timestamp': datetime.now().isoformat()
            })
        
        return alerts
    
    def get_market_summary(self) -> str:
        """Generate human-readable market summary"""
        data = self.get_current_data()
        if not data:
            return "❌ Unable to fetch IPC data"
        
        direction = "subió 📈" if data['change_percent'] > 0 else "bajó 📉"
        change_abs = abs(data['change_percent'])
        
        summary = f"🇲🇽 IPC México: {data['current_price']:,.0f} puntos "
        summary += f"({direction} {change_abs:.2f}%)\n"
        summary += f"💹 Cambio: {data['change']:+,.0f} puntos\n"
        
        if data.get('volume'):
            summary += f"📊 Volumen: {data['volume']:,}\n"
        
        summary += f"🕐 Estado: {data['market_state']}"
        
        if data.get('data_source') == 'fallback_demo':
            summary += "\n⚠️ (Datos estimados - API no disponible)"
        
        return summary


if __name__ == "__main__":
    # Test the collector
    print("Testing IPC Collector with rate limiting...\n")
    
    collector = IPCCollector()
    data = collector.get_current_data()
    print(json.dumps(data, indent=2, default=str))
    
    alerts = collector.check_alerts(data)
    if alerts:
        print("\nAlerts:")
        for alert in alerts:
            print(f"- {alert['message']}")
    
    print(f"\nSummary:\n{collector.get_market_summary()}")
