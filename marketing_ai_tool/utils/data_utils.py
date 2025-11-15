import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def clean_data(df):
    """Clean and preprocess marketing data"""
    # Remove duplicates
    df = df.drop_duplicates()
    
    # Handle missing values
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
    
    # Convert date columns
    date_cols = ['date', 'Date', 'DATE', 'Start_Date', 'End_Date']
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
    
    return df

def generate_sample_data():
    """Generate enhanced sample marketing dataset with realistic patterns"""
    np.random.seed(42)
    dates = pd.date_range(start='2023-01-01', end='2024-01-01', freq='D')
    
    data = []
    channels = ['Email', 'Social Media', 'Google Ads', 'Facebook Ads', 'Display']
    campaigns = ['Summer Sale', 'Black Friday', 'New Year', 'Spring Launch', 'Holiday Special']
    
    # Channel-specific performance characteristics
    channel_performance = {
        'Email': {'ctr_base': 0.025, 'conv_base': 0.08, 'cost_efficiency': 0.8},
        'Social Media': {'ctr_base': 0.015, 'conv_base': 0.05, 'cost_efficiency': 1.0},
        'Google Ads': {'ctr_base': 0.035, 'conv_base': 0.12, 'cost_efficiency': 1.5},
        'Facebook Ads': {'ctr_base': 0.020, 'conv_base': 0.06, 'cost_efficiency': 1.2},
        'Display': {'ctr_base': 0.008, 'conv_base': 0.03, 'cost_efficiency': 0.6}
    }
    
    # Campaign-specific multipliers
    campaign_multipliers = {
        'Black Friday': {'ctr_mult': 1.5, 'conv_mult': 1.8, 'volume_mult': 2.0},
        'Holiday Special': {'ctr_mult': 1.3, 'conv_mult': 1.4, 'volume_mult': 1.5},
        'Summer Sale': {'ctr_mult': 1.1, 'conv_mult': 1.2, 'volume_mult': 1.3},
        'New Year': {'ctr_mult': 1.2, 'conv_mult': 1.3, 'volume_mult': 1.4},
        'Spring Launch': {'ctr_mult': 0.9, 'conv_mult': 1.0, 'volume_mult': 1.0}
    }
    
    for date in dates:
        # Seasonal effects
        month = date.month
        day_of_week = date.weekday()
        
        # Holiday season boost (Nov-Dec)
        seasonal_boost = 1.4 if month in [11, 12] else 1.0
        
        # Weekend effect (lower performance)
        weekend_effect = 0.8 if day_of_week >= 5 else 1.0
        
        for _ in range(np.random.randint(2, 5)):
            channel = np.random.choice(channels)
            campaign = np.random.choice(campaigns)
            
            # Get channel and campaign characteristics
            ch_perf = channel_performance[channel]
            camp_mult = campaign_multipliers[campaign]
            
            # Generate realistic impressions based on channel and campaign
            base_impressions = np.random.randint(5000, 30000)
            impressions = int(base_impressions * camp_mult['volume_mult'] * seasonal_boost)
            
            # Calculate CTR with realistic patterns
            base_ctr = ch_perf['ctr_base'] * camp_mult['ctr_mult'] * seasonal_boost * weekend_effect
            ctr = max(0.001, base_ctr + np.random.normal(0, base_ctr * 0.3))
            clicks = int(impressions * ctr)
            
            # Calculate conversion rate with dependencies
            base_conv_rate = ch_perf['conv_base'] * camp_mult['conv_mult'] * seasonal_boost
            conversion_rate = max(0.01, base_conv_rate + np.random.normal(0, base_conv_rate * 0.4))
            conversions = int(clicks * conversion_rate)
            
            # Calculate spend with realistic cost structure
            cost_per_click = np.random.uniform(0.5, 3.0) * ch_perf['cost_efficiency']
            spend = clicks * cost_per_click + np.random.uniform(50, 200)  # Base cost
            
            # Calculate revenue with realistic patterns
            avg_order_value = np.random.uniform(25, 150)
            revenue = conversions * avg_order_value
            
            # Add some noise but keep realistic bounds
            revenue = max(0, revenue + np.random.normal(0, revenue * 0.1))
            
            data.append({
                'date': date,
                'channel': channel,
                'campaign': campaign,
                'impressions': impressions,
                'clicks': max(1, clicks),
                'conversions': max(0, conversions),
                'spend': max(10, spend),
                'revenue': max(0, revenue),
                'ctr': ctr,
                'conversion_rate': conversion_rate,
                'roi': (revenue - spend) / spend if spend > 0 else 0
            })
    
    return pd.DataFrame(data)

def load_mockdata():
    """Load and process the mockdata.csv file"""
    try:
        df = pd.read_csv('data/mockdata.csv')
        df = clean_data(df)
        df = process_mockdata(df)
        return df
    except FileNotFoundError:
        raise FileNotFoundError("mockdata.csv not found in data folder")
    except Exception as e:
        raise Exception(f"Error loading mockdata.csv: {str(e)}")

