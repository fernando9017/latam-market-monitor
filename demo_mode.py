"""
Demo Mode for LatAm Market Monitor
Shows functionality without hitting external APIs
"""
import json
import random
from datetime import datetime
import pandas as pd
import numpy as np

class DemoData:
    """Generate realistic demo data for testing"""
    
    @staticmethod
    def get_demo_ipc_data():
        """Generate demo IPC data"""
        base_price = 67598
        change_pct = random.uniform(-3, 3)  # Random change -3% to +3%
        change = base_price * change_pct / 100
        
        return {
            'symbol': '^MXX',
            'current_price': base_price + change,
            'previous_close': base_price,
            'change': change,
            'change_percent': change_pct,
            'volume': random.randint(100000000, 500000000),
            'market_cap': random.randint(1000000000000, 2000000000000),
            'timestamp': datetime.now().isoformat(),
            'currency': 'MXN',
            'market_state': 'REGULAR',
            '5d_high': base_price + random.uniform(0, 2000),
            '5d_low': base_price - random.uniform(0, 2000),
            'volatility_5d': random.uniform(0.5, 3.0)
        }
    
    @staticmethod
    def get_demo_currency_rates():
        """Generate demo currency rates"""
        return {
            'usd_mxn': {
                'symbol': 'USDMXN=X',
                'rate': 20.1234 + random.uniform(-0.5, 0.5),
                'previous_close': 20.0800,
                'change': random.uniform(-0.2, 0.2),
                'change_percent': random.uniform(-1, 1),
                'timestamp': datetime.now().isoformat(),
                'bid': 20.1200,
                'ask': 20.1250,
                'volume': random.randint(1000000, 10000000)
            },
            'btc_usd': {
                'symbol': 'BTC-USD',
                'rate': 85432 + random.uniform(-5000, 5000),
                'previous_close': 84000,
                'change': random.uniform(-2000, 2000),
                'change_percent': random.uniform(-3, 3),
                'timestamp': datetime.now().isoformat(),
                'bid': 85400,
                'ask': 85450,
                'volume': random.randint(100000, 1000000)
            },
            'eth_usd': {
                'symbol': 'ETH-USD',
                'rate': 3240 + random.uniform(-200, 200),
                'previous_close': 3200,
                'change': random.uniform(-100, 100),
                'change_percent': random.uniform(-2, 2),
                'timestamp': datetime.now().isoformat(),
                'bid': 3235,
                'ask': 3245,
                'volume': random.randint(50000, 500000)
            }
        }
    
    @staticmethod
    def get_demo_correlation_matrix():
        """Generate demo correlation matrix"""
        assets = ['IPC', 'USD_MXN', 'BTC', 'ETH', 'SP500']
        
        # Create realistic correlations
        correlations = {
            'IPC': [1.0, -0.234, 0.156, 0.123, 0.645],
            'USD_MXN': [-0.234, 1.0, 0.089, 0.067, -0.189],
            'BTC': [0.156, 0.089, 1.0, 0.823, 0.234],
            'ETH': [0.123, 0.067, 0.823, 1.0, 0.198],
            'SP500': [0.645, -0.189, 0.234, 0.198, 1.0]
        }
        
        return pd.DataFrame(correlations, index=assets, columns=assets)

