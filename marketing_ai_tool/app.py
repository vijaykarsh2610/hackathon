import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_utils import clean_data, generate_sample_data, calculate_metrics, load_mockdata
from utils.data_validator import validate_mockdata
from model.pattern_detector import PatternDetector
from model.predictor import MarketingPredictor
from model.recommender import MarketingRecommender

# Page configuration
st.set_page_config(
    page_title="AI Marketing Strategy Optimizer",
    page_icon="📊",
    layout="wide"
)

# Professional CSS for office hackathon presentation
custom_css = """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}



/* Premium animated title */
.main-title {
    background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4, #f093fb);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 3.2rem;
    font-weight: 800;
    text-align: center;
    margin-bottom: 2rem;
    animation: titleGlow 3s ease-in-out infinite alternate, textShimmer 4s ease-in-out infinite;
    text-shadow: 0 0 30px rgba(99, 102, 241, 0.3);
    letter-spacing: -1px;
}

@keyframes titleGlow {
    from { filter: drop-shadow(0 0 10px rgba(99, 102, 241, 0.3)); }
    to { filter: drop-shadow(0 0 20px rgba(139, 92, 246, 0.5)); }
}

@keyframes textShimmer {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Premium metric cards with hover effects */
.metric-container {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.2), rgba(248, 250, 252, 0.15));
    backdrop-filter: blur(20px);
    padding: 1.5rem;
    border-radius: 16px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.1), inset 0 1px 0 rgba(255,255,255,0.2);
    border: 1px solid rgba(255, 255, 255, 0.3);
    border-left: 4px solid #6366f1;
    margin: 1rem 0;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}

.metric-container::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
    transition: left 0.5s;
}

.metric-container:hover::before {
    left: 100%;
}

.metric-container:hover {
    transform: translateY(-5px) scale(1.02);
    box-shadow: 0 15px 40px rgba(0,0,0,0.2), inset 0 1px 0 rgba(255,255,255,0.3);
    border-left-color: #8b5cf6;
}

.metric-container:hover {
    transform: translateY(-2px);
}

/* Dark theme metric cards */
@media (prefers-color-scheme: dark) {
    .metric-container {
        background: rgba(30, 41, 59, 0.9);
        color: #e2e8f0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    }
}

/* Upload section - enhanced gradient */
.upload-box {
    border: 2px dashed #6366f1;
    border-radius: 15px;
    padding: 2rem;
    text-align: center;
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(139, 92, 246, 0.05));
    backdrop-filter: blur(10px);
    margin: 1rem 0;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.1);
}

@media (prefers-color-scheme: dark) {
    .upload-box {
        background: rgba(99, 102, 241, 0.1);
        border-color: #8b5cf6;
    }
}

/* Success messages - universal colors */
.success-alert {
    background: rgba(34, 197, 94, 0.1);
    color: #059669;
    padding: 1rem;
    border-radius: 6px;
    border-left: 4px solid #10b981;
    margin: 1rem 0;
}

@media (prefers-color-scheme: dark) {
    .success-alert {
        background: rgba(34, 197, 94, 0.15);
        color: #6ee7b7;
    }
}

/* Info cards - enhanced gradient */
.info-card {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(139, 92, 246, 0.1));
    backdrop-filter: blur(10px);
    padding: 1.5rem;
    border-radius: 12px;
    border-left: 4px solid #6366f1;
    margin: 1.5rem 0;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.1);
}

@media (prefers-color-scheme: dark) {
    .info-card {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(139, 92, 246, 0.15));
        color: #e2e8f0;
    }
}

/* Recommendation cards - enhanced styling */
.recommendation-item {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.95), rgba(248, 250, 252, 0.9));
    backdrop-filter: blur(15px);
    padding: 1.5rem;
    border-radius: 12px;
    margin: 1rem 0;
    box-shadow: 0 6px 25px rgba(0,0,0,0.15);
    border-left: 4px solid #6366f1;
    transition: transform 0.2s ease;
}

.recommendation-item:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(0,0,0,0.2);
}

@media (prefers-color-scheme: dark) {
    .recommendation-item {
        background: rgba(30, 41, 59, 0.9);
        color: #e2e8f0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.3);
    }
}

.priority-high { border-left-color: #ef4444; }
.priority-medium { border-left-color: #f59e0b; }
.priority-low { border-left-color: #10b981; }

/* Premium animated buttons */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6, #f093fb);
    background-size: 200% 200%;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.8rem 2rem;
    font-weight: 700;
    font-size: 0.95rem;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.stButton > button::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
    transition: left 0.5s;
}

.stButton > button:hover::before {
    left: 100%;
}

.stButton > button:hover {
    transform: translateY(-3px) scale(1.05);
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.5);
    background-position: 100% 0;
}

/* Premium floating badge */
.hackathon-badge {
    position: fixed;
    top: 20px;
    right: 20px;
    background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4, #f093fb);
    background-size: 300% 300%;
    color: white;
    padding: 1rem 1.5rem;
    border-radius: 30px;
    font-weight: 800;
    font-size: 0.9rem;
    box-shadow: 0 8px 25px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.2);
    z-index: 1000;
    animation: badgeFloat 3s ease-in-out infinite, badgeGlow 4s ease-in-out infinite;
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.2);
    text-transform: uppercase;
    letter-spacing: 1px;
}

@keyframes badgeFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-5px); }
}

@keyframes badgeGlow {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

/* Enhanced Streamlit components */
.stSelectbox > div > div {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.2);
}

.stMetric {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(15px);
    padding: 1rem;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.2);
    transition: all 0.3s ease;
}

.stMetric:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(0,0,0,0.15);
}

/* Loading animations */
.stSpinner {
    border-color: #6366f1 !important;
}

/* Enhanced dataframe styling */
.stDataFrame {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(15px);
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.2);
}

</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# Initialize session state
if 'data' not in st.session_state:
    st.session_state.data = None
if 'models_trained' not in st.session_state:
    st.session_state.models_trained = False

def main():
    # Add hackathon badge
    st.markdown('''
    <div class="hackathon-badge">
        🏆 Techment Hackathon 2025
    </div>
    ''', unsafe_allow_html=True)
    
    st.markdown('<h1 class="main-title">🚀 AI-Powered Marketing Strategy Optimizer</h1>', unsafe_allow_html=True)
    st.markdown('''
    <div class="info-card">
        <h3 style="margin: 0 0 1rem 0; color: #6366f1;">🎯 AI-Powered Marketing Intelligence Platform</h3>
        <p style="margin: 0;">Upload marketing data → Get AI insights → Optimize campaigns → Increase ROI</p>
        <div style="margin-top: 1rem; display: flex; gap: 3rem; justify-content: center; font-size: 0.9em;">
            <span>🧠 Pattern Detection</span>
            <span>🔮 Performance Prediction</span>
            <span>💡 Strategic Recommendations</span>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # Sidebar for navigation
    with st.sidebar:
        st.title("Navigation")
        page = st.selectbox("Choose a section", [
            "Data Upload", 
            "Pattern Analysis", 
            "Performance Prediction", 
            "Strategic Recommendations"
        ])
        
        st.markdown("---")
        
        # Data status indicator
        st.markdown("### 📊 Data Status")
        if st.session_state.data is not None:
            st.success("✅ Data Loaded")
            st.info(f"Records: {len(st.session_state.data):,}")
            st.info(f"Channels: {st.session_state.data['channel'].nunique()}")
        else:
            st.warning("⚠️ No Data Loaded")
            st.info("Upload CSV or generate sample data")
    
    if page == "Data Upload":
        data_upload_page()
    elif page == "Pattern Analysis":
        pattern_analysis_page()
    elif page == "Performance Prediction":
        prediction_page()
    elif page == "Strategic Recommendations":
        recommendations_page()

def data_upload_page():
    st.header("📁 Data Upload & Overview")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('''
        <div class="upload-box">
            <h3 style="margin: 0 0 0.5rem 0; color: #6366f1;">📊 Upload Marketing Data</h3>
            <p style="margin: 0; color: #666;">CSV with columns: date, channel, campaign, impressions, clicks, conversions, spend, revenue</p>
        </div>
        ''', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Choose a CSV file", 
            type="csv",
            help="Upload your marketing dataset with columns: date, channel, campaign, impressions, clicks, conversions, spend, revenue",
            label_visibility="collapsed"
        )
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.write("**Columns found:**", list(df.columns))
                df = clean_data(df)
                df = calculate_metrics(df)
                st.session_state.data = df
                st.markdown('<div class="success-alert"><strong>✅ Success!</strong> Data uploaded and processed successfully!</div>', unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"Error processing file: {str(e)}")
                st.write("**Expected columns:** date, channel, campaign, impressions, clicks, conversions, spend, revenue")
    
    with col2:
        st.subheader("Demo Data")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 Load Real Campaign Data"):
                try:
                    df = load_mockdata()
                    st.session_state.data = df
                    
                    # Validate data quality
                    validation_results = validate_mockdata(pd.read_csv('data/mockdata.csv'))
                    st.session_state.validation = validation_results
                    
                    st.balloons()
                    st.markdown('<div class="success-alert"><strong>✅ Real campaign data loaded!</strong></div>', unsafe_allow_html=True)
                    
                    # Show data quality summary
                    st.info(f"📊 Data Quality Score: {validation_results['data_quality_score']}/100")
                    
                except Exception as e:
                    st.error(f"Error loading data: {str(e)}")
        
        with col2:
            if st.button("🚀 Generate Sample Dataset"):
                df = generate_sample_data()
                st.session_state.data = df
                st.balloons()
                st.markdown('<div class="success-alert"><strong>✅ Demo data ready!</strong></div>', unsafe_allow_html=True)
    
    # Display data overview
    if st.session_state.data is not None:
        df = st.session_state.data
        
        # Data Quality Report
        if 'validation' in st.session_state:
            st.subheader("🔍 Data Quality Report")
            validation = st.session_state.validation
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Quality Score", f"{validation['data_quality_score']}/100")
            with col2:
                st.metric("Total Campaigns", validation['total_campaigns'])
            with col3:
                st.metric("Channels", len(validation['channels']))
            
            if validation['issues']:
                st.warning("⚠️ **Data Issues Found:**")
                for issue in validation['issues']:
                    st.write(f"• {issue}")
            
            if validation['suggestions']:
                st.info("💡 **Optimization Suggestions:**")
                for suggestion in validation['suggestions']:
                    st.write(f"• {suggestion}")
        
        st.subheader("📊 Data Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Records", len(df))
        with col2:
            if 'date' in df.columns:
                try:
                    # Ensure date column is datetime
                    df['date'] = pd.to_datetime(df['date'])
                    date_range = f"{df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}"
                except:
                    date_range = "Date format issue"
            else:
                date_range = "No date column"
            st.metric("Date Range", date_range)
        with col3:
            st.metric("Channels", df['channel'].nunique() if 'channel' in df.columns else 0)
        with col4:
            st.metric("Campaigns", df['campaign'].nunique() if 'campaign' in df.columns else 0)
        
        # Data preview
        st.subheader("Data Preview")
        st.dataframe(df.head(10))
        
        # Basic metrics
        st.subheader("Key Metrics Summary")
        metrics_summary = df.agg({
            'impressions': 'sum',
            'clicks': 'sum',
            'conversions': 'sum',
            'spend': 'sum',
            'revenue': 'sum',
            'ctr': 'mean',
            'conversion_rate': 'mean',
            'roi': 'mean'
        })
        
        col1, col2 = st.columns(2)
        metrics_data = [
            ("👁️ Total Impressions", f"{metrics_summary['impressions']:,.0f}", "#3498db"),
            ("👆 Total Clicks", f"{metrics_summary['clicks']:,.0f}", "#e74c3c"),
            ("✅ Total Conversions", f"{metrics_summary['conversions']:,.0f}", "#2ecc71"),
            ("📊 Average CTR", f"{metrics_summary['ctr']:.3%}", "#f39c12"),
            ("💸 Total Spend", f"${metrics_summary['spend']:,.2f}", "#e74c3c"),
            ("💰 Total Revenue", f"${metrics_summary['revenue']:,.2f}", "#27ae60"),
            ("🎯 Conversion Rate", f"{metrics_summary['conversion_rate']:.3%}", "#8e44ad"),
            ("📈 Average ROI", f"{metrics_summary['roi']:.2f}x", "#f39c12")
        ]
        
        for i, (label, value, color) in enumerate(metrics_data):
            col = col1 if i < 4 else col2
            with col:
                st.markdown(f'''
                <div class="metric-container" style="border-left-color: {color};">
                    <h4 style="color: {color}; margin: 0; font-size: 0.9em;">{label}</h4>
                    <h2 style="margin: 0.3rem 0; color: #2c3e50;">{value}</h2>
                </div>
                ''', unsafe_allow_html=True)

def pattern_analysis_page():
    st.header("🔍 Pattern Analysis")
    
    if st.session_state.data is None:
        st.warning("Please upload data first!")
        return
    
    df = st.session_state.data
    detector = PatternDetector()
    
    # Campaign clustering
    st.subheader("Campaign Performance Clusters")
    campaign_clusters = detector.detect_campaign_segments(df)
    
    col1, col2 = st.columns([2, 1])
    with col1:
        cluster_fig = detector.create_cluster_visualization(campaign_clusters)
        st.plotly_chart(cluster_fig, use_container_width=True)
    
    with col2:
        st.write("**Cluster Summary:**")
        cluster_summary = campaign_clusters.groupby('cluster_label').agg({
            'campaign': 'count',
            'roi': 'mean',
            'conversion_rate': 'mean'
        }).round(3)
        st.dataframe(cluster_summary)
    
    # Channel analysis
    st.subheader("Channel Performance Analysis")
    channel_metrics = detector.analyze_channel_performance(df)
    
    col1, col2 = st.columns(2)
    with col1:
        channel_fig = detector.create_channel_comparison(channel_metrics)
        st.plotly_chart(channel_fig, use_container_width=True)
    
    with col2:
        st.write("**Channel Metrics:**")
        st.dataframe(channel_metrics.round(3))
    
    # Enhanced Interactive Visualizations
    st.subheader("🌍 Geographic & Device Analysis")
    
    col1, col2 = st.columns(2)
    with col1:
        geo_fig = detector.create_geo_performance_map(df)
        if geo_fig:
            st.plotly_chart(geo_fig, use_container_width=True)
        else:
            st.info("Geographic data not available")
    
    with col2:
        device_fig = detector.create_device_performance_chart(df)
        if device_fig:
            st.plotly_chart(device_fig, use_container_width=True)
        else:
            st.info("Device data not available")
    
    # Budget Analysis
    st.subheader("💰 Budget Allocation Analysis")
    budget_fig = detector.create_budget_utilization_chart(df)
    if budget_fig:
        st.plotly_chart(budget_fig, use_container_width=True)
    else:
        st.info("Budget data not available")
    


def prediction_page():
    st.header("🔮 Performance Prediction")
    
    if st.session_state.data is None:
        st.warning("Please upload data first!")
        return
    
    df = st.session_state.data
    predictor = MarketingPredictor()
    
    # Train models
    if not st.session_state.models_trained:
        with st.spinner("Training prediction models..."):
            models = predictor.train_performance_models(df)
            st.session_state.models_trained = True
            st.session_state.predictor = predictor
        st.balloons()
        st.markdown('<div class="success-alert"><strong>🤖 Success!</strong> AI models trained successfully!</div>', unsafe_allow_html=True)
    else:
        predictor = st.session_state.predictor
    
    # Model performance
    st.subheader("Model Performance")
    col1, col2, col3 = st.columns(3)
    
    for i, (target, model_info) in enumerate(predictor.models.items()):
        with [col1, col2, col3][i]:
            st.metric(
                f"{target.upper()} Model",
                f"R² Score: {model_info['r2']:.3f}",
                f"MAE: {model_info['mae']:.4f}"
            )
    
    # Feature importance
    st.subheader("Feature Importance (ROI Model)")
    importance_df = predictor.get_feature_importance('roi')
    if importance_df is not None:
        fig = px.bar(importance_df.head(10), x='importance', y='feature', 
                    orientation='h', title='Top 10 Most Important Features')
        st.plotly_chart(fig, use_container_width=True)
    
    # Time series forecast
    st.subheader("ROI Forecast (Next 30 Days)")
    historical_data, forecast_data = predictor.forecast_time_series(df, 'roi', periods=30)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=historical_data['date'], 
        y=historical_data['roi'],
        mode='lines',
        name='Historical ROI'
    ))
    fig.add_trace(go.Scatter(
        x=forecast_data['date'], 
        y=forecast_data['forecast'],
        mode='lines',
        name='Forecasted ROI',
        line=dict(dash='dash')
    ))
    fig.update_layout(title='ROI Forecast', xaxis_title='Date', yaxis_title='ROI')
    st.plotly_chart(fig, use_container_width=True)

def recommendations_page():
    st.header("💡 Strategic Recommendations")
    
    if st.session_state.data is None:
        st.warning("Please upload data first!")
        return
    
    df = st.session_state.data
    recommender = MarketingRecommender()
    
    # Generate recommendations
    with st.spinner("Generating AI recommendations..."):
        recommendations = recommender.generate_recommendations(df)
        formatted_recs = recommender.format_recommendations_for_display()
    
    st.subheader("🎯 Top Strategic Recommendations")
    
    for rec in formatted_recs:
        priority_class = f"priority-{rec['priority'].lower()}"
        priority_emoji = {'High': '🔴', 'Medium': '🟡', 'Low': '🟢'}[rec['priority']]
        
        st.markdown(f'''
        <div class="recommendation-item {priority_class}">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h4 style="margin: 0;">#{rec['rank']} {rec['type']}</h4>
                <div style="display: flex; gap: 1rem; align-items: center;">
                    <span style="background: linear-gradient(135deg, #6366f1, #8b5cf6); color: white; padding: 0.3rem 1rem; border-radius: 15px; font-size: 0.9em;">
                        {rec['confidence']} Confidence
                    </span>
                    <span>{priority_emoji} {rec['priority']}</span>
                </div>
            </div>
            <div style="background: #f8f9fa; padding: 1rem; border-radius: 6px; margin-bottom: 0.8rem;">
                <strong>💡 Recommendation:</strong><br>
                <span style="font-size: 1.05em;">{rec['recommendation']}</span>
            </div>
            <div style="background: #e8f5e8; padding: 0.8rem; border-radius: 6px;">
                <strong>🎯 Impact:</strong> {rec['expected_impact']}
            </div>
        </div>
        ''', unsafe_allow_html=True)
    
    # Recommendation summary
    st.subheader("📈 Recommendation Summary")
    
    rec_types = [rec['type'] for rec in formatted_recs]
    type_counts = pd.Series(rec_types).value_counts()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.pie(values=type_counts.values, names=type_counts.index, 
                    title='Recommendations by Type')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        priorities = [rec['priority'] for rec in formatted_recs]
        priority_counts = pd.Series(priorities).value_counts()
        
        fig = px.bar(x=priority_counts.index, y=priority_counts.values,
                    title='Recommendations by Priority')
        st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()