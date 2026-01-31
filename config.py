"""
LatAm Market Monitor - Configuration
ProfeGDL for Shipyard
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
BANXICO_API_KEY = os.getenv('BANXICO_API_KEY', '')
NEWS_API_KEY = os.getenv('NEWS_API_KEY', '')

# Market Symbols
SYMBOLS = {
    'ipc_mexico': '^MXX',      # IPC México
    'usd_mxn': 'USDMXN=X',     # USD/MXN
    'btc_usd': 'BTC-USD',      # Bitcoin
    'eth_usd': 'ETH-USD',      # Ethereum
    'sp500': '^GSPC',          # S&P 500 for comparison
    'brl_usd': 'USDBRL=X',     # USD/BRL (Brazil)
    'ars_usd': 'USDARS=X',     # USD/ARS (Argentina)
}

# Alert Thresholds (percentage)
ALERT_THRESHOLDS = {
    'major_move': 5.0,         # 5% move triggers alert
    'extreme_move': 10.0,      # 10% move triggers urgent alert
    'correlation_break': 0.3   # Correlation change threshold
}

# Update Intervals (seconds)
UPDATE_INTERVALS = {
    'market_data': 300,        # 5 minutes
    'correlations': 900,       # 15 minutes
    'news_check': 1800,        # 30 minutes
}

# Educational Explanations
EDUCATIONAL_TEMPLATES = {
    'ipc_up': "El IPC (Índice de Precios y Cotizaciones) de México subió {change}%. Esto indica que las principales empresas mexicanas están ganando valor, posiblemente por optimismo económico o flujos de inversión extranjera.",
    
    'ipc_down': "El IPC cayó {change}%. Esto puede reflejar preocupaciones sobre la economía mexicana, tensiones geopolíticas, o flujos de capital hacia otros mercados.",
    
    'peso_weak': "El peso se debilitó {change}% frente al dólar (USD/MXN: {rate}). Un peso débil puede impulsar exportaciones pero encarece las importaciones e inflación.",
    
    'peso_strong': "El peso se fortaleció {change}% frente al dólar (USD/MXN: {rate}). Un peso fuerte reduce la inflación importada pero puede afectar la competitividad exportadora.",
    
    'btc_correlation': "Bitcoin mostró correlación {correlation:.2f} con el IPC. Una correlación alta sugiere que los inversionistas mexicanos están tratando crypto como activo de riesgo, no como refugio de valor."
}

# Data Sources
DATA_SOURCES = {
    'banxico_url': 'https://www.banxico.org.mx/SieAPIRest/service/v1/series',
    'yahoo_finance': 'yfinance',
    'news_sources': [
        'ElFinanciero',
        'Reuters-Mexico', 
        'Bloomberg-Latam',
        'Expansión'
    ]
}

# Output Settings
OUTPUT = {
    'dashboard_port': 5000,
    'data_retention_days': 30,
    'export_formats': ['json', 'csv'],
    'timezone': 'America/Mexico_City'
}