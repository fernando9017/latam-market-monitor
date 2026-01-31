"""
IPC México Data Collector
Real-time tracking of Mexico's main stock index
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import logging
from typing import Dict, Optional
import json

from config import SYMBOLS, ALERT_THRESHOLDS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IPCCollector:
    def __init__(self):
        self.symbol = SYMBOLS['ipc_mexico']
        self.data_cache = {}
        
    def get_current_data(self) -> Dict:
        """Fetch current IPC data"""
        try:
            ticker = yf.Ticker(self.symbol)
            
            # Get current price
            info = ticker.info
            current_price = info.get('regularMarketPrice', 0)
            previous_close = info.get('previousClose', 0)
            
            # Calculate change
            change = current_price - previous_close
            change_percent = (change / previous_close * 100) if previous_close else 0
            
            # Get recent history for trend analysis
            hist = ticker.history(period="5d")
            
            data = {
                'symbol': self.symbol,
                'current_price': current_price,
                'previous_close': previous_close,
                'change': change,
                'change_percent': change_percent,
                'volume': info.get('regularMarketVolume', 0),
                'market_cap': info.get('marketCap', 0),
                'timestamp': datetime.now().isoformat(),
                'currency': 'MXN',
                'market_state': info.get('marketState', 'unknown'),
                '5d_high': hist['High'].max(),
                '5d_low': hist['Low'].min(),
                'volatility_5d': hist['Close'].pct_change().std() * 100
            }
            
            self.data_cache['latest'] = data
            logger.info(f"IPC: {current_price:.2f} ({change_percent:+.2f}%)")
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching IPC data: {e}")
            return {}
    
    def get_historical_data(self, period: str = "1mo") -> pd.DataFrame:
        """Get historical IPC data"""
        try:
            ticker = yf.Ticker(self.symbol)
            hist = ticker.history(period=period)
            
            # Add technical indicators
            hist['sma_20'] = hist['Close'].rolling(window=20).mean()
            hist['volatility'] = hist['Close'].pct_change().rolling(window=20).std() * 100
            hist['daily_return'] = hist['Close'].pct_change() * 100
            
            return hist
            
        except Exception as e:
            logger.error(f"Error fetching historical IPC data: {e}")
            return pd.DataFrame()
    
    def check_alerts(self, data: Dict) -> list:
        """Check if current data triggers any alerts"""
        alerts = []
        change_pct = abs(data.get('change_percent', 0))
        
        if change_pct >= ALERT_THRESHOLDS['extreme_move']:
            alerts.append({
                'type': 'EXTREME_MOVE',
                'severity': 'urgent',
                'message': f"IPC moved {data['change_percent']:.2f}% - Extreme movement detected!",
                'data': data,
                'timestamp': datetime.now().isoformat()
            })
        elif change_pct >= ALERT_THRESHOLDS['major_move']:
            alerts.append({
                'type': 'MAJOR_MOVE', 
                'severity': 'high',
                'message': f"IPC moved {data['change_percent']:.2f}% - Significant movement",
                'data': data,
                'timestamp': datetime.now().isoformat()
            })
        
        return alerts
    
    def get_market_summary(self) -> str:
        """Generate human-readable market summary"""
        data = self.get_current_data()
        if not data:
            return "Unable to fetch IPC data"
        
        direction = "subió" if data['change_percent'] > 0 else "bajó"
        change_abs = abs(data['change_percent'])
        
        summary = f"IPC México: {data['current_price']:,.0f} puntos "
        summary += f"({direction} {change_abs:.2f}%)\n"
        summary += f"Cambio: {data['change']:+,.0f} puntos\n"
        summary += f"Volumen: {data['volume']:,}\n"
        summary += f"Estado: {data['market_state']}"
        
        return summary

if __name__ == "__main__":
    # Test the collector
    collector = IPCCollector()
    data = collector.get_current_data()
    print(json.dumps(data, indent=2))
    
    alerts = collector.check_alerts(data)
    if alerts:
        print("\nAlerts:")
        for alert in alerts:
            print(f"- {alert['message']}")
    
    print(f"\nSummary:\n{collector.get_market_summary()}")