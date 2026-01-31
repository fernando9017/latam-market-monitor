"""
Currency & Crypto Data Collector
USD/MXN, BTC/USD, and regional LatAm currencies
With rate limiting and caching support
"""
import yfinance as yf
import pandas as pd
from datetime import datetime
import logging
from typing import Dict, List
import json
import sys
import os
import time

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

class CurrencyCollector:
    def __init__(self):
        self.symbols = {
            'usd_mxn': SYMBOLS['usd_mxn'],
            'btc_usd': SYMBOLS['btc_usd'],
            'eth_usd': SYMBOLS['eth_usd'],
            'brl_usd': SYMBOLS['brl_usd'],  # Brazil
            'ars_usd': SYMBOLS['ars_usd']   # Argentina
        }
        self.data_cache = {}
        self.last_successful_rates = {}
        
    def get_current_rates(self) -> Dict:
        """Fetch current exchange rates and crypto prices with rate limiting"""
        rates = {}
        
        for name, symbol in self.symbols.items():
            # Check cache first
            cache_key = f'currency_{symbol}'
            if HAS_UTILS:
                cached = data_cache.get(cache_key)
                if cached:
                    rates[name] = cached
                    logger.debug(f"Using cached data for {name}")
                    continue
                
                # Rate limit before API call
                rate_limiter.wait()
            
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                
                current_price = info.get('regularMarketPrice', 0)
                previous_close = info.get('previousClose', 0)
                
                # Try history if info doesn't have data
                if not current_price:
                    hist = ticker.history(period="1d")
                    if not hist.empty:
                        current_price = hist['Close'].iloc[-1]
                        previous_close = hist['Open'].iloc[0] if len(hist) > 0 else current_price
                
                if not current_price:
                    raise ValueError(f"No price data for {symbol}")
                
                change = current_price - previous_close if previous_close else 0
                change_percent = (change / previous_close * 100) if previous_close else 0
                
                rates[name] = {
                    'symbol': symbol,
                    'rate': float(current_price),
                    'previous_close': float(previous_close) if previous_close else 0,
                    'change': float(change),
                    'change_percent': float(change_percent),
                    'timestamp': datetime.now().isoformat(),
                    'bid': float(info.get('bid', 0)),
                    'ask': float(info.get('ask', 0)),
                    'volume': int(info.get('regularMarketVolume', 0)),
                    'data_source': 'yahoo_finance'
                }
                
                # Cache and store successful result
                if HAS_UTILS:
                    data_cache.set(cache_key, rates[name])
                    rate_limiter.on_success()
                
                self.last_successful_rates[name] = rates[name]
                
                logger.info(f"{name}: {current_price:.4f} ({change_percent:+.2f}%)")
                
            except Exception as e:
                logger.error(f"Error fetching {name} ({symbol}): {e}")
                
                if HAS_UTILS:
                    rate_limiter.on_rate_limit()
                
                # Use last successful data if available
                if name in self.last_successful_rates:
                    rates[name] = self.last_successful_rates[name].copy()
                    rates[name]['cached'] = True
                    rates[name]['cache_note'] = 'Using cached data due to API error'
                else:
                    # Use fallback data
                    rates[name] = self._get_fallback_rate(name)
        
        self.data_cache['latest_rates'] = rates
        return rates
    
    def _get_fallback_rate(self, name: str) -> Dict:
        """Generate fallback data for a currency pair"""
        import random
        
        # Realistic base values
        fallback_values = {
            'usd_mxn': 20.12,
            'btc_usd': 85000,
            'eth_usd': 3200,
            'brl_usd': 5.50,
            'ars_usd': 850
        }
        
        base = fallback_values.get(name, 1.0)
        change_pct = random.uniform(-0.5, 0.5)
        
        return {
            'symbol': self.symbols.get(name, 'UNKNOWN'),
            'rate': base * (1 + change_pct/100),
            'previous_close': base,
            'change': base * change_pct / 100,
            'change_percent': change_pct,
            'timestamp': datetime.now().isoformat(),
            'bid': 0,
            'ask': 0,
            'volume': 0,
            'data_source': 'fallback_demo',
            'fallback_note': 'API unavailable - using estimated data'
        }
    
    def get_peso_strength_analysis(self) -> Dict:
        """Analyze peso strength vs multiple currencies"""
        rates = self.get_current_rates()
        
        if not rates.get('usd_mxn') or not rates['usd_mxn'].get('rate'):
            return {'error': 'USD/MXN data unavailable'}
        
        usd_mxn = rates['usd_mxn']['rate']
        change_pct = rates['usd_mxn']['change_percent']
        
        # Historical context
        peso_strength = "débil" if usd_mxn > 20 else "fuerte" if usd_mxn < 18 else "neutral"
        trend = "debilitándose" if change_pct > 0 else "fortaleciéndose"
        
        analysis = {
            'usd_mxn_rate': usd_mxn,
            'change_percent': change_pct,
            'peso_strength': peso_strength,
            'trend': trend,
            'interpretation': self._interpret_peso_movement(usd_mxn, change_pct),
            'compared_to_latam': self._compare_latam_currencies(rates),
            'timestamp': datetime.now().isoformat(),
            'data_quality': 'live' if rates['usd_mxn'].get('data_source') == 'yahoo_finance' else 'estimated'
        }
        
        return analysis
    
    def _interpret_peso_movement(self, rate: float, change_pct: float) -> str:
        """Generate educational interpretation of peso movement"""
        direction = "se debilitó" if change_pct > 0 else "se fortaleció"
        magnitude = "significativamente" if abs(change_pct) > 1 else "ligeramente"
        
        interpretation = f"El peso {direction} {magnitude} frente al dólar "
        interpretation += f"({abs(change_pct):.2f}% a {rate:.4f}). "
        
        if change_pct > 0:
            interpretation += "Un peso débil puede impulsar exportaciones pero incrementa inflación importada."
        else:
            interpretation += "Un peso fuerte reduce costos de importación y presiones inflacionarias."
        
        return interpretation
    
    def _compare_latam_currencies(self, rates: Dict) -> Dict:
        """Compare MXN performance vs other LatAm currencies"""
        comparison = {}
        
        usd_mxn_change = rates.get('usd_mxn', {}).get('change_percent', 0)
        
        for currency in ['brl_usd', 'ars_usd']:
            if currency in rates and rates[currency] and rates[currency].get('rate'):
                other_change = rates[currency]['change_percent']
                relative_performance = usd_mxn_change - other_change
                
                country = 'Brasil' if currency == 'brl_usd' else 'Argentina'
                
                if relative_performance > 0.5:
                    comparison[country] = f"Peso más débil que moneda de {country}"
                elif relative_performance < -0.5:
                    comparison[country] = f"Peso más fuerte que moneda de {country}"
                else:
                    comparison[country] = f"Rendimiento similar a {country}"
        
        return comparison
    
    def get_crypto_latam_context(self) -> Dict:
        """Analyze crypto prices in LatAm context"""
        rates = self.get_current_rates()
        
        btc_data = rates.get('btc_usd', {})
        eth_data = rates.get('eth_usd', {})
        peso_data = rates.get('usd_mxn', {})
        
        if not all([btc_data.get('rate'), peso_data.get('rate')]):
            return {'error': 'Insufficient data for crypto analysis'}
        
        # BTC price in MXN
        btc_mxn = btc_data['rate'] * peso_data['rate']
        eth_mxn = eth_data.get('rate', 0) * peso_data['rate'] if eth_data.get('rate') else 0
        
        analysis = {
            'btc_usd': btc_data['rate'],
            'btc_mxn': btc_mxn,
            'btc_change_usd': btc_data.get('change_percent', 0),
            'eth_usd': eth_data.get('rate', 0),
            'eth_mxn': eth_mxn,
            'eth_change_usd': eth_data.get('change_percent', 0),
            'peso_effect': self._calculate_peso_effect_on_crypto(
                btc_data.get('change_percent', 0),
                peso_data.get('change_percent', 0)
            ),
            'timestamp': datetime.now().isoformat(),
            'data_quality': 'live' if btc_data.get('data_source') == 'yahoo_finance' else 'estimated'
        }
        
        return analysis
    
    def _calculate_peso_effect_on_crypto(self, btc_change: float, peso_change: float) -> Dict:
        """Calculate how peso movement affects crypto prices for Mexican investors"""
        btc_return_mxn = btc_change + peso_change
        
        effect = {
            'btc_return_mxn': btc_return_mxn,
            'peso_amplification': peso_change,
            'interpretation': ''
        }
        
        if peso_change > 0:
            effect['interpretation'] = f"💹 Peso débil amplifica ganancias crypto para mexicanos (+{peso_change:.2f}% extra)"
        else:
            effect['interpretation'] = f"📉 Peso fuerte reduce ganancias crypto para mexicanos ({peso_change:.2f}% menos)"
        
        return effect
    
    def check_currency_alerts(self) -> List[Dict]:
        """Check for significant currency movements"""
        alerts = []
        rates = self.get_current_rates()
        
        for name, data in rates.items():
            if not data or not data.get('rate'):
                continue
                
            change_pct = abs(data.get('change_percent', 0))
            
            if change_pct >= ALERT_THRESHOLDS['major_move']:
                currency_name = name.replace('_', '/').upper()
                severity = 'high' if change_pct >= ALERT_THRESHOLDS['extreme_move'] else 'medium'
                emoji = "🚨" if severity == 'high' else "📊"
                
                alerts.append({
                    'type': 'CURRENCY_MOVE',
                    'severity': severity,
                    'currency': name,
                    'message': f"{emoji} {currency_name} moved {data['change_percent']:.2f}%",
                    'rate': data['rate'],
                    'timestamp': datetime.now().isoformat()
                })
        
        return alerts


