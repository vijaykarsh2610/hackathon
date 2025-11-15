import pandas as pd
import numpy as np

def validate_mockdata(df):
    """Validate the mockdata and provide feedback on data quality"""
    issues = []
    suggestions = []
    
    # Check for required columns
    required_cols = ['Campaign_Name', 'Channel', 'Amount_Spent_USD', 'Revenue_Generated_USD']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        issues.append(f"Missing required columns: {missing_cols}")
    
    # Check for data quality issues
    if 'ROI (%)' in df.columns:
        roi_values = df['ROI (%)']
        if roi_values.min() < 0:
            issues.append("Some campaigns have negative ROI - consider reviewing these campaigns")
        if roi_values.max() > 1000:
            issues.append("Some ROI values seem unusually high (>1000%) - please verify data accuracy")
    
    # Check conversion rates
    if 'Conversion_Rate (%)' in df.columns:
        conv_rates = df['Conversion_Rate (%)']
        if conv_rates.max() > 50:
            issues.append("Some conversion rates are very high (>50%) - please verify data accuracy")
        if conv_rates.min() < 1:
            suggestions.append("Some campaigns have very low conversion rates (<1%) - consider optimization")
    
    # Check budget utilization
    if 'Budget_Allocated_USD' in df.columns and 'Amount_Spent_USD' in df.columns:
        over_budget = df[df['Amount_Spent_USD'] > df['Budget_Allocated_USD']]
        if len(over_budget) > 0:
            issues.append(f"{len(over_budget)} campaigns exceeded their allocated budget")
    
    # Check for missing geographic data
    if 'Geo_Target' in df.columns:
        unique_geos = df['Geo_Target'].nunique()
        if unique_geos < 2:
            suggestions.append("Consider expanding to more geographic markets for better analysis")
    
    # Check device distribution
    if 'Device_Type' in df.columns:
        device_dist = df['Device_Type'].value_counts()
        if len(device_dist) == 1:
            suggestions.append("All campaigns target the same device type - consider mobile/desktop mix")
    
    return {
        'total_campaigns': len(df),
        'date_range': f"{df['Start_Date'].min()} to {df['End_Date'].max()}" if 'Start_Date' in df.columns else "N/A",
        'channels': df['Channel'].unique().tolist() if 'Channel' in df.columns else [],
        'issues': issues,
        'suggestions': suggestions,
        'data_quality_score': max(0, 100 - len(issues) * 10 - len(suggestions) * 5)
    }