import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import plotly.express as px
import plotly.graph_objects as go

class PatternDetector:
    def __init__(self):
        self.scaler = StandardScaler()
        self.kmeans = None
        
    def detect_campaign_segments(self, df):
        """Segment campaigns using KMeans clustering"""
        # Prepare features for clustering
        available_features = []
        potential_features = ['impressions', 'clicks', 'conversions', 'spend', 'revenue', 'ctr', 'conversion_rate', 'roi']
        
        for feature in potential_features:
            if feature in df.columns:
                available_features.append(feature)
        
        if len(available_features) < 3:
            raise ValueError(f"Need at least 3 features for clustering. Available: {available_features}")
        
        # Aggregate by campaign
        campaign_data = df.groupby('campaign')[available_features].mean().reset_index()
        
        # Add additional info for visualization
        if 'Geo_Target' in df.columns:
            campaign_data = campaign_data.merge(
                df.groupby('campaign')['Geo_Target'].first().reset_index(), 
                on='campaign'
            )
        if 'Device_Type' in df.columns:
            campaign_data = campaign_data.merge(
                df.groupby('campaign')['Device_Type'].first().reset_index(), 
                on='campaign'
            )
        
        # Scale features
        X = self.scaler.fit_transform(campaign_data[available_features])
        
        # Perform clustering
        self.kmeans = KMeans(n_clusters=3, random_state=42)
        campaign_data['cluster'] = self.kmeans.fit_predict(X)
        
        # Intelligently assign cluster labels based on actual performance
        cluster_performance = campaign_data.groupby('cluster')[['roi', 'conversion_rate']].mean()
        
        # Calculate overall performance score (ROI + conversion_rate)
        cluster_performance['performance_score'] = cluster_performance['roi'] + cluster_performance['conversion_rate']
        
        # Sort clusters by performance score and assign labels
        sorted_clusters = cluster_performance.sort_values('performance_score', ascending=False)
        
        cluster_mapping = {}
        cluster_ids = sorted_clusters.index.tolist()
        
        if len(cluster_ids) >= 3:
            cluster_mapping[cluster_ids[0]] = 'High Performers'
            cluster_mapping[cluster_ids[1]] = 'Average Performers' 
            cluster_mapping[cluster_ids[2]] = 'Low Performers'
        elif len(cluster_ids) == 2:
            cluster_mapping[cluster_ids[0]] = 'High Performers'
            cluster_mapping[cluster_ids[1]] = 'Low Performers'
        else:
            cluster_mapping[cluster_ids[0]] = 'Average Performers'
        
        campaign_data['cluster_label'] = campaign_data['cluster'].map(cluster_mapping)
        
        return campaign_data
    
    def analyze_channel_performance(self, df):
        """Analyze performance patterns by channel"""
        channel_metrics = df.groupby('channel').agg({
            'impressions': 'sum',
            'clicks': 'sum',
            'conversions': 'sum',
            'spend': 'sum',
            'revenue': 'sum',
            'ctr': 'mean',
            'conversion_rate': 'mean',
            'roi': 'mean'
        }).reset_index()
        
        return channel_metrics
    
    def detect_seasonal_patterns(self, df):
        """Detect seasonal patterns in marketing data"""
        if 'date' not in df.columns:
            return pd.DataFrame(), pd.DataFrame()
            
        df_copy = df.copy()
        df_copy['month'] = df_copy['date'].dt.month
        df_copy['day_of_week'] = df_copy['date'].dt.day_name()
        
        # Available metrics check
        available_metrics = []
        for metric in ['ctr', 'conversion_rate', 'roi']:
            if metric in df_copy.columns:
                available_metrics.append(metric)
        
        if not available_metrics:
            return pd.DataFrame(), pd.DataFrame()
        
        agg_dict = {metric: 'mean' for metric in available_metrics}
        
        monthly_performance = df_copy.groupby('month').agg(agg_dict).reset_index()
        weekly_performance = df_copy.groupby('day_of_week').agg(agg_dict).reset_index()
        
        return monthly_performance, weekly_performance
    
    def create_cluster_visualization(self, campaign_data):
        """Create enhanced interactive visualization for campaign clusters"""
        hover_data = ['campaign', 'ctr', 'impressions', 'clicks']
        if 'Geo_Target' in campaign_data.columns:
            hover_data.append('Geo_Target')
        if 'Device_Type' in campaign_data.columns:
            hover_data.append('Device_Type')
            
        fig = px.scatter(campaign_data, 
                        x='roi', 
                        y='conversion_rate',
                        color='cluster_label',
                        size='spend',
                        hover_data=hover_data,
                        title='📊 Campaign Performance Clusters - Interactive Analysis',
                        labels={'roi': 'ROI', 'conversion_rate': 'Conversion Rate'},
                        color_discrete_map={
                            'High Performers': '#2E8B57',
                            'Average Performers': '#FFD700', 
                            'Low Performers': '#DC143C'
                        })
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12),
            title_font_size=16,
            showlegend=True
        )
        
        return fig
    
    def create_channel_comparison(self, channel_metrics):
        """Create enhanced interactive channel performance comparison"""
        fig = go.Figure()
        
        # ROI bars with custom colors
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
        fig.add_trace(go.Bar(
            name='ROI (%)',
            x=channel_metrics['channel'],
            y=channel_metrics['roi'] * 100,
            yaxis='y',
            marker_color=colors[:len(channel_metrics)],
            text=[f'{x:.1f}%' for x in channel_metrics['roi'] * 100],
            textposition='auto'
        ))
        
        # CTR line
        fig.add_trace(go.Scatter(
            name='CTR (%)',
            x=channel_metrics['channel'],
            y=channel_metrics['ctr'] * 100,
            yaxis='y2',
            mode='lines+markers+text',
            line=dict(color='red', width=3),
            marker=dict(size=8),
            text=[f'{x:.2f}%' for x in channel_metrics['ctr'] * 100],
            textposition='top center'
        ))
        
        fig.update_layout(
            title='📈 Channel Performance Comparison - ROI vs CTR',
            yaxis=dict(title='ROI (%)', side='left'),
            yaxis2=dict(title='CTR (%)', overlaying='y', side='right'),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12),
            title_font_size=16,
            hovermode='x unified'
        )
        
        return fig
    
    def create_geo_performance_map(self, df):
        """Create geographic performance visualization"""
        if 'Geo_Target' not in df.columns:
            return None
            
        geo_metrics = df.groupby('Geo_Target').agg({
            'spend': 'sum',
            'revenue': 'sum', 
            'roi': 'mean',
            'conversions': 'sum'
        }).reset_index()
        
        fig = px.bar(geo_metrics, 
                    x='Geo_Target', 
                    y='revenue',
                    color='roi',
                    title='🌍 Geographic Performance Analysis',
                    labels={'revenue': 'Revenue ($)', 'Geo_Target': 'Geographic Target'},
                    color_continuous_scale='RdYlGn')
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            title_font_size=16
        )
        
        return fig
    
    def create_device_performance_chart(self, df):
        """Create device type performance visualization"""
        if 'Device_Type' not in df.columns:
            return None
            
        device_metrics = df.groupby('Device_Type').agg({
            'ctr': 'mean',
            'conversion_rate': 'mean',
            'spend': 'sum'
        }).reset_index()
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=device_metrics['ctr'] * 100,
            theta=device_metrics['Device_Type'],
            fill='toself',
            name='CTR (%)',
            line_color='blue'
        ))
        
        fig.add_trace(go.Scatterpolar(
            r=device_metrics['conversion_rate'] * 100,
            theta=device_metrics['Device_Type'],
            fill='toself',
            name='Conversion Rate (%)',
            line_color='red'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, max(device_metrics['ctr'].max(), device_metrics['conversion_rate'].max()) * 100])
            ),
            title='📱 Device Performance Radar Chart',
            title_font_size=16
        )
        
        return fig
    
    def create_budget_utilization_chart(self, df):
        """Create budget allocation analysis"""
        if 'budget_utilization' not in df.columns:
            return None
            
        budget_data = df.groupby('campaign').agg({
            'budget_utilization': 'mean',
            'roi': 'mean',
            'spend': 'sum'
        }).reset_index()
        
        # Sort by ROI for better visualization
        budget_data = budget_data.sort_values('roi', ascending=True)
        
        fig = px.bar(budget_data,
                    x='roi',
                    y='campaign',
                    orientation='h',
                    color='budget_utilization',
                    title='💰 Budget Allocation vs ROI Analysis',
                    labels={'roi': 'ROI', 'campaign': 'Campaign', 'budget_utilization': 'Budget Utilization'},
                    color_continuous_scale='RdYlGn')
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            title_font_size=16,
            height=400
        )
        
        return fig