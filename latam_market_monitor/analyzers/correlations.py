"""
Correlation Analyzer
Analyzes correlations between IPC, MXN, BTC, and other assets
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yfinance as yf
import logging
from typing import Dict, List, Tuple
import json
from scipy.stats import pearsonr

from config import SYMBOLS, ALERT_THRESHOLDS, EDUCATIONAL_TEMPLATES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CorrelationAnalyzer:
    def __init__(self):
        self.symbols = {
            'IPC': SYMBOLS['ipc_mexico'],
            'USD_MXN': SYMBOLS['usd_mxn'],
            'BTC': SYMBOLS['btc_usd'],
            'ETH': SYMBOLS['eth_usd'],
            'SP500': SYMBOLS['sp500']
        }
        self.correlation_cache = {}
        
    def get_correlation_matrix(self, period: str = "3mo") -> pd.DataFrame:
        """Calculate correlation matrix for all tracked assets"""
        try:
            # Fetch data for all symbols
            data = {}
            for name, symbol in self.symbols.items():
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period=period)
                if not hist.empty:
                    # Use daily returns for correlation
                    data[name] = hist['Close'].pct_change().dropna()
                else:
                    logger.warning(f"No data for {name} ({symbol})")
            
            if len(data) < 2:
                logger.error("Insufficient data for correlation analysis")
                return pd.DataFrame()
            
            # Align data by dates and calculate correlation
            df = pd.DataFrame(data)
            df = df.dropna()  # Remove days where any asset has no data
            
            correlation_matrix = df.corr()
            
            # Cache results
            self.correlation_cache['matrix'] = correlation_matrix
            self.correlation_cache['timestamp'] = datetime.now().isoformat()
            self.correlation_cache['period'] = period
            
            return correlation_matrix
            
        except Exception as e:
            logger.error(f"Error calculating correlation matrix: {e}")
            return pd.DataFrame()
    
    def analyze_ipc_correlations(self, period: str = "3mo") -> Dict:
        """Deep analysis of IPC correlations with key assets"""
        corr_matrix = self.get_correlation_matrix(period)
        
        if corr_matrix.empty or 'IPC' not in corr_matrix.columns:
            return {}
        
        ipc_correlations = corr_matrix['IPC'].drop('IPC').to_dict()
        
        # Get significance levels and recent changes
        analysis = {
            'correlations': ipc_correlations,
            'interpretation': {},
            'alerts': [],
            'period': period,
            'timestamp': datetime.now().isoformat()
        }
        
        # Analyze each correlation
        for asset, correlation in ipc_correlations.items():
            analysis['interpretation'][asset] = self._interpret_correlation(
                'IPC', asset, correlation
            )
            
            # Check for unusual correlations
            if self._is_unusual_correlation('IPC', asset, correlation):
                analysis['alerts'].append({
                    'type': 'UNUSUAL_CORRELATION',
                    'assets': ['IPC', asset],
                    'correlation': correlation,
                    'message': f"Unusual correlation between IPC and {asset}: {correlation:.3f}",
                    'timestamp': datetime.now().isoformat()
                })
        
        # Special focus on peso-crypto-stock relationships
        analysis['latam_insights'] = self._generate_latam_insights(ipc_correlations)
        
        return analysis
    
    def _interpret_correlation(self, asset1: str, asset2: str, correlation: float) -> Dict:
        """Generate educational interpretation of correlation"""
        abs_corr = abs(correlation)
        
        # Correlation strength categories
        if abs_corr >= 0.8:
            strength = "muy fuerte"
        elif abs_corr >= 0.6:
            strength = "fuerte"
        elif abs_corr >= 0.4:
            strength = "moderada"
        elif abs_corr >= 0.2:
            strength = "débil"
        else:
            strength = "muy débil o inexistente"
        
        direction = "positiva" if correlation > 0 else "negativa"
        
        interpretation = {
            'strength': strength,
            'direction': direction,
            'correlation_value': correlation,
            'explanation': self._get_correlation_explanation(asset1, asset2, correlation)
        }
        
        return interpretation
    
    def _get_correlation_explanation(self, asset1: str, asset2: str, correlation: float) -> str:
        """Provide educational explanation for specific asset correlations"""
        abs_corr = abs(correlation)
        sign = "positiva" if correlation > 0 else "negativa"
        
        explanations = {
            ('IPC', 'USD_MXN'): f"Correlación {sign} ({correlation:.3f}). " +
                              ("Peso débil a menudo coincide con IPC bajo por flujos de capital." if correlation < 0
                               else "Movimientos similares pueden indicar factores macroeconómicos comunes."),
            
            ('IPC', 'BTC'): f"Correlación {sign} ({correlation:.3f}). " +
                           ("Alta correlación sugiere que crypto se comporta como activo de riesgo en México." if abs_corr > 0.5
                            else "Baja correlación indica que crypto mantiene independencia del mercado mexicano."),
            
            ('IPC', 'SP500'): f"Correlación {sign} ({correlation:.3f}). " +
                             ("Alta correlación refleja la integración del mercado mexicano con EE.UU." if abs_corr > 0.6
                              else "Correlación moderada indica cierta independencia del mercado mexicano."),
            
            ('USD_MXN', 'BTC'): f"Correlación {sign} ({correlation:.3f}). " +
                               ("Peso débil coincide con BTC alto - potencial refugio de valor." if correlation > 0
                                else "Relación inversa puede indicar dinámicas complejas de flujo de capital."),
        }
        
        key = (asset1, asset2) if (asset1, asset2) in explanations else (asset2, asset1)
        return explanations.get(key, f"Correlación {sign} de {abs_corr:.3f} entre {asset1} y {asset2}")
    
    def _is_unusual_correlation(self, asset1: str, asset2: str, correlation: float) -> bool:
        """Determine if correlation is unusual and worth alerting"""
        # Define "normal" correlation ranges for different asset pairs
        normal_ranges = {
            ('IPC', 'SP500'): (0.3, 0.7),      # Usually positive, moderate to strong
            ('IPC', 'USD_MXN'): (-0.5, 0.1),   # Usually negative or weak positive
            ('IPC', 'BTC'): (-0.2, 0.4),       # Usually low correlation
            ('USD_MXN', 'BTC'): (-0.1, 0.3),   # Usually low positive
        }
        
        key = (asset1, asset2) if (asset1, asset2) in normal_ranges else (asset2, asset1)
        
        if key in normal_ranges:
            min_normal, max_normal = normal_ranges[key]
            return correlation < min_normal or correlation > max_normal
        
        # For other pairs, flag extreme correlations
        return abs(correlation) > 0.8 or abs(correlation) < 0.1
    
    def _generate_latam_insights(self, correlations: Dict) -> Dict:
        """Generate specific insights for LatAm markets"""
        insights = {
            'peso_stock_relationship': '',
            'crypto_adoption_signal': '',
            'regional_integration': '',
            'risk_on_off_behavior': ''
        }
        
        # Analyze peso-stock relationship
        usd_mxn_corr = correlations.get('USD_MXN', 0)
        if usd_mxn_corr < -0.3:
            insights['peso_stock_relationship'] = "Relación típica: peso débil = bolsa débil (flujos de capital)"
        elif usd_mxn_corr > 0.1:
            insights['peso_stock_relationship'] = "Relación atípica: peso y bolsa se mueven igual (factores macro únicos)"
        else:
            insights['peso_stock_relationship'] = "Relación neutra entre peso y bolsa"
        
        # Analyze crypto behavior
        btc_corr = correlations.get('BTC', 0)
        if btc_corr > 0.5:
            insights['crypto_adoption_signal'] = "Bitcoin se comporta como activo de riesgo - adopción especulativa"
        elif btc_corr < -0.2:
            insights['crypto_adoption_signal'] = "Bitcoin actúa como refugio de valor - adopción por necesidad"
        else:
            insights['crypto_adoption_signal'] = "Bitcoin mantiene independencia del mercado tradicional mexicano"
        
        # Regional integration with US
        sp500_corr = correlations.get('SP500', 0)
        if sp500_corr > 0.7:
            insights['regional_integration'] = "Alta integración con EE.UU. - mercado mexicano sigue tendencias americanas"
        elif sp500_corr < 0.3:
            insights['regional_integration'] = "Baja integración - México mantiene dinámicas propias"
        else:
            insights['regional_integration'] = "Integración moderada con mercados estadounidenses"
        
        return insights
    
    def get_rolling_correlations(self, asset_pair: Tuple[str, str], window: int = 30, period: str = "6mo") -> pd.DataFrame:
        """Calculate rolling correlations for two assets"""
        try:
            asset1, asset2 = asset_pair
            symbol1 = self.symbols.get(asset1)
            symbol2 = self.symbols.get(asset2)
            
            if not symbol1 or not symbol2:
                logger.error(f"Invalid asset pair: {asset_pair}")
                return pd.DataFrame()
            
            # Fetch data
            data1 = yf.Ticker(symbol1).history(period=period)['Close'].pct_change()
            data2 = yf.Ticker(symbol2).history(period=period)['Close'].pct_change()
            
            # Align data
            df = pd.DataFrame({asset1: data1, asset2: data2}).dropna()
            
            # Calculate rolling correlation
            rolling_corr = df[asset1].rolling(window=window).corr(df[asset2])
            
            return rolling_corr.to_frame(name='correlation')
            
        except Exception as e:
            logger.error(f"Error calculating rolling correlations: {e}")
            return pd.DataFrame()
    
    def detect_correlation_breaks(self, threshold: float = None) -> List[Dict]:
        """Detect sudden changes in correlations"""
        if threshold is None:
            threshold = ALERT_THRESHOLDS['correlation_break']
        
        breaks = []
        
        # Check key correlation pairs
        key_pairs = [
            ('IPC', 'USD_MXN'),
            ('IPC', 'BTC'),
            ('IPC', 'SP500'),
            ('USD_MXN', 'BTC')
        ]
        
        for pair in key_pairs:
            try:
                # Compare recent (30-day) vs longer-term (90-day) correlation
                recent_corr = self._calculate_period_correlation(pair, "1mo")
                longterm_corr = self._calculate_period_correlation(pair, "3mo")
                
                if abs(recent_corr - longterm_corr) > threshold:
                    breaks.append({
                        'assets': pair,
                        'recent_correlation': recent_corr,
                        'longterm_correlation': longterm_corr,
                        'change': recent_corr - longterm_corr,
                        'significance': 'high' if abs(recent_corr - longterm_corr) > threshold * 2 else 'medium',
                        'timestamp': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                logger.error(f"Error detecting correlation break for {pair}: {e}")
        
        return breaks
    
    def _calculate_period_correlation(self, asset_pair: Tuple[str, str], period: str) -> float:
        """Calculate correlation for a specific period"""
        try:
            asset1, asset2 = asset_pair
            symbol1 = self.symbols.get(asset1)
            symbol2 = self.symbols.get(asset2)
            
            data1 = yf.Ticker(symbol1).history(period=period)['Close'].pct_change().dropna()
            data2 = yf.Ticker(symbol2).history(period=period)['Close'].pct_change().dropna()
            
            # Align data
            df = pd.DataFrame({asset1: data1, asset2: data2}).dropna()
            
            if len(df) < 10:  # Need minimum data points
                return 0.0
            
            correlation, _ = pearsonr(df[asset1], df[asset2])
            return correlation
            
        except Exception as e:
            logger.error(f"Error calculating correlation for {asset_pair}, {period}: {e}")
            return 0.0

if __name__ == "__main__":
    # Test the analyzer
    analyzer = CorrelationAnalyzer()
    
    print("=== Correlation Matrix ===")
    matrix = analyzer.get_correlation_matrix()
    print(matrix)
    
    print("\n=== IPC Correlation Analysis ===")
    ipc_analysis = analyzer.analyze_ipc_correlations()
    print(json.dumps(ipc_analysis, indent=2, default=str))
    
    print("\n=== Correlation Breaks ===")
    breaks = analyzer.detect_correlation_breaks()
    for break_info in breaks:
        print(f"- {break_info['assets']}: {break_info['change']:.3f} change")