if __name__ == "__main__":
    # Test the collector
    print("Testing Currency Collector with rate limiting...\n")
    
    collector = CurrencyCollector()
    
    print("=== Current Rates ===")
    rates = collector.get_current_rates()
    for name, data in rates.items():
        if data and data.get('rate'):
            print(f"{name}: {data['rate']:.4f} ({data.get('change_percent', 0):+.2f}%)")
    
    print("\n=== Peso Analysis ===")
    peso_analysis = collector.get_peso_strength_analysis()
    if 'error' not in peso_analysis:
        print(f"USD/MXN: {peso_analysis['usd_mxn_rate']:.4f}")
        print(f"Tendencia: {peso_analysis['trend']}")
        print(f"Interpretación: {peso_analysis['interpretation']}")
    
    print("\n=== Crypto Context ===")
    crypto_context = collector.get_crypto_latam_context()
    if 'error' not in crypto_context:
        print(f"BTC: ${crypto_context['btc_usd']:,.0f} USD (${crypto_context['btc_mxn']:,.0f} MXN)")
        print(f"Efecto peso: {crypto_context['peso_effect']['interpretation']}")
    
    print("\n=== Alerts ===")
    alerts = collector.check_currency_alerts()
    for alert in alerts:
        print(f"- {alert['message']}")
