import pandas as pd
import numpy as np

class MarketingRecommender:
    def __init__(self):
        self.recommendations = []
        
    def generate_recommendations(self, df, predictions=None, patterns=None):
        """Generate strategic marketing recommendations"""
        self.recommendations = []
        
        # Channel performance recommendations
        self._analyze_channel_performance(df)
        
        # Budget allocation recommendations
        self._analyze_budget_allocation(df)
        
        # Timing recommendations
        self._analyze_timing_patterns(df)
        
        # Campaign optimization recommendations
        self._analyze_campaign_performance(df)
        
        # Prediction-based recommendations
        if predictions:
            self._prediction_based_recommendations(predictions)
        
        return self.recommendations
    
    def _analyze_channel_performance(self, df):
        """Analyze channel performance and generate recommendations"""
        channel_metrics = df.groupby('channel').agg({
            'roi': 'mean',
            'ctr': 'mean',
            'conversion_rate': 'mean',
            'spend': 'sum'
        }).reset_index()
        
        # Find best performing channel
        best_channel = channel_metrics.loc[channel_metrics['roi'].idxmax()]
        worst_channel = channel_metrics.loc[channel_metrics['roi'].idxmin()]
        
        if best_channel['roi'] > 0.5:
            self.recommendations.append({
                'type': 'Channel Optimization',
                'priority': 'High',
                'recommendation': f"Increase budget allocation to {best_channel['channel']} (ROI: {best_channel['roi']:.2f})",
                'impact': 'Revenue Growth',
                'confidence': 0.85
            })
        
        if worst_channel['roi'] < 0:
            self.recommendations.append({
                'type': 'Channel Optimization',
                'priority': 'Medium',
                'recommendation': f"Consider reducing spend on {worst_channel['channel']} (ROI: {worst_channel['roi']:.2f})",
                'impact': 'Cost Reduction',
                'confidence': 0.75
            })
    
    def _analyze_budget_allocation(self, df):
        """Analyze budget allocation efficiency"""
        total_spend = df['spend'].sum()
        total_revenue = df['revenue'].sum()
        overall_roi = (total_revenue - total_spend) / total_spend
        
        # Channel spend analysis
        channel_spend = df.groupby('channel').agg({
            'spend': 'sum',
            'revenue': 'sum',
            'roi': 'mean'
        }).reset_index()
        
        channel_spend['spend_percentage'] = channel_spend['spend'] / total_spend * 100
        
        # Find underinvested high-ROI channels
        high_roi_channels = channel_spend[channel_spend['roi'] > overall_roi]
        low_spend_high_roi = high_roi_channels[high_roi_channels['spend_percentage'] < 20]
        
        for _, channel in low_spend_high_roi.iterrows():
            self.recommendations.append({
                'type': 'Budget Allocation',
                'priority': 'High',
                'recommendation': f"Increase budget for {channel['channel']} from {channel['spend_percentage']:.1f}% (High ROI: {channel['roi']:.2f})",
                'impact': 'Revenue Growth',
                'confidence': 0.80
            })
    
    def _analyze_timing_patterns(self, df):
        """Analyze timing patterns and generate recommendations"""
        if 'date' not in df.columns:
            return
            
        df_copy = df.copy()
        df_copy['day_of_week'] = df_copy['date'].dt.day_name()
        df_copy['hour'] = df_copy['date'].dt.hour
        
        # Weekly patterns
        agg_dict = {}
        for metric in ['ctr', 'conversion_rate', 'roi']:
            if metric in df_copy.columns:
                agg_dict[metric] = 'mean'
        
        if not agg_dict:
            return
            
        weekly_performance = df_copy.groupby('day_of_week').agg(agg_dict).reset_index()
        
        if 'roi' not in weekly_performance.columns:
            return
            
        best_day = weekly_performance.loc[weekly_performance['roi'].idxmax()]
        
        if best_day['roi'] > weekly_performance['roi'].mean() * 1.2:
            self.recommendations.append({
                'type': 'Timing Optimization',
                'priority': 'Medium',
                'recommendation': f"Focus campaigns on {best_day['day_of_week']} (ROI: {best_day['roi']:.2f})",
                'impact': 'Performance Improvement',
                'confidence': 0.70
            })
        
        # Monthly patterns
        if 'roi' not in df_copy.columns:
            return
            
        df_copy['month'] = df_copy['date'].dt.month
        monthly_performance = df_copy.groupby('month')['roi'].mean()
        best_months = monthly_performance.nlargest(3)
        
        month_names = {1: 'January', 2: 'February', 3: 'March', 4: 'April', 
                      5: 'May', 6: 'June', 7: 'July', 8: 'August',
                      9: 'September', 10: 'October', 11: 'November', 12: 'December'}
        
        best_month_names = [month_names[month] for month in best_months.index]
        
        self.recommendations.append({
            'type': 'Seasonal Planning',
            'priority': 'Medium',
            'recommendation': f"Plan major campaigns for {', '.join(best_month_names[:2])} (highest ROI months)",
            'impact': 'Strategic Planning',
            'confidence': 0.65
        })
    
    def _analyze_campaign_performance(self, df):
        """Analyze individual campaign performance"""
        campaign_metrics = df.groupby('campaign').agg({
            'roi': 'mean',
            'ctr': 'mean',
            'conversion_rate': 'mean',
            'spend': 'sum'
        }).reset_index()
        
        # Top performing campaigns
        top_campaigns = campaign_metrics.nlargest(3, 'roi')
        
        for _, campaign in top_campaigns.iterrows():
            if campaign['roi'] > 1.0:
                self.recommendations.append({
                    'type': 'Campaign Scaling',
                    'priority': 'High',
                    'recommendation': f"Scale up '{campaign['campaign']}' campaign (ROI: {campaign['roi']:.2f})",
                    'impact': 'Revenue Growth',
                    'confidence': 0.85
                })
        
        # Underperforming campaigns
        poor_campaigns = campaign_metrics[campaign_metrics['roi'] < 0]
        
        for _, campaign in poor_campaigns.iterrows():
            self.recommendations.append({
                'type': 'Campaign Optimization',
                'priority': 'High',
                'recommendation': f"Optimize or pause '{campaign['campaign']}' campaign (ROI: {campaign['roi']:.2f})",
                'impact': 'Cost Reduction',
                'confidence': 0.80
            })
    
    def _prediction_based_recommendations(self, predictions):
        """Generate recommendations based on predictions"""
        if 'roi' in predictions:
            avg_predicted_roi = np.mean(predictions['roi'])
            
            if avg_predicted_roi > 0.5:
                self.recommendations.append({
                    'type': 'Predictive Insight',
                    'priority': 'Medium',
                    'recommendation': f"Predicted ROI is strong ({avg_predicted_roi:.2f}). Consider increasing overall budget.",
                    'impact': 'Revenue Growth',
                    'confidence': 0.70
                })
            elif avg_predicted_roi < 0:
                self.recommendations.append({
                    'type': 'Predictive Alert',
                    'priority': 'High',
                    'recommendation': f"Predicted ROI is negative ({avg_predicted_roi:.2f}). Review targeting and creative.",
                    'impact': 'Risk Mitigation',
                    'confidence': 0.75
                })
    
    def get_top_recommendations(self, n=5):
        """Get top N recommendations sorted by priority and confidence"""
        priority_order = {'High': 3, 'Medium': 2, 'Low': 1}
        
        sorted_recommendations = sorted(
            self.recommendations,
            key=lambda x: (priority_order[x['priority']], x['confidence']),
            reverse=True
        )
        
        return sorted_recommendations[:n]
    
    def format_recommendations_for_display(self):
        """Format recommendations for dashboard display"""
        formatted = []
        
        for i, rec in enumerate(self.get_top_recommendations(), 1):
            formatted.append({
                'rank': i,
                'type': rec['type'],
                'priority': rec['priority'],
                'recommendation': rec['recommendation'],
                'expected_impact': rec['impact'],
                'confidence': f"{rec['confidence']*100:.0f}%"
            })
        
        return formatted