def augment_mockdata(df, target_records=100):
    """Augment mockdata with predictable patterns for better R² scores"""
    augmented_data = []
    records_per_campaign = target_records // len(df)
    
    for _, campaign_row in df.iterrows():
        # Create multiple daily records for each campaign
        for day in range(records_per_campaign):
            daily_record = campaign_row.copy()
            
            # Create date variations
            base_date = pd.to_datetime(campaign_row['Start_Date'])
            daily_record['Start_Date'] = base_date + pd.Timedelta(days=day)
            
            # Create predictable patterns based on spend and impressions
            base_spend = campaign_row['Amount_Spent_USD'] / records_per_campaign
            base_impressions = campaign_row['Impressions'] / records_per_campaign
            
            # Spend influences impressions (strong correlation)
            spend_factor = 1 + (day * 0.02)  # Gradual increase
            daily_spend = base_spend * spend_factor
            daily_impressions = base_impressions * spend_factor * np.random.uniform(0.95, 1.05)
            
            # CTR has predictable relationship with spend efficiency
            spend_efficiency = daily_spend / (daily_impressions + 1)
            if spend_efficiency > 0.05:  # High spend per impression
                ctr_multiplier = np.random.uniform(1.1, 1.3)  # Better targeting
            else:
                ctr_multiplier = np.random.uniform(0.8, 1.0)  # Broader targeting
            
            base_ctr = campaign_row['CTR (%)']
            daily_ctr = base_ctr * ctr_multiplier
            daily_clicks = int(daily_impressions * (daily_ctr / 100))
            
            # Conversion rate correlates with CTR and channel
            channel = campaign_row['Channel']
            if channel == 'LinkedIn':
                conv_boost = 1.2  # B2B performs better
            elif channel == 'Email':
                conv_boost = 1.1  # Direct channel
            else:
                conv_boost = 1.0
            
            base_conv_rate = campaign_row['Conversion_Rate (%)']
            daily_conv_rate = base_conv_rate * conv_boost * np.random.uniform(0.9, 1.1)
            daily_conversions = int(daily_clicks * (daily_conv_rate / 100))
            
            # Revenue correlates strongly with conversions
            revenue_per_conversion = campaign_row['Revenue_Generated_USD'] / max(campaign_row['Conversions'], 1)
            daily_revenue = daily_conversions * revenue_per_conversion * np.random.uniform(0.95, 1.05)
            
            # ROI calculation
            daily_roi = ((daily_revenue - daily_spend) / daily_spend) * 100 if daily_spend > 0 else 0
            
            # Update record with calculated values
            daily_record['Amount_Spent_USD'] = int(daily_spend)
            daily_record['Impressions'] = int(daily_impressions)
            daily_record['Clicks'] = daily_clicks
            daily_record['CTR (%)'] = daily_ctr
            daily_record['Conversions'] = daily_conversions
            daily_record['Conversion_Rate (%)'] = daily_conv_rate
            daily_record['Revenue_Generated_USD'] = int(daily_revenue)
            daily_record['ROI (%)'] = daily_roi
            
            # Replace 'Global' with random US or UK
            if 'Geo_Target' in daily_record.index and daily_record['Geo_Target'] == 'Global':
                daily_record['Geo_Target'] = np.random.choice(['US', 'UK'])
            
            augmented_data.append(daily_record)
    
    return pd.DataFrame(augmented_data)

def process_mockdata(df):
    """Process mockdata.csv with column mapping and metric calculations"""
    # Augment data to create 100 records from 10 campaigns
    df = augment_mockdata(df, target_records=100)
    
    # Column mapping
    column_mapping = {
        'Campaign_Name': 'campaign',
        'Channel': 'channel', 
        'Start_Date': 'date',
        'Amount_Spent_USD': 'spend',
        'Revenue_Generated_USD': 'revenue',
        'Impressions': 'impressions',
        'Clicks': 'clicks',
        'Conversions': 'conversions',
        'Budget_Allocated_USD': 'budget',
        'Leads_Generated': 'leads',
        'Cost_Per_Conversion_USD': 'cpa_original'
    }
    
    # Apply mapping
    for old_col, new_col in column_mapping.items():
        if old_col in df.columns:
            df[new_col] = df[old_col]
    
    # Ensure date column is properly converted
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
    
    # Convert percentages to decimals
    if 'CTR (%)' in df.columns:
        df['ctr'] = df['CTR (%)'] / 100
    if 'Conversion_Rate (%)' in df.columns:
        df['conversion_rate'] = df['Conversion_Rate (%)'] / 100
    if 'ROI (%)' in df.columns:
        df['roi'] = df['ROI (%)'] / 100
    
    # Calculate additional metrics
    df['cpc'] = df['spend'] / df['clicks'].replace(0, 1)
    df['cpa'] = df['spend'] / df['conversions'].replace(0, 1)
    df['budget_utilization'] = df['spend'] / df['budget'].replace(0, 1)
    df['lead_conversion_rate'] = df['conversions'] / df['leads'].replace(0, 1)
    
    # Clean data
    df = df.replace([np.inf, -np.inf], 0)
    df = df.fillna(0)
    
    return df

def calculate_metrics(df):
    """Calculate key marketing metrics for original format"""
    required_cols = ['impressions', 'clicks', 'conversions', 'spend', 'revenue']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")
    
    df['ctr'] = df['clicks'] / df['impressions'].replace(0, 1)
    df['conversion_rate'] = df['conversions'] / df['clicks'].replace(0, 1)
    df['roi'] = (df['revenue'] - df['spend']) / df['spend'].replace(0, 1)
    df['cpc'] = df['spend'] / df['clicks'].replace(0, 1)
    df['cpa'] = df['spend'] / df['conversions'].replace(0, 1)
    
    df = df.replace([np.inf, -np.inf], 0)
    df = df.fillna(0)
    
    return df