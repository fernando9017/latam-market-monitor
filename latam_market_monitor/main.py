"""
LatAm Market Monitor - Main Application
ProfeGDL for Shipyard

The first AI agent tool focused on Latin American markets.
Real-time monitoring of IPC México, MXN/USD, BTC, and regional correlations
with educational insights for finance students.
"""
import json
import time
import schedule
import logging
from datetime import datetime
from typing import Dict, Optional
import argparse
import os

from config import UPDATE_INTERVALS
from data_collectors.ipc_mexico import IPCCollector
from data_collectors.currencies import CurrencyCollector
from analyzers.correlations import CorrelationAnalyzer
from analyzers.alerts import AlertSystem

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('latam_market_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class LatAmMarketMonitor:
    """Main application class"""
    
    def __init__(self):
        self.ipc_collector = IPCCollector()
        self.currency_collector = CurrencyCollector()
        self.correlation_analyzer = CorrelationAnalyzer()
        self.alert_system = AlertSystem()
        self.is_running = False
        self.data_cache = {}
        
        logger.info("LatAm Market Monitor initialized")
    
    def collect_all_data(self) -> Dict:
        """Collect all market data"""
        logger.info("Collecting comprehensive market data...")
        
        try:
            data = {
                'timestamp': datetime.now().isoformat(),
                'ipc': self.ipc_collector.get_current_data(),
                'currencies': self.currency_collector.get_current_rates(),
                'peso_analysis': self.currency_collector.get_peso_strength_analysis(),
                'crypto_context': self.currency_collector.get_crypto_latam_context(),
                'correlations': self.correlation_analyzer.analyze_ipc_correlations(),
                'correlation_matrix': self.correlation_analyzer.get_correlation_matrix().to_dict()
            }
            
            self.data_cache['latest'] = data
            self._save_data_snapshot(data)
            
            logger.info("Data collection completed successfully")
            return data
            
        except Exception as e:
            logger.error(f"Error collecting data: {e}")
            return {}
    
    def _save_data_snapshot(self, data: Dict):
        """Save data snapshot to file"""
        try:
            filename = f"data_snapshots/snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str, ensure_ascii=False)
                
            logger.info(f"Data snapshot saved: {filename}")
            
        except Exception as e:
            logger.error(f"Error saving data snapshot: {e}")
    
    def generate_alert_report(self) -> Dict:
        """Generate comprehensive alert report"""
        logger.info("Generating alert report...")
        
        try:
            alert = self.alert_system.generate_comprehensive_alert()
            
            # Save alert report
            filename = f"alerts/alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(alert, f, indent=2, default=str, ensure_ascii=False)
            
            logger.info(f"Alert report generated: {filename}")
            return alert
            
        except Exception as e:
            logger.error(f"Error generating alert report: {e}")
            return {}
    
    def get_market_summary(self) -> str:
        """Get human-readable market summary"""
        data = self.collect_all_data()
        
        if not data:
            return "Error: Unable to fetch market data"
        
        # Build summary
        summary_parts = []
        
        # IPC Summary
        ipc_data = data.get('ipc', {})
        if ipc_data:
            summary_parts.append(f"📈 IPC México: {ipc_data.get('current_price', 0):,.0f} puntos "
                                f"({ipc_data.get('change_percent', 0):+.2f}%)")
        
        # Peso Summary
        peso_data = data.get('peso_analysis', {})
        if peso_data:
            summary_parts.append(f"💱 USD/MXN: {peso_data.get('usd_mxn_rate', 0):.4f} "
                                f"({peso_data.get('change_percent', 0):+.2f}%)")
        
        # Crypto Summary  
        crypto_data = data.get('crypto_context', {})
        if crypto_data:
            summary_parts.append(f"₿ BTC: ${crypto_data.get('btc_usd', 0):,.0f} USD "
                                f"(${crypto_data.get('btc_mxn', 0):,.0f} MXN)")
        
        # Key Correlation
        correlations = data.get('correlations', {})
        if correlations and 'correlations' in correlations:
            btc_corr = correlations['correlations'].get('BTC', 0)
            summary_parts.append(f"🔗 Correlación IPC-BTC: {btc_corr:.3f}")
        
        return "\n".join(summary_parts)
    
    def get_newsletter_content(self) -> Dict:
        """Get formatted content for newsletter"""
        logger.info("Generating newsletter content...")
        
        try:
            newsletter_data = self.alert_system.get_alert_summary_for_newsletter()
            
            # Add additional context
            newsletter_data['market_summary'] = self.get_market_summary()
            newsletter_data['data_timestamp'] = datetime.now().isoformat()
            
            # Format for easy copying to newsletter
            newsletter_data['formatted_text'] = self._format_for_newsletter(newsletter_data)
            
            return newsletter_data
            
        except Exception as e:
            logger.error(f"Error generating newsletter content: {e}")
            return {}
    
    def _format_for_newsletter(self, data: Dict) -> str:
        """Format data for newsletter copy-paste"""
        formatted = f"""
## 🇲🇽 {data.get('headline', 'Monitor LatAm Markets')}

**Métricas Clave:**
• IPC México: {data['key_metrics'].get('ipc_level', 0):,.0f} puntos ({data['key_metrics'].get('ipc_change', 0):+.2f}%)
• USD/MXN: {data['key_metrics'].get('usd_mxn_rate', 0):.4f} ({data['key_metrics'].get('peso_change', 0):+.2f}%)
• Bitcoin: ${data['key_metrics'].get('btc_mxn', 0):,.0f} MXN ({data['key_metrics'].get('btc_change', 0):+.2f}%)

**Análisis:**
{data.get('educational_insight', '')}

{data.get('student_takeaway', '')}

---
_Generado por LatAm Market Monitor - ProfeGDL_
"""
        return formatted.strip()
    
    def start_monitoring(self):
        """Start scheduled monitoring"""
        logger.info("Starting LatAm Market Monitor...")
        
        # Schedule data collection
        schedule.every(5).minutes.do(self.collect_all_data)
        schedule.every(15).minutes.do(self.generate_alert_report)
        schedule.every().hour.do(lambda: logger.info("Monitor running - next update in 5 minutes"))
        
        self.is_running = True
        
        # Initial data collection
        self.collect_all_data()
        
        logger.info("Monitoring started. Scheduled updates every 5 minutes.")
        
        try:
            while self.is_running:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
            self.is_running = False
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.is_running = False
        logger.info("Monitoring stopped")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='LatAm Market Monitor')
    parser.add_argument('--mode', choices=['monitor', 'summary', 'alert', 'newsletter'], 
                       default='summary', help='Operation mode')
    parser.add_argument('--output', help='Output file for results')
    
    args = parser.parse_args()
    
    monitor = LatAmMarketMonitor()
    
    if args.mode == 'monitor':
        # Start continuous monitoring
        monitor.start_monitoring()
        
    elif args.mode == 'summary':
        # Generate current market summary
        summary = monitor.get_market_summary()
        print("\n=== LatAm Market Summary ===")
        print(summary)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(summary)
            print(f"\nSummary saved to: {args.output}")
    
    elif args.mode == 'alert':
        # Generate alert report
        alert = monitor.generate_alert_report()
        print("\n=== Alert Report Generated ===")
        print(f"Severity: {alert.get('severity', 'unknown')}")
        print(f"Summary: {alert.get('educational_summary', '')[:200]}...")
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(alert, f, indent=2, default=str, ensure_ascii=False)
            print(f"\nAlert saved to: {args.output}")
    
    elif args.mode == 'newsletter':
        # Generate newsletter content
        newsletter = monitor.get_newsletter_content()
        print("\n=== Newsletter Content ===")
        print(newsletter.get('formatted_text', ''))
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(newsletter.get('formatted_text', ''))
            print(f"\nNewsletter content saved to: {args.output}")

if __name__ == "__main__":
    print("""
    ████████████████████████████████████████████████████████████
    ███                                                      ███
    ███     LatAm Market Monitor v1.0                        ███
    ███     by ProfeGDL for Shipyard                         ███
    ███                                                      ███  
    ███     First AI agent tool for LatAm financial markets  ███
    ███                                                      ███
    ████████████████████████████████████████████████████████████
    """)
    
    main()