def demo_comprehensive_report():
    """Generate a comprehensive demo report"""
    
    demo = DemoData()
    
    # Generate demo data
    ipc_data = demo.get_demo_ipc_data()
    currency_rates = demo.get_demo_currency_rates()
    correlation_matrix = demo.get_demo_correlation_matrix()
    
    # Calculate derived metrics
    usd_mxn_rate = currency_rates['usd_mxn']['rate']
    btc_usd = currency_rates['btc_usd']['rate']
    btc_mxn = btc_usd * usd_mxn_rate
    
    # Generate educational insights
    insights = []
    
    if abs(ipc_data['change_percent']) > 2:
        direction = "subió" if ipc_data['change_percent'] > 0 else "bajó"
        insights.append(f"El IPC {direction} {abs(ipc_data['change_percent']):.2f}%, "
                       f"indicando {'optimismo' if ipc_data['change_percent'] > 0 else 'cautela'} "
                       f"en el mercado mexicano.")
    
    if abs(currency_rates['usd_mxn']['change_percent']) > 1:
        peso_trend = "debilitó" if currency_rates['usd_mxn']['change_percent'] > 0 else "fortaleció"
        insights.append(f"El peso se {peso_trend} {abs(currency_rates['usd_mxn']['change_percent']):.2f}% "
                       f"frente al dólar, lo que puede {'impulsar exportaciones' if peso_trend == 'debilitó' else 'reducir inflación importada'}.")
    
    # Correlation insights
    ipc_btc_corr = correlation_matrix.loc['IPC', 'BTC']
    if abs(ipc_btc_corr) > 0.3:
        insights.append(f"Bitcoin muestra correlación {ipc_btc_corr:.3f} con el IPC, "
                       f"comportándose como {'activo de riesgo' if ipc_btc_corr > 0.3 else 'refugio de valor'}.")
    
    report = {
        'timestamp': datetime.now().isoformat(),
        'headline': '📊 Monitor LatAm Markets - Reporte Demo',
        'key_metrics': {
            'ipc_level': ipc_data['current_price'],
            'ipc_change': ipc_data['change_percent'],
            'usd_mxn_rate': usd_mxn_rate,
            'peso_change': currency_rates['usd_mxn']['change_percent'],
            'btc_usd': btc_usd,
            'btc_mxn': btc_mxn,
            'btc_change': currency_rates['btc_usd']['change_percent']
        },
        'educational_insights': insights,
        'correlations': {
            'IPC_BTC': ipc_btc_corr,
            'IPC_SP500': correlation_matrix.loc['IPC', 'SP500'],
            'IPC_USDMXN': correlation_matrix.loc['IPC', 'USD_MXN']
        },
        'formatted_summary': None
    }
    
    # Generate formatted summary
    summary = f"""
## 🇲🇽 {report['headline']}

**Métricas Clave:**
• IPC México: {report['key_metrics']['ipc_level']:,.0f} puntos ({report['key_metrics']['ipc_change']:+.2f}%)
• USD/MXN: {report['key_metrics']['usd_mxn_rate']:.4f} ({report['key_metrics']['peso_change']:+.2f}%)
• Bitcoin: ${report['key_metrics']['btc_mxn']:,.0f} MXN ({report['key_metrics']['btc_change']:+.2f}%)

**Correlaciones Clave:**
• IPC-Bitcoin: {report['correlations']['IPC_BTC']:.3f}
• IPC-S&P500: {report['correlations']['IPC_SP500']:.3f}
• IPC-USD/MXN: {report['correlations']['IPC_USDMXN']:.3f}

**Análisis Educativo:**
{chr(10).join(f"• {insight}" for insight in report['educational_insights'])}

💡 **Aprendizaje clave:** Los mercados emergentes como México muestran dinámicas únicas donde las correlaciones entre acciones, divisas y crypto cambian según el contexto global, creando oportunidades de diversificación específicas para inversionistas regionales.

---
_Generado por LatAm Market Monitor - ProfeGDL_
_Modo Demo - En producción usa datos reales de Yahoo Finance_
"""
    
    report['formatted_summary'] = summary.strip()
    
    return report

if __name__ == "__main__":
    print("🚀 LatAm Market Monitor - Modo Demo")
    print("=" * 60)
    
    report = demo_comprehensive_report()
    
    print("\n📊 REPORTE COMPLETO:")
    print(report['formatted_summary'])
    
    print("\n📈 DATOS TÉCNICOS:")
    print(json.dumps({k: v for k, v in report.items() if k != 'formatted_summary'}, 
                     indent=2, default=str))