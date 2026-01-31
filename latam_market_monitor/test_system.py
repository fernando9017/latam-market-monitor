"""
Test script for LatAm Market Monitor
Quick verification that all components work
"""
import sys
import json
from datetime import datetime

def test_ipc_collector():
    """Test IPC data collection"""
    print("🧪 Testing IPC Collector...")
    try:
        from data_collectors.ipc_mexico import IPCCollector
        collector = IPCCollector()
        data = collector.get_current_data()
        
        if data and 'current_price' in data:
            print(f"✅ IPC: {data['current_price']:,.0f} puntos ({data['change_percent']:+.2f}%)")
            return True
        else:
            print("❌ No IPC data received")
            return False
    except Exception as e:
        print(f"❌ IPC Collector failed: {e}")
        return False

def test_currency_collector():
    """Test currency data collection"""
    print("\n🧪 Testing Currency Collector...")
    try:
        from data_collectors.currencies import CurrencyCollector
        collector = CurrencyCollector()
        rates = collector.get_current_rates()
        
        if rates and 'usd_mxn' in rates and rates['usd_mxn']:
            usd_mxn = rates['usd_mxn']['rate']
            btc_usd = rates.get('btc_usd', {}).get('rate', 0)
            print(f"✅ USD/MXN: {usd_mxn:.4f}")
            print(f"✅ BTC/USD: ${btc_usd:,.0f}")
            return True
        else:
            print("❌ No currency data received")
            return False
    except Exception as e:
        print(f"❌ Currency Collector failed: {e}")
        return False

def test_correlation_analyzer():
    """Test correlation analysis"""
    print("\n🧪 Testing Correlation Analyzer...")
    try:
        from analyzers.correlations import CorrelationAnalyzer
        analyzer = CorrelationAnalyzer()
        
        # Test basic correlation matrix
        matrix = analyzer.get_correlation_matrix(period="1mo")
        
        if not matrix.empty and 'IPC' in matrix.columns:
            print("✅ Correlation matrix generated")
            print(f"✅ Assets tracked: {list(matrix.columns)}")
            
            # Show key correlations
            if 'BTC' in matrix.columns:
                ipc_btc_corr = matrix.loc['IPC', 'BTC']
                print(f"✅ IPC-BTC correlation: {ipc_btc_corr:.3f}")
            
            return True
        else:
            print("❌ Correlation matrix empty or invalid")
            return False
    except Exception as e:
        print(f"❌ Correlation Analyzer failed: {e}")
        return False

def test_alert_system():
    """Test alert generation"""
    print("\n🧪 Testing Alert System...")
    try:
        from analyzers.alerts import AlertSystem
        alert_system = AlertSystem()
        
        # Generate comprehensive alert
        alert = alert_system.generate_comprehensive_alert()
        
        if alert and 'timestamp' in alert:
            print(f"✅ Alert generated at {alert['timestamp']}")
            print(f"✅ Severity: {alert.get('severity', 'unknown')}")
            
            # Show educational summary
            summary = alert.get('educational_summary', '')
            if summary:
                print(f"✅ Educational summary: {summary[:100]}...")
            
            return True
        else:
            print("❌ Alert generation failed")
            return False
    except Exception as e:
        print(f"❌ Alert System failed: {e}")
        return False

def test_main_application():
    """Test main application"""
    print("\n🧪 Testing Main Application...")
    try:
        from main import LatAmMarketMonitor
        monitor = LatAmMarketMonitor()
        
        # Test market summary
        summary = monitor.get_market_summary()
        
        if summary and len(summary) > 50:
            print("✅ Market summary generated")
            print("Preview:")
            print(summary)
            return True
        else:
            print("❌ Market summary failed or too short")
            return False
    except Exception as e:
        print(f"❌ Main Application failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🚀 LatAm Market Monitor - System Test")
    print("=" * 60)
    
    tests = [
        ("IPC Collector", test_ipc_collector),
        ("Currency Collector", test_currency_collector),
        ("Correlation Analyzer", test_correlation_analyzer),
        ("Alert System", test_alert_system),
        ("Main Application", test_main_application)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("🏁 TEST RESULTS SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! System ready for Shipyard submission.")
        return True
    else:
        print("⚠️  Some tests failed. Check errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)