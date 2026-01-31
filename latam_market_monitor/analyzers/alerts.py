"""
Alert System
Generates intelligent alerts with educational context
"""
import json
from datetime import datetime
from typing import Dict, List, Optional
import logging

from config import ALERT_THRESHOLDS, EDUCATIONAL_TEMPLATES
from data_collectors.ipc_mexico import IPCCollector
from data_collectors.currencies import CurrencyCollector
from analyzers.correlations import CorrelationAnalyzer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AlertSystem:
    def __init__(self):
        self.ipc_collector = IPCCollector()
        self.currency_collector = CurrencyCollector()
        self.correlation_analyzer = CorrelationAnalyzer()
        self.alert_history = []
        
    def generate_comprehensive_alert(self) -> Dict:
        """Generate a comprehensive market alert with all data"""
        timestamp = datetime.now().isoformat()
        
        # Collect all data
        ipc_data = self.ipc_collector.get_current_data()
        currency_rates = self.currency_collector.get_current_rates()
        peso_analysis = self.currency_collector.get_peso_strength_analysis()
        crypto_context = self.currency_collector.get_crypto_latam_context()
        correlation_analysis = self.correlation_analyzer.analyze_ipc_correlations()
        
        # Generate individual alerts
        ipc_alerts = self.ipc_collector.check_alerts(ipc_data) if ipc_data else []
        currency_alerts = self.currency_collector.check_currency_alerts()
        correlation_breaks = self.correlation_analyzer.detect_correlation_breaks()
        
        # Create comprehensive alert
        comprehensive_alert = {
            'timestamp': timestamp,
            'market_snapshot': {
                'ipc': ipc_data,
                'currencies': currency_rates,
                'peso_analysis': peso_analysis,
                'crypto_context': crypto_context,
                'correlations': correlation_analysis
            },
            'alerts': {
                'ipc': ipc_alerts,
                'currencies': currency_alerts,
                'correlations': correlation_breaks
            },
            'educational_summary': self._generate_educational_summary(
                ipc_data, peso_analysis, crypto_context, correlation_analysis
            ),
            'severity': self._calculate_overall_severity(ipc_alerts, currency_alerts, correlation_breaks),
            'recommendations': self._generate_recommendations(ipc_data, peso_analysis, correlation_analysis)
        }
        
        # Store in history
        self.alert_history.append(comprehensive_alert)
        
        # Log significant alerts
        if comprehensive_alert['severity'] in ['high', 'urgent']:
            logger.warning(f"High severity alert generated: {comprehensive_alert['educational_summary'][:100]}...")
        
        return comprehensive_alert
    
    def _generate_educational_summary(self, ipc_data: Dict, peso_analysis: Dict, 
                                    crypto_context: Dict, correlation_analysis: Dict) -> str:
        """Generate human-readable educational summary"""
        summary_parts = []
        
        # IPC Movement
        if ipc_data and ipc_data.get('change_percent'):
            change_pct = ipc_data['change_percent']
            if abs(change_pct) >= ALERT_THRESHOLDS['major_move']:
                direction = "subió" if change_pct > 0 else "bajó"
                template = EDUCATIONAL_TEMPLATES['ipc_up'] if change_pct > 0 else EDUCATIONAL_TEMPLATES['ipc_down']
                summary_parts.append(template.format(change=abs(change_pct)))
        
        # Peso Movement
        if peso_analysis and peso_analysis.get('change_percent'):
            peso_change = peso_analysis['change_percent']
            if abs(peso_change) >= ALERT_THRESHOLDS['major_move']:
                rate = peso_analysis.get('usd_mxn_rate', 0)
                template = EDUCATIONAL_TEMPLATES['peso_weak'] if peso_change > 0 else EDUCATIONAL_TEMPLATES['peso_strong']
                summary_parts.append(template.format(change=abs(peso_change), rate=rate))
        
        # Crypto Correlation Insights
        if (correlation_analysis and 'correlations' in correlation_analysis and 
            'BTC' in correlation_analysis['correlations']):
            btc_corr = correlation_analysis['correlations']['BTC']
            if abs(btc_corr) > 0.3:  # Significant correlation
                template = EDUCATIONAL_TEMPLATES['btc_correlation']
                summary_parts.append(template.format(correlation=btc_corr))
        
        # LatAm Context
        if correlation_analysis and 'latam_insights' in correlation_analysis:
            insights = correlation_analysis['latam_insights']
            if insights.get('crypto_adoption_signal'):
                summary_parts.append(f"Contexto crypto: {insights['crypto_adoption_signal']}")
        
        return " ".join(summary_parts) if summary_parts else "Mercados operando en rangos normales."
    
    def _calculate_overall_severity(self, ipc_alerts: List, currency_alerts: List, 
                                  correlation_breaks: List) -> str:
        """Calculate overall alert severity"""
        severity_scores = {
            'urgent': 4,
            'high': 3,
            'medium': 2,
            'low': 1
        }
        
        max_score = 0
        
        # Check all alerts
        all_alerts = ipc_alerts + currency_alerts
        
        for alert in all_alerts:
            alert_severity = alert.get('severity', 'low')
            score = severity_scores.get(alert_severity, 1)
            max_score = max(max_score, score)
        
        # Correlation breaks add to severity
        if correlation_breaks:
            for break_info in correlation_breaks:
                if break_info.get('significance') == 'high':
                    max_score = max(max_score, 3)  # high severity
                else:
                    max_score = max(max_score, 2)  # medium severity
        
        # Convert back to severity level
        for severity, score in severity_scores.items():
            if score == max_score:
                return severity
        
        return 'low'
    
    def _generate_recommendations(self, ipc_data: Dict, peso_analysis: Dict, 
                                correlation_analysis: Dict) -> List[str]:
        """Generate actionable recommendations based on current conditions"""
        recommendations = []
        
        # IPC-based recommendations
        if ipc_data and ipc_data.get('change_percent'):
            ipc_change = ipc_data['change_percent']
            
            if ipc_change > ALERT_THRESHOLDS['major_move']:
                recommendations.append(
                    "IPC en alza fuerte: Considerar toma de ganancias si posiciones largas. "
                    "Monitorear volumen para confirmar sostenibilidad."
                )
            elif ipc_change < -ALERT_THRESHOLDS['major_move']:
                recommendations.append(
                    "IPC en caída fuerte: Evaluar oportunidades de compra en niveles de soporte. "
                    "Verificar si caída es por factores específicos o sistemáticos."
                )
        
        # Peso-based recommendations
        if peso_analysis and peso_analysis.get('change_percent'):
            peso_change = peso_analysis['change_percent']
            
            if peso_change > ALERT_THRESHOLDS['major_move']:
                recommendations.append(
                    "Peso debilitándose: Beneficia exportadoras mexicanas. "
                    "Considerar cobertura cambiaria para importadores."
                )
            elif peso_change < -ALERT_THRESHOLDS['major_move']:
                recommendations.append(
                    "Peso fortaleciéndose: Presión en exportadoras, beneficia consumo interno. "
                    "Oportunidad para importadores."
                )
        
        # Correlation-based recommendations
        if (correlation_analysis and 'correlations' in correlation_analysis and 
            'BTC' in correlation_analysis['correlations']):
            btc_corr = correlation_analysis['correlations']['BTC']
            
            if btc_corr > 0.6:
                recommendations.append(
                    "Alta correlación BTC-IPC: Crypto comportándose como activo de riesgo. "
                    "Diversificación limitada entre crypto y mercado tradicional."
                )
            elif btc_corr < -0.3:
                recommendations.append(
                    "Correlación negativa BTC-IPC: Crypto actuando como refugio. "
                    "Posible hedge natural contra volatilidad del mercado mexicano."
                )
        
        # Default recommendation if no specific conditions
        if not recommendations:
            recommendations.append(
                "Condiciones normales de mercado. Mantener estrategia de largo plazo y "
                "monitorear cambios en correlaciones y volúmenes."
            )
        
        return recommendations
    
    def get_alert_summary_for_newsletter(self) -> Dict:
        """Generate newsletter-friendly alert summary"""
        alert = self.generate_comprehensive_alert()
        
        # Extract key metrics
        ipc_data = alert['market_snapshot']['ipc']
        peso_data = alert['market_snapshot']['peso_analysis']
        crypto_data = alert['market_snapshot']['crypto_context']
        
        newsletter_summary = {
            'headline': self._create_headline(alert),
            'key_metrics': {
                'ipc_level': ipc_data.get('current_price', 0) if ipc_data else 0,
                'ipc_change': ipc_data.get('change_percent', 0) if ipc_data else 0,
                'usd_mxn_rate': peso_data.get('usd_mxn_rate', 0) if peso_data else 0,
                'peso_change': peso_data.get('change_percent', 0) if peso_data else 0,
                'btc_mxn': crypto_data.get('btc_mxn', 0) if crypto_data else 0,
                'btc_change': crypto_data.get('btc_change_usd', 0) if crypto_data else 0
            },
            'educational_insight': alert['educational_summary'],
            'severity': alert['severity'],
            'student_takeaway': self._generate_student_takeaway(alert),
            'timestamp': alert['timestamp']
        }
        
        return newsletter_summary
    
    def _create_headline(self, alert: Dict) -> str:
        """Create catchy headline for newsletter"""
        severity = alert.get('severity', 'low')
        
        if severity == 'urgent':
            return "🚨 Mercados LatAm en Movimiento Extremo"
        elif severity == 'high':
            return "📈 Actividad Significativa en Mercados Mexicanos"
        elif severity == 'medium':
            return "📊 Actualizaciones Mercados México y LatAm"
        else:
            return "🇲🇽 Monitor Semanal Mercados LatAm"
    
    def _generate_student_takeaway(self, alert: Dict) -> str:
        """Generate key learning point for finance students"""
        correlations = alert['market_snapshot'].get('correlations', {})
        
        if correlations and 'latam_insights' in correlations:
            insights = correlations['latam_insights']
            
            # Pick the most educational insight
            for key, insight in insights.items():
                if insight and len(insight) > 20:  # Non-empty, meaningful insight
                    return f"💡 Aprendizaje clave: {insight}"
        
        # Fallback to general educational message
        return ("💡 Aprendizaje clave: Los mercados emergentes como México muestran "
                "correlaciones dinámicas con crypto y divisas, creando oportunidades "
                "únicas de diversificación y cobertura.")

if __name__ == "__main__":
    # Test the alert system
    alert_system = AlertSystem()
    
    print("=== Comprehensive Alert ===")
    alert = alert_system.generate_comprehensive_alert()
    print(json.dumps(alert, indent=2, default=str))
    
    print("\n=== Newsletter Summary ===")
    newsletter = alert_system.get_alert_summary_for_newsletter()
    print(json.dumps(newsletter, indent=2, default=str))