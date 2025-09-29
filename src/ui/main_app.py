"""
Main Streamlit Application
Entry point for the SKAI-DASH application with integrated chatbot and visualization
"""

import streamlit as st
import sys
import os
import pandas as pd
from typing import Dict, Any, Optional

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from ui.chatbot_sidebar import ChatbotSidebar
from ui.visualization_engine import VisualizationEngine
from agents.data_analyzer import LibraryFirstDataAnalyzer
from core.ollama_client import OllamaClient
from utils.config import Config


class SKAIDashApp:
    """Main SKAI-DASH application class"""
    
    def __init__(self):
        self.config = Config()
        self.setup_page_config()
        self.initialize_session_state()
        
        # Initialize components
        try:
            self.ai_client = OllamaClient()
            self.data_analyzer = LibraryFirstDataAnalyzer(self.ai_client)
        except Exception as e:
            st.warning(f"AI client unavailable: {e}. Running in offline mode.")
            self.ai_client = None
            self.data_analyzer = LibraryFirstDataAnalyzer(None)
        
        self.chatbot = ChatbotSidebar(self.data_analyzer)
        self.viz_engine = VisualizationEngine()
    
    def setup_page_config(self):
        """Setup Streamlit page configuration"""
        st.set_page_config(
            page_title="SKAI-DASH",
            page_icon="📊",
            layout="wide",
            initial_sidebar_state="expanded",
            menu_items={
                'Get Help': 'https://github.com/your-repo/skai-dash',
                'Report a bug': 'https://github.com/your-repo/skai-dash/issues',
                'About': "SKAI-DASH: AI-Powered Data Visualization Tool for Optical Engineering"
            }
        )
    
    def initialize_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'current_data' not in st.session_state:
            st.session_state.current_data = None
        if 'current_analysis' not in st.session_state:
            st.session_state.current_analysis = None
        if 'current_visualization' not in st.session_state:
            st.session_state.current_visualization = None
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'user_preferences' not in st.session_state:
            st.session_state.user_preferences = {}
    
    def render_header(self):
        """Render application header"""
        st.markdown("""
        <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 1rem; margin-bottom: 2rem; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 3rem;">📊 SKAI-DASH</h1>
            <p style="color: white; margin: 0.5rem 0 0 0; font-size: 1.2rem;">
                AI-Powered Data Visualization Tool for Optical Engineering
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_main_content(self):
        """Render main content area"""
        col1, col2 = st.columns([2, 1])
        
        with col1:
            self.render_visualization_area()
        
        with col2:
            self.render_data_info_area()
    
    def render_visualization_area(self):
        """Render the main visualization area"""
        st.markdown("### 📊 Visualization Dashboard")
        
        if st.session_state.current_data is not None:
            # Show current visualization
            if st.session_state.current_visualization:
                self.viz_engine.render_current_visualization()
            else:
                st.info("📈 Upload data and select a visualization to get started!")
                
                # Show data preview
                st.markdown("#### 📋 Data Preview")
                st.dataframe(st.session_state.current_data.head(10), use_container_width=True)
        else:
            # Welcome screen
            self.render_welcome_screen()
    
    def render_data_info_area(self):
        """Render data information and controls area"""
        st.markdown("### 📊 Data Information")
        
        if st.session_state.current_data is not None:
            df = st.session_state.current_data
            
            # Data summary metrics
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Rows", len(df))
                st.metric("Columns", len(df.columns))
            with col2:
                st.metric("Missing Values", df.isnull().sum().sum())
                st.metric("Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")
            
            # Data types
            st.markdown("#### 📋 Column Types")
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
            
            st.write(f"**Numeric:** {len(numeric_cols)} columns")
            st.write(f"**Categorical:** {len(categorical_cols)} columns")
            
            # Show analysis results if available
            if st.session_state.current_analysis:
                self.render_analysis_results()
        else:
            st.info("📁 Upload data to see information and analysis results")
    
    def render_analysis_results(self):
        """Render analysis results"""
        analysis = st.session_state.current_analysis
        
        st.markdown("#### 🔍 Analysis Results")
        
        # Pattern match
        pattern_match = analysis.get("data_classification", {}).get("pattern_match", {})
        if pattern_match:
            best_match = pattern_match.get("best_match", "Unknown")
            match_score = pattern_match.get("match_score", 0)
            
            st.success(f"**Detected Pattern:** {best_match}")
            st.write(f"**Confidence:** {match_score:.2f}")
        
        # Visualization suggestions
        suggestions = analysis.get("data_classification", {}).get("visualization_suggestions", [])
        if suggestions:
            st.markdown("#### 💡 Suggested Visualizations")
            for suggestion in suggestions[:3]:
                st.write(f"• **{suggestion['plot_type']}**: {suggestion['reason']}")
    
    def render_welcome_screen(self):
        """Render welcome screen when no data is loaded"""
        st.markdown("""
        ## 🚀 Welcome to SKAI-DASH!
        
        **SKAI-DASH** is your AI-powered data visualization companion for optical engineering.
        
        ### 🎯 What you can do:
        - 📁 **Upload CSV/Excel files** with your optical engineering data
        - 🤖 **Get AI-powered insights** and visualization suggestions
        - 📊 **Create interactive dashboards** with professional templates
        - 🔍 **Explore your data** with intelligent filtering and controls
        
        ### 📊 Supported Data Types:
        - **Spectrum Analyzer Data** - Frequency domain analysis
        - **Oscilloscope Data** - Time domain signal analysis  
        - **Optical Measurements** - Device characterization
        - **Electrical Circuits** - RF circuit measurements
        - **Test Results** - Quality control data
        - **Engineering Metrics** - Production and business data
        
        ### 🚀 Getting Started:
        1. Use the **chatbot in the sidebar** to upload your data
        2. Ask for visualization suggestions
        3. Explore your data with interactive dashboards
        
        **Ready to start?** Check out the chatbot in the sidebar! 👉
        """)
        
        # Show example data options
        st.markdown("#### 📚 Example Data")
        if st.button("Load Example Data (Optical Measurements)"):
            self.load_example_data()
    
    def load_example_data(self):
        """Load example data for demonstration"""
        try:
            df = pd.read_csv("data/synthetic/optical_measurements.csv")
            st.session_state.current_data = df
            st.session_state.current_analysis = self.data_analyzer.analyze_dataset(df, "optical_measurements.csv")
            st.success("✅ Example data loaded! Check the chatbot for visualization suggestions.")
            st.rerun()
        except Exception as e:
            st.error(f"Failed to load example data: {e}")
    
    def run(self):
        """Run the main application"""
        # Render header
        self.render_header()
        
        # Render chatbot sidebar
        self.chatbot.render_sidebar()
        
        # Render main content
        self.render_main_content()
        
        # Handle chat interactions
        self.handle_chat_interactions()
    
    def handle_chat_interactions(self):
        """Handle interactions from the chatbot"""
        # This will be called when the chatbot updates session state
        if st.session_state.get("chat_update"):
            # Refresh the visualization if needed
            if st.session_state.current_data is not None and st.session_state.current_analysis is None:
                st.session_state.current_analysis = self.data_analyzer.analyze_dataset(
                    st.session_state.current_data
                )
                st.rerun()


def main():
    """Main application entry point"""
    app = SKAIDashApp()
    app.run()


if __name__ == "__main__":
    main()

