"""
Currency & Crypto Data Collector
USD/MXN, BTC/USD, and regional LatAm currencies
"""
import yfinance as yf
import pandas as pd
from datetime import datetime
import logging
from typing import Dict, List
import json

from config import SYMBOLS, ALERT_THRESHOLDS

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
        
    def get_current_rates(self) -> Dict:
        """Fetch current exchange rates and crypto prices"""
        rates = {}
        
        for name, symbol in self.symbols.items():
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                
                current_price = info.get('regularMarketPrice', 0)
                previous_close = info.get('previousClose', 0)
                
                change = current_price - previous_close
                change_percent = (change / previous_close * 100) if previous_close else 0
                
                rates[name] = {
                    'symbol': symbol,
                    'rate': current_price,
                    'previous_close': previous_close,
                    'change': change,
                    'change_percent': change_percent,
                    'timestamp': datetime.now().isoformat(),
                    'bid': info.get('bid', 0),
                    'ask': info.get('ask', 0),
                    'volume': info.get('regularMarketVolume', 0)
                }
                
                logger.info(f"{name}: {current_price:.4f} ({change_percent:+.2f}%)")
                
            except Exception as e:
                logger.error(f"Error fetching {name} ({symbol}): {e}")
                rates[name] = {}
        
        self.data_cache['latest_rates'] = rates
        return rates
    
    def get_peso_strength_analysis(self) -> Dict:
        """Analyze peso strength vs multiple currencies"""
        rates = self.get_current_rates()
        
        if not rates.get('usd_mxn'):
            return {}
        
        usd_mxn = rates['usd_mxn']['rate']
        change_pct = rates['usd_mxn']['change_percent']
        
        # Historical context (simple analysis)
        # In practice, we'd compare to historical averages
        peso_strength = "débil" if usd_mxn > 20 else "fuerte"
        trend = "debilitándose" if change_pct > 0 else "fortaleciéndose"
        
        analysis = {
            'usd_mxn_rate': usd_mxn,
            'change_percent': change_pct,
            'peso_strength': peso_strength,
            'trend': trend,
            'interpretation': self._interpret_peso_movement(usd_mxn, change_pct),
            'compared_to_latam': self._compare_latam_currencies(rates),
            'timestamp': datetime.now().isoformat()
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
            if currency in rates and rates[currency]:
                other_change = rates[currency]['change_percent']
                
                # Positive change = currency weakening vs USD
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
        
        if not all([btc_data, peso_data]):
            return {}
        
        # BTC price in MXN
        btc_mxn = btc_data.get('rate', 0) * peso_data.get('rate', 0)
        
        analysis = {
            'btc_usd': btc_data.get('rate', 0),
            'btc_mxn': btc_mxn,
            'btc_change_usd': btc_data.get('change_percent', 0),
            'eth_usd': eth_data.get('rate', 0),
            'eth_change_usd': eth_data.get('change_percent', 0),
            'peso_effect': self._calculate_peso_effect_on_crypto(
                btc_data.get('change_percent', 0),
                peso_data.get('change_percent', 0)
            ),
            'timestamp': datetime.now().isoformat()
        }
        
        return analysis
    
    def _calculate_peso_effect_on_crypto(self, btc_change: float, peso_change: float) -> Dict:
        """Calculate how peso movement affects crypto prices for Mexican investors"""
        # For Mexicans: BTC return in MXN = BTC return in USD + USD/MXN change
        btc_return_mxn = btc_change + peso_change
        
        effect = {
            'btc_return_mxn': btc_return_mxn,
            'peso_amplification': peso_change,
            'interpretation': ''
        }
        
        if peso_change > 0:  # Peso weakening
            effect['interpretation'] = f"Peso débil amplifica ganancias crypto para mexicanos (+{peso_change:.2f}% extra)"
        else:  # Peso strengthening
            effect['interpretation'] = f"Peso fuerte reduce ganancias crypto para mexicanos ({peso_change:.2f}% menos)"
        
        return effect
    
    def check_currency_alerts(self) -> List[Dict]:
        """Check for significant currency movements"""
        alerts = []
        rates = self.get_current_rates()
        
        for name, data in rates.items():
            if not data:
                continue
                
            change_pct = abs(data.get('change_percent', 0))
            
            if change_pct >= ALERT_THRESHOLDS['major_move']:
                currency_name = name.replace('_', '/').upper()
                alerts.append({
                    'type': 'CURRENCY_MOVE',
                    'severity': 'high' if change_pct >= ALERT_THRESHOLDS['extreme_move'] else 'medium',
                    'currency': name,
                    'message': f"{currency_name} moved {data['change_percent']:.2f}%",
                    'rate': data['rate'],
                    'timestamp': datetime.now().isoformat()
                })
        
        return alerts

if __name__ == "__main__":
    # Test the collector
    collector = CurrencyCollector()
    
    print("=== Current Rates ===")
    rates = collector.get_current_rates()
    print(json.dumps(rates, indent=2, default=str))
    
    print("\n=== Peso Analysis ===")
    peso_analysis = collector.get_peso_strength_analysis()
    print(json.dumps(peso_analysis, indent=2, default=str))
    
    print("\n=== Crypto Context ===")
    crypto_context = collector.get_crypto_latam_context()
    print(json.dumps(crypto_context, indent=2, default=str))
    
    print("\n=== Alerts ===")
    alerts = collector.check_currency_alerts()
    for alert in alerts:
        print(f"- {alert['message']}")