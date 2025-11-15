#!/usr/bin/env python3
"""
Test script for enhanced interactive features with mockdata.csv
"""

import pandas as pd
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.data_utils import load_mockdata
from utils.data_validator import validate_mockdata
from model.pattern_detector import PatternDetector

def test_enhanced_features():
    """Test all enhanced features with mockdata.csv"""
    print("🚀 Testing Enhanced Interactive Features")
    print("=" * 50)
    
    try:
        # Load mockdata
        print("1. Loading mockdata.csv...")
        df = load_mockdata()
        print(f"✅ Loaded {len(df)} campaigns")
        print(f"   Columns: {list(df.columns)}")
        
        # Validate data
        print("\n2. Validating data quality...")
        raw_df = pd.read_csv('data/mockdata.csv')
        validation = validate_mockdata(raw_df)
        print(f"✅ Data Quality Score: {validation['data_quality_score']}/100")
        print(f"   Channels: {validation['channels']}")
        print(f"   Date Range: {validation['date_range']}")
        
        if validation['issues']:
            print("   ⚠️ Issues found:")
            for issue in validation['issues']:
                print(f"     • {issue}")
        
        if validation['suggestions']:
            print("   💡 Suggestions:")
            for suggestion in validation['suggestions']:
                print(f"     • {suggestion}")
        
        # Test pattern detector
        print("\n3. Testing enhanced visualizations...")
        detector = PatternDetector()
        
        # Test clustering
        campaign_data = detector.detect_campaign_segments(df)
        print(f"✅ Campaign clustering: {len(campaign_data)} campaigns segmented")
        
        # Test channel analysis
        channel_metrics = detector.analyze_channel_performance(df)
        print(f"✅ Channel analysis: {len(channel_metrics)} channels analyzed")
        
        # Test geographic analysis
        geo_fig = detector.create_geo_performance_map(df)
        if geo_fig:
            print("✅ Geographic visualization created")
        else:
            print("ℹ️ Geographic data not available")
        
        # Test device analysis
        device_fig = detector.create_device_performance_chart(df)
        if device_fig:
            print("✅ Device performance radar chart created")
        else:
            print("ℹ️ Device data not available")
        
        # Test budget analysis
        budget_fig = detector.create_budget_utilization_chart(df)
        if budget_fig:
            print("✅ Budget utilization analysis created")
        else:
            print("ℹ️ Budget utilization data not available")
        
        print("\n🎉 All enhanced features working correctly!")
        print("\n📊 Sample Data Preview:")
        print(df[['campaign', 'channel', 'spend', 'revenue', 'roi', 'ctr']].head())
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_enhanced_features()
    if success:
        print("\n✅ Ready to run: streamlit run app.py")
    else:
        print("\n❌ Please fix the issues above before running the app")