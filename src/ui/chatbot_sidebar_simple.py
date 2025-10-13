"""
Simplified Sidebar
File upload and AI insights only - chat interface removed
"""

import streamlit as st
import pandas as pd
import sys
import os
from typing import Dict, Any
from datetime import datetime

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from agents.data_analyzer import LibraryFirstDataAnalyzer
from core.event_bus import event_bus, EventType


class ChatbotSidebar:
    """Simplified sidebar interface - upload and AI insights only"""
    
    def __init__(self, data_analyzer: LibraryFirstDataAnalyzer):
        self.data_analyzer = data_analyzer
        self.initialize_state()
    
    def initialize_state(self):
        """Initialize sidebar state"""
        if 'current_filename' not in st.session_state:
            st.session_state.current_filename = None
        if 'last_uploaded_filename' not in st.session_state:
            st.session_state.last_uploaded_filename = None
    
    def render_sidebar(self) -> None:
        """Render the simplified sidebar"""
        with st.sidebar:
            self.render_header()
            self.render_file_upload()
            self.render_ai_insights_toggle()
    
    def render_header(self):
        """Render sidebar header"""
        st.markdown("""
        <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 1rem; border-radius: 0.5rem; margin-bottom: 1rem; text-align: center;">
            <h3 style="color: white; margin: 0;">🎯 SKAI-DASH</h3>
            <p style="color: white; margin: 0.5rem 0 0 0; font-size: 0.9rem;">
                AI-Powered Data Visualization
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_file_upload(self):
        """Render file upload section"""
        st.markdown("### 📁 Upload Data")
        
        uploaded_file = st.file_uploader(
            "Choose a CSV or Excel file",
            type=['csv', 'xlsx', 'xls'],
            help="Upload your data for analysis and visualization"
        )
        
        if uploaded_file is not None:
            self.handle_file_upload(uploaded_file)
    
    def handle_file_upload(self, uploaded_file) -> None:
        """Handle uploaded file and process data"""
        try:
            # Check if this is the same file as before
            if uploaded_file.name == st.session_state.last_uploaded_filename:
                return
            
            # Determine file type and read data
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(uploaded_file)
            else:
                st.error("Unsupported file format. Please upload CSV or Excel files.")
                return
            
            # Publish data uploaded event
            event_bus.publish_sync(
                EventType.DATA_UPLOADED,
                {
                    'data': df,
                    'filename': uploaded_file.name,
                    'file_size': len(df),
                    'columns': list(df.columns)
                },
                'chatbot_sidebar'
            )
            
            # Track the uploaded filename
            st.session_state.last_uploaded_filename = uploaded_file.name
            
            # Analyze the data (includes confounder detection!)
            with st.spinner("🔍 Analyzing your data..."):
                analysis_result = self.data_analyzer.analyze_dataset(df, uploaded_file.name)
                
                # Publish analysis completed event
                event_bus.publish_sync(
                    EventType.ANALYSIS_COMPLETED,
                    {
                        'analysis': analysis_result,
                        'filename': uploaded_file.name
                    },
                    'chatbot_sidebar'
                )
            
            # Show success message
            st.success(f"✅ Data loaded: {df.shape[0]} rows × {df.shape[1]} columns")
            
            # Show detected pattern
            pattern = analysis_result['data_classification']['pattern_match'].get('best_match', 'Unknown')
            st.info(f"🎯 Detected pattern: **{pattern}**")
            
            # Show confounders if detected
            if analysis_result.get('confounders'):
                with st.expander("🔍 Detected Confounders (for Smart Plot)"):
                    for conf in analysis_result['confounders']:
                        st.caption(f"• **{conf['column']}** ({conf['priority']} priority): {conf['reason']}")
            
        except Exception as e:
            st.error(f"❌ Error loading file: {str(e)}")
    
    def render_ai_insights_toggle(self):
        """Render AI insights toggle (opt-in feature)"""
        with st.expander("🧠 AI Deep Insights (Optional)", expanded=False):
            st.caption("Enable for advanced AI-powered data analysis (uses more AI resources)")
            
            enable_insights = st.checkbox(
                "Enable AI Insights",
                value=False,
                key="enable_ai_insights",
                help="When enabled, AI will provide detailed statistical analysis and recommendations"
            )
            
            if enable_insights and st.session_state.current_data is not None:
                with st.spinner("🔍 AI is analyzing your data deeply..."):
                    insights = self._get_deep_ai_insights()
                    if insights:
                        st.markdown("**AI Insights:**")
                        st.markdown(insights)
                    else:
                        st.info("No additional insights available")
    
    def _get_deep_ai_insights(self):
        """Get deep AI insights (heavy AI usage ~500-1000 tokens)"""
        if not self.data_analyzer or not self.data_analyzer.ai_client:
            return "AI client not available for deep insights"
        
        try:
            df = st.session_state.current_data
            
            # Create comprehensive data summary
            summary = f"""Dataset Analysis:
- Shape: {df.shape[0]} rows x {df.shape[1]} columns
- Columns: {', '.join(df.columns.tolist())}
- Numeric columns: {', '.join(df.select_dtypes(include=['number']).columns.tolist())}
- Categorical columns: {', '.join(df.select_dtypes(include=['object', 'category']).columns.tolist())}
- Missing values: {df.isnull().sum().sum()}
- Memory usage: {df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB

Provide deep insights including:
1. Statistical anomalies or patterns
2. Correlation insights
3. Data quality observations
4. Recommended next analysis steps
Keep response under 300 words."""
            
            insights = self.data_analyzer.ai_client.analyze_data(summary)
            return insights
            
        except Exception as e:
            return f"Error getting AI insights: {e}"

