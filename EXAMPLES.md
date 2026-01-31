# Examples - LatAm Market Monitor

## Quick Start Examples

### 1. Current Market Summary
```bash
python3 main.py --mode summary
```

**Output:**
```
📈 IPC México: 67,571 puntos (-0.04%)
💱 USD/MXN: 20.5965 (+0.12%)
₿ BTC: $1,730,704 MXN (-0.46%)
🔗 Correlación IPC-BTC: 0.156
```

### 2. Newsletter Content Generation
```bash
python3 main.py --mode newsletter --output newsletter.txt
```

**Output:** Newsletter-ready formatted text perfect for "Las Notas del Profe"

### 3. Alert Monitoring
```bash
python3 main.py --mode alert --output alert.json
```

**Output:** Comprehensive JSON with educational explanations

### 4. Demo Mode (No API Limits)
```bash
python3 demo_mode.py
```

**Output:** Full functionality with simulated data

## Educational Use Cases

### Finance Professor Workflow
```bash
# Morning market brief
python3 main.py --mode summary > daily_brief.txt

# Weekly newsletter section
python3 main.py --mode newsletter >> weekly_newsletter.md

# Student discussion points
python3 main.py --mode alert | grep "Aprendizaje clave"
```

### Student Research Project
```python
# Custom analysis using the modules
from main import LatAmMarketMonitor

monitor = LatAmMarketMonitor()
data = monitor.collect_all_data()

# Extract IPC correlation with Bitcoin
ipc_btc_corr = data['correlations']['correlations']['BTC']
print(f"Current IPC-BTC correlation: {ipc_btc_corr:.3f}")
```

### Newsletter Integration
```python
# Generate content for Beehiiv/newsletter
from main import LatAmMarketMonitor

monitor = LatAmMarketMonitor()
newsletter = monitor.get_newsletter_content()

print(newsletter['formatted_text'])
# Copy-paste ready for newsletter platforms
```

## API Integration Examples

### Basic Data Collection
```python
from data_collectors.ipc_mexico import IPCCollector

collector = IPCCollector()
ipc_data = collector.get_current_data()

print(f"IPC: {ipc_data['current_price']:,.0f}")
print(f"Change: {ipc_data['change_percent']:+.2f}%")
```

### Currency Analysis
```python
from data_collectors.currencies import CurrencyCollector

collector = CurrencyCollector()
peso_analysis = collector.get_peso_strength_analysis()

print(peso_analysis['interpretation'])
```

### Correlation Analysis
```python
from analyzers.correlations import CorrelationAnalyzer

analyzer = CorrelationAnalyzer()
correlations = analyzer.analyze_ipc_correlations()

for asset, corr in correlations['correlations'].items():
    print(f"IPC-{asset}: {corr:.3f}")
```

## Automated Monitoring

### Cron Job Setup
```bash
# Add to crontab for hourly monitoring
0 * * * * cd /path/to/latam_market_monitor && python3 main.py --mode alert >> daily_alerts.log 2>&1
```

### Continuous Monitoring
```python
from main import LatAmMarketMonitor

monitor = LatAmMarketMonitor()
monitor.start_monitoring()  # Runs until stopped
```

## Real-World Scenarios

### Scenario 1: Major Peso Movement
When USD/MXN moves >2%:
```
🚨 PESO MOVEMENT ALERT
USD/MXN: 21.4567 (+2.34%)
Educational Insight: El peso se debilitó significativamente frente al dólar...
Recommendation: Beneficia exportadoras mexicanas. Considerar cobertura cambiaria...
```

### Scenario 2: High BTC-IPC Correlation
When correlation >0.6:
```
📈 CORRELATION ALERT
IPC-BTC Correlation: 0.723
Educational Insight: Bitcoin comportándose como activo de riesgo...
Student Takeaway: Diversificación limitada entre crypto y mercado tradicional
```

### Scenario 3: Newsletter Integration
```markdown
## 🇲🇽 Monitor Semanal LatAm

**Métricas Clave:**
• IPC México: 68,234 puntos (+1.23%)
• USD/MXN: 19.8765 (-0.56%)
• Bitcoin: $1,689,432 MXN (+2.10%)

**Análisis:**
El peso se fortaleció frente al dólar esta semana, reduciendo costos de importación...

💡 **Aprendizaje clave:** Los mercados emergentes muestran dinámicas únicas...
```

## Error Handling Examples

### Rate Limit Management
```python
# Built-in rate limit handling
try:
    data = collector.get_current_data()
except Exception as e:
    print(f"Rate limit hit: {e}")
    # Falls back to cached data
```

### Demo Mode for Testing
```python
# Use demo mode when APIs are unavailable
from demo_mode import demo_comprehensive_report

report = demo_comprehensive_report()
print(report['formatted_summary'])
```

## Advanced Use Cases

### Custom Threshold Alerts
```python
# Modify config.py for custom thresholds
ALERT_THRESHOLDS = {
    'major_move': 3.0,    # More sensitive alerts
    'extreme_move': 8.0,  # Custom extreme threshold
}
```

### Multi-Market Analysis
```python
# Compare multiple LatAm currencies
currencies = ['usd_mxn', 'brl_usd', 'ars_usd']
for curr in currencies:
    rate_data = collector.get_current_rates()[curr]
    print(f"{curr}: {rate_data['change_percent']:+.2f}%")
```

---

**Built by ProfeGDL for the Shipyard community**  
**Serving Latin American financial education since 2026** 🇲🇽