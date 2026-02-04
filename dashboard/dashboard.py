"""
Advanced Smart City Dashboard using Streamlit and Plotly
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from iot.iot_simulator import IoTSimulator
from utils.config import ZONES

# Set page configuration
st.set_page_config(
    page_title="Smart Urban Water Demand Forecasting",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .critical { color: #FF4B4B; font-weight: bold; }
    .warning { color: #FFA500; font-weight: bold; }
    .alert { color: #FFD700; font-weight: bold; }
    .normal { color: #2DA02D; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

class Dashboard:
    """Streamlit Dashboard for Water Demand Forecasting System"""
    
    def __init__(self):
        self.iot_simulator = None
        self.forecasts = {}
        self.dss_recommendations = {}
        
    def initialize_session(self):
        """Initialize session state"""
        if 'page' not in st.session_state:
            st.session_state.page = 'Overview'
        if 'iot_running' not in st.session_state:
            st.session_state.iot_running = False
        if 'data_history' not in st.session_state:
            st.session_state.data_history = []
    
    def render_sidebar(self):
        """Render sidebar navigation"""
        st.sidebar.title("🌊 Water Demand System")
        st.sidebar.markdown("---")
        
        page = st.sidebar.radio(
            "Select Page",
            ["Overview", "Live IoT Data", "Demand Forecasting", 
             "ML vs LSTM Comparison", "Decision Support", "Analytics"]
        )
        st.session_state.page = page
        
        st.sidebar.markdown("---")
        st.sidebar.subheader("Settings")
        
        # Time range selector
        time_range = st.sidebar.selectbox(
            "Select Time Range",
            ["Last Hour", "Last 24 Hours", "Last 7 Days", "Last 30 Days"]
        )
        
        # Zone selector
        selected_zones = st.sidebar.multiselect(
            "Select Zones",
            ZONES,
            default=ZONES
        )
        
        return {
            'time_range': time_range,
            'selected_zones': selected_zones
        }
    
    def render_overview(self):
        """Render overview dashboard"""
        st.title("💧 Smart Urban Water Demand Forecasting Dashboard")
        st.markdown("Real-time monitoring and AI-driven decision support system")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Supply Capacity",
                value="5,000 L/min",
                delta=None
            )
        
        with col2:
            st.metric(
                label="Current Demand",
                value="3,250 L/min",
                delta="-2%",
                delta_color="inverse"
            )
        
        with col3:
            st.metric(
                label="System Utilization",
                value="65%",
                delta="+3%"
            )
        
        with col4:
            st.metric(
                label="Forecasted Peak",
                value="4,100 L/min",
                delta="Next 24hrs"
            )
        
        st.markdown("---")
        
        # Current status by zone
        st.subheader("📍 Zone Status Overview")
        
        zones_data = {
            'Zone': ZONES,
            'Current Demand (L/min)': [np.random.randint(500, 1000) for _ in ZONES],
            'Utilization (%)': [np.random.randint(50, 85) for _ in ZONES],
            'Status': ['Normal'] * len(ZONES)
        }
        
        df_zones = pd.DataFrame(zones_data)
        st.dataframe(df_zones, use_container_width=True)
        
        # Visualization
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure(data=[
                go.Bar(
                    x=ZONES,
                    y=df_zones['Current Demand (L/min)'],
                    marker_color='lightblue',
                    name='Demand'
                )
            ])
            fig.add_hline(y=5000, line_dash="dash", line_color="red", 
                         annotation_text="Capacity")
            fig.update_layout(
                title="Current Demand by Zone",
                xaxis_title="Zone",
                yaxis_title="Demand (L/min)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = go.Figure(data=[
                go.Indicator(
                    mode="gauge+number+delta",
                    value=65,
                    title={'text': "System Utilization"},
                    delta={'reference': 70},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "darkblue"},
                        'steps': [
                            {'range': [0, 50], 'color': "lightgreen"},
                            {'range': [50, 75], 'color': "lightyellow"},
                            {'range': [75, 100], 'color': "lightcoral"}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': 90
                        }
                    }
                )
            ])
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    def render_iot_data(self):
        """Render live IoT data dashboard"""
        st.title("📡 Live IoT Smart Water Meters")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("▶️ Start Monitoring", key="start_iot"):
                st.session_state.iot_running = True
        
        with col2:
            if st.button("⏹️ Stop Monitoring", key="stop_iot"):
                st.session_state.iot_running = False
        
        with col3:
            update_freq = st.selectbox("Update Frequency", ["1s", "5s", "10s", "30s"])
        
        st.markdown("---")
        
        # Create sample IoT data
        iot_data = []
        for zone in ZONES:
            iot_data.append({
                'Zone': zone,
                'Flow Rate (L/min)': np.random.randint(100, 500),
                'Tank Level (%)': np.random.randint(60, 95),
                'Daily Usage (L)': np.random.randint(50000, 150000),
                'Status': '✅ Active'
            })
        
        df_iot = pd.DataFrame(iot_data)
        st.dataframe(df_iot, use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure(data=[
                go.Box(y=df_iot['Flow Rate (L/min)'], name='Flow Rate')
            ])
            fig.update_layout(
                title="Flow Rate Distribution",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = go.Figure(data=[
                go.Indicator(
                    mode="number+gauge",
                    value=df_iot['Tank Level (%)'].mean(),
                    title={'text': "Avg Tank Level"},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "navy"},
                        'steps': [
                            {'range': [0, 50], 'color': "lightcoral"},
                            {'range': [50, 75], 'color': "lightyellow"},
                            {'range': [75, 100], 'color': "lightgreen"}
                        ]
                    }
                )
            ])
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    def render_forecasting(self):
        """Render demand forecasting dashboard"""
        st.title("🔮 Demand Forecasting")
        
        col1, col2 = st.columns(2)
        
        with col1:
            forecast_type = st.selectbox("Forecast Type", ["7-Day", "30-Day"])
        
        with col2:
            selected_zone = st.selectbox("Select Zone", ZONES)
        
        st.markdown("---")
        
        # Generate sample forecast data
        days = 7 if forecast_type == "7-Day" else 30
        dates = pd.date_range(start=datetime.now(), periods=days, freq='D')
        
        ml_forecast = np.random.normal(3500, 300, days)
        lstm_forecast = np.random.normal(3400, 250, days)
        ensemble_forecast = (ml_forecast + lstm_forecast) / 2
        
        df_forecast = pd.DataFrame({
            'Date': dates,
            'ML Forecast': ml_forecast,
            'LSTM Forecast': lstm_forecast,
            'Ensemble Forecast': ensemble_forecast
        })
        
        # Plot forecasts
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=df_forecast['Date'], y=df_forecast['ML Forecast'],
            name='ML Forecast', mode='lines+markers'
        ))
        
        fig.add_trace(go.Scatter(
            x=df_forecast['Date'], y=df_forecast['LSTM Forecast'],
            name='LSTM Forecast', mode='lines+markers'
        ))
        
        fig.add_trace(go.Scatter(
            x=df_forecast['Date'], y=df_forecast['Ensemble Forecast'],
            name='Ensemble Forecast', mode='lines+markers', line=dict(width=3)
        ))
        
        fig.add_hline(y=5000, line_dash="dash", line_color="red", 
                     annotation_text="Capacity Limit")
        
        fig.update_layout(
            title=f"{forecast_type} Demand Forecast - {selected_zone}",
            xaxis_title="Date",
            yaxis_title="Demand (L/min)",
            height=500,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Forecast statistics
        st.subheader("📊 Forecast Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Peak Demand", f"{ensemble_forecast.max():.0f} L/min")
        
        with col2:
            st.metric("Min Demand", f"{ensemble_forecast.min():.0f} L/min")
        
        with col3:
            st.metric("Avg Demand", f"{ensemble_forecast.mean():.0f} L/min")
        
        with col4:
            utilization = (ensemble_forecast.mean() / 5000) * 100
            st.metric("Avg Utilization", f"{utilization:.1f}%")
    
    def render_ml_lstm_comparison(self):
        """Render ML vs LSTM comparison"""
        st.title("⚔️ ML vs LSTM Model Comparison")
        
        st.markdown("Compare performance and predictions of different models")
        
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("Model Metrics")
            metrics_data = {
                'Model': ['Linear Regression', 'Random Forest', 'LSTM'],
                'MAE': [125.5, 95.3, 87.2],
                'RMSE': [185.2, 142.8, 128.5]
            }
            df_metrics = pd.DataFrame(metrics_data)
            st.dataframe(df_metrics, use_container_width=True)
        
        with col2:
            fig = go.Figure(data=[
                go.Bar(name='MAE', x=['LR', 'RF', 'LSTM'], y=[125.5, 95.3, 87.2]),
                go.Bar(name='RMSE', x=['LR', 'RF', 'LSTM'], y=[185.2, 142.8, 128.5])
            ])
            fig.update_layout(title="Error Metrics Comparison", height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col3:
            fig = go.Figure(data=[
                go.Indicator(
                    mode="number",
                    value=87.2,
                    title="Best MAE (LSTM)",
                    domain={'x': [0, 1], 'y': [0, 1]}
                )
            ])
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Prediction comparison
        st.subheader("Prediction Comparison on Test Data")
        
        n_samples = 50
        actual = np.random.normal(3500, 300, n_samples)
        lr_pred = actual + np.random.normal(0, 125, n_samples)
        rf_pred = actual + np.random.normal(0, 95, n_samples)
        lstm_pred = actual + np.random.normal(0, 87, n_samples)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            y=actual, name='Actual',
            mode='lines+markers', line=dict(color='black', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            y=lr_pred, name='Linear Regression',
            mode='lines', line=dict(dash='dash')
        ))
        
        fig.add_trace(go.Scatter(
            y=rf_pred, name='Random Forest',
            mode='lines', line=dict(dash='dash')
        ))
        
        fig.add_trace(go.Scatter(
            y=lstm_pred, name='LSTM',
            mode='lines', line=dict(dash='dash')
        ))
        
        fig.update_layout(
            title="Model Predictions vs Actual Values",
            xaxis_title="Test Sample",
            yaxis_title="Demand (L/min)",
            height=500,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_decision_support(self):
        """Render decision support system dashboard"""
        st.title("🎯 Decision Support System")
        
        st.markdown("Alerts, recommendations, and water management strategies")
        
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("System Status", "⚠️ WARNING", "High utilization")
        
        with col2:
            st.metric("Critical Alerts", "2", "-1 since last hour")
        
        with col3:
            st.metric("Priority Zones", "3", "Requiring attention")
        
        st.markdown("---")
        
        # Active alerts
        st.subheader("🚨 Active Alerts")
        
        alerts = [
            {'Zone': 'Central', 'Level': 'CRITICAL', 'Message': 'Demand exceeds 85% capacity', 'Time': '5 mins ago'},
            {'Zone': 'South', 'Level': 'WARNING', 'Message': 'Demand approaching capacity', 'Time': '15 mins ago'},
            {'Zone': 'North', 'Level': 'ALERT', 'Message': 'Monitor demand closely', 'Time': '1 hour ago'}
        ]
        
        df_alerts = pd.DataFrame(alerts)
        
        # Color code alerts
        def color_alert(level):
            colors = {'CRITICAL': '🔴', 'WARNING': '🟠', 'ALERT': '🟡', 'NORMAL': '🟢'}
            return colors.get(level, '⚪')
        
        for idx, alert in enumerate(alerts):
            with st.container(border=True):
                col1, col2, col3 = st.columns([1, 3, 2])
                with col1:
                    st.write(f"{color_alert(alert['Level'])} {alert['Level']}")
                with col2:
                    st.write(f"**{alert['Zone']}**: {alert['Message']}")
                with col3:
                    st.write(f"_{alert['Time']}_")
        
        st.markdown("---")
        
        # Rationing plan
        st.subheader("💧 Current Rationing Plan")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info("""
            **MODERATE RATIONING (20% Reduction)**
            
            - Mandatory 20% water reduction across all sectors
            - Priority: Domestic & Essential services
            - Actions:
              - Stop park irrigation
              - Restrict industrial use
              - Limit agricultural irrigation
            """)
        
        with col2:
            fig = go.Figure(data=[
                go.Pie(
                    labels=['Domestic', 'Industrial', 'Agricultural', 'Other'],
                    values=[40, 25, 20, 15],
                    title='Water Allocation'
                )
            ])
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Priority zones
        st.subheader("📍 Priority Zones")
        
        priority_data = {
            'Rank': [1, 2, 3],
            'Zone': ['Central', 'South', 'East'],
            'Utilization': [87, 78, 72],
            'Action Required': ['Implement cuts', 'Monitor closely', 'Prepare contingencies']
        }
        
        df_priority = pd.DataFrame(priority_data)
        st.dataframe(df_priority, use_container_width=True)
    
    def render_analytics(self):
        """Render analytics and historical data"""
        st.title("📈 Analytics & Historical Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            metric_type = st.selectbox("Select Metric", ["Demand", "Utilization", "Tank Level"])
        
        with col2:
            time_period = st.selectbox("Time Period", ["Last 24 Hours", "Last 7 Days", "Last 30 Days"])
        
        st.markdown("---")
        
        # Generate sample historical data
        if time_period == "Last 24 Hours":
            n_points = 24
            freq = 'H'
        elif time_period == "Last 7 Days":
            n_points = 7
            freq = 'D'
        else:
            n_points = 30
            freq = 'D'
        
        dates = pd.date_range(end=datetime.now(), periods=n_points, freq=freq)
        
        if metric_type == "Demand":
            values = np.random.normal(3500, 300, n_points)
        elif metric_type == "Utilization":
            values = np.random.normal(70, 10, n_points)
        else:
            values = np.random.normal(78, 8, n_points)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates, y=values,
            fill='tozeroy',
            name=metric_type
        ))
        
        fig.update_layout(
            title=f"{metric_type} - {time_period}",
            xaxis_title="Date",
            yaxis_title=metric_type,
            height=500,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Summary statistics
        st.subheader("Summary Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Mean", f"{values.mean():.1f}")
        
        with col2:
            st.metric("Std Dev", f"{values.std():.1f}")
        
        with col3:
            st.metric("Min", f"{values.min():.1f}")
        
        with col4:
            st.metric("Max", f"{values.max():.1f}")
    
    def run(self):
        """Run the dashboard"""
        self.initialize_session()
        sidebar_config = self.render_sidebar()
        
        # Render selected page
        if st.session_state.page == 'Overview':
            self.render_overview()
        elif st.session_state.page == 'Live IoT Data':
            self.render_iot_data()
        elif st.session_state.page == 'Demand Forecasting':
            self.render_forecasting()
        elif st.session_state.page == 'ML vs LSTM Comparison':
            self.render_ml_lstm_comparison()
        elif st.session_state.page == 'Decision Support':
            self.render_decision_support()
        elif st.session_state.page == 'Analytics':
            self.render_analytics()

if __name__ == "__main__":
    dashboard = Dashboard()
    dashboard.run()
