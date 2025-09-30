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
from agents.code_generator import DynamicCodeGenerator
from core.ollama_client import OllamaClient
from core.code_executor import CodeExecutor
from core.session_manager import SessionManager
from core.performance_optimizer import PerformanceOptimizer
from core.version_control import VersionControl, CollaborationManager
from core.cloud_deployment import CloudDeployment
from utils.config import Config
from utils.context_manager import ContextManager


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
        self.code_generator = DynamicCodeGenerator(self.ai_client)
        self.code_executor = CodeExecutor()
        
        # Initialize session and context management
        self.session_manager = SessionManager()
        self.context_manager = ContextManager()
        self.performance_optimizer = PerformanceOptimizer()
        self.version_control = VersionControl()
        self.collaboration_manager = CollaborationManager()
        self.cloud_deployment = CloudDeployment()
        
        # Start session if not already started
        if 'session_id' not in st.session_state:
            session_id = self.session_manager.start_session("default", "analysis")
            st.session_state.session_id = session_id
    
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
        if 'generated_dashboard' not in st.session_state:
            st.session_state.generated_dashboard = None
        if 'dashboard_code' not in st.session_state:
            st.session_state.dashboard_code = None
    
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
            # Show current visualization or generated dashboard
            if st.session_state.generated_dashboard:
                self.render_generated_dashboard()
            elif st.session_state.current_visualization:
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
            # Use performance optimizer for data loading
            df = self.performance_optimizer.lazy_load_data("data/synthetic/optical_measurements.csv")
            
            # Optimize the dataframe
            optimizations = self.performance_optimizer.optimize_for_streamlit(df)
            df = optimizations['optimized_data']
            
            st.session_state.current_data = df
            
            # Create comprehensive data info
            data_info = {
                'filename': 'optical_measurements.csv',
                'shape': df.shape,
                'columns': list(df.columns),
                'data_types': df.dtypes.to_dict(),
                'domain': 'optical_measurements'
            }
            st.session_state.data_info = data_info
            
            # Perform analysis
            analysis = self.data_analyzer.analyze_dataset(df, "optical_measurements.csv")
            st.session_state.current_analysis = analysis
            
            # Add to session management
            self.session_manager.add_data_file("data/synthetic/optical_measurements.csv", data_info)
            self.session_manager.add_analysis(analysis)
            
            st.success("✅ Example data loaded! Check the chatbot for visualization suggestions.")
            st.rerun()
        except Exception as e:
            st.error(f"Failed to load example data: {e}")
    
    def render_generated_dashboard(self):
        """Render generated dashboard"""
        dashboard = st.session_state.generated_dashboard
        
        if dashboard:
            st.markdown("### 🎨 Generated Dashboard")
            
            # Show dashboard metadata
            metadata = dashboard.get('metadata', {})
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Template", dashboard.get('template', 'Unknown'))
            with col2:
                st.metric("Widgets", len(dashboard.get('widgets', [])))
            with col3:
                st.metric("Generation Method", metadata.get('generation_method', 'Unknown'))
            
            # Dashboard controls
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("🔄 Regenerate Dashboard"):
                    self.generate_new_dashboard()
            
            with col2:
                if st.button("📥 Export Code"):
                    self.export_dashboard_code()
            
            with col3:
                if st.button("👁️ Preview Code"):
                    st.session_state.show_code = not st.session_state.get('show_code', False)
            
            # Show code if requested
            if st.session_state.get('show_code', False):
                with st.expander("🔧 Generated Dashboard Code"):
                    st.code(dashboard.get('code', ''), language='python')
            
            # Execute the generated dashboard code
            try:
                self.execute_dashboard_code(dashboard.get('code', ''))
            except Exception as e:
                st.error(f"Error executing dashboard: {str(e)}")
                st.info("Dashboard code generated but execution failed. Check the code preview for details.")
    
    def generate_new_dashboard(self):
        """Generate new dashboard based on current data and analysis"""
        if st.session_state.current_data is not None and st.session_state.current_analysis is not None:
            try:
                with st.spinner("🎨 Generating new dashboard..."):
                    # Get user preferences from session manager
                    user_preferences = self.session_manager.get_user_preferences()
                    
                    dashboard = self.code_generator.generate_dashboard(
                        st.session_state.current_data,
                        st.session_state.current_analysis,
                        user_preferences
                    )
                    
                    st.session_state.generated_dashboard = dashboard
                    st.session_state.dashboard_code = dashboard.get('code', '')
                    
                    # Add to session management
                    dashboard_data = {
                        'template_type': 'dynamic',
                        'domain': st.session_state.current_analysis.get('domain', 'unknown'),
                        'user_preferences': user_preferences,
                        'metadata': dashboard.get('metadata', {})
                    }
                    self.session_manager.add_dashboard(dashboard_data)
                    
                    st.success("✅ Dashboard generated successfully!")
                    st.rerun()
            except Exception as e:
                st.error(f"Failed to generate dashboard: {str(e)}")
        else:
            st.warning("Please upload data first")
    
    def export_dashboard_code(self):
        """Export dashboard code to file"""
        if st.session_state.dashboard_code:
            try:
                file_path = self.code_executor.export_dashboard_code(st.session_state.dashboard_code)
                st.success(f"✅ Dashboard code exported to: {file_path}")
                
                # Provide download button
                with open(file_path, 'r') as f:
                    code_content = f.read()
                
                st.download_button(
                    label="📥 Download Dashboard Code",
                    data=code_content,
                    file_name=f"skai_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py",
                    mime="text/python"
                )
            except Exception as e:
                st.error(f"Failed to export code: {str(e)}")
        else:
            st.warning("No dashboard code to export")
    
    def execute_dashboard_code(self, code: str):
        """Execute dashboard code safely"""
        if st.session_state.current_data is not None:
            try:
                # Prepare execution context
                execution_context = {
                    'df': st.session_state.current_data,
                    'analysis': st.session_state.current_analysis
                }
                
                # Execute the code
                result = self.code_executor.execute_dashboard_code(code, st.session_state.current_data, execution_context)
                
                if result['status'] == 'success':
                    # Code executed successfully, the dashboard should now be rendered
                    pass
                else:
                    st.error(f"Dashboard execution failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                st.error(f"Error executing dashboard code: {str(e)}")
    
    def handle_dashboard_request(self):
        """Handle dashboard generation request from chatbot"""
        if st.session_state.get('dashboard_requested', False):
            st.session_state.dashboard_requested = False
            self.generate_new_dashboard()
    
    def run(self):
        """Run the main application"""
        # Render header
        self.render_header()
        
        # Render chatbot sidebar
        self.chatbot.render_sidebar()
        
        # Add session summary
        self.render_session_summary()
        
        # Render main content
        self.render_main_content()
        
        # Handle chat interactions
        self.handle_chat_interactions()
        
        # Handle dashboard requests
        self.handle_dashboard_request()
    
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
    
    def render_session_summary(self):
        """Render session summary in sidebar"""
        with st.sidebar:
            st.markdown("### 📊 Session Summary")
            
            # Get session summary
            summary = self.session_manager.get_session_summary()
            
            if summary:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Duration", summary.get('duration', '0m'))
                    st.metric("Data Files", summary.get('data_files_count', 0))
                
                with col2:
                    st.metric("Analyses", summary.get('analyses_count', 0))
                    st.metric("Dashboards", summary.get('dashboards_count', 0))
                
                # Show learned preferences
                preferences = self.session_manager.get_user_preferences()
                if preferences:
                    with st.expander("🎯 Learned Preferences"):
                        for pref_type, pref_data in preferences.items():
                            if isinstance(pref_data, dict) and 'analysis_count' in pref_data:
                                st.write(f"**{pref_type.replace('_', ' ').title()}**")
                                st.write(f"Analyses: {pref_data.get('analysis_count', 0)}")
                                if pref_data.get('preferred_visualizations'):
                                    viz_prefs = pref_data['preferred_visualizations']
                                    top_viz = max(viz_prefs.items(), key=lambda x: x[1])
                                    st.write(f"Preferred: {top_viz[0]} ({top_viz[1]}x)")
                                st.write("---")
                
                # Session context
                context_summary = self.session_manager.get_context_summary()
                if context_summary and context_summary != "No active session.":
                    with st.expander("📝 Session Context"):
                        st.text(context_summary)
                
                # Performance metrics
                with st.expander("⚡ Performance Metrics"):
                    perf_report = self.performance_optimizer.get_performance_report()
                    
                    # Cache statistics
                    cache_stats = perf_report['cache_stats']
                    st.metric("Cache Hit Rate", f"{cache_stats['hit_rate']:.1%}")
                    st.metric("Cache Hits", cache_stats['hits'])
                    st.metric("Cache Misses", cache_stats['misses'])
                    
                    # Operation metrics
                    if perf_report['operation_metrics']:
                        st.write("**Operation Times:**")
                        for op, metrics in perf_report['operation_metrics'].items():
                            st.write(f"- {op}: {metrics['avg_time']:.3f}s avg")
                
                # Version control
                with st.expander("📚 Version Control"):
                    if st.session_state.get('dashboard_code'):
                        if st.button("Create Version"):
                            version_id = self.version_control.create_version(
                                st.session_state.dashboard_code,
                                st.session_state.get('generated_dashboard', {}).get('metadata', {}),
                                "default",
                                "Dashboard version from SKAI-DASH"
                            )
                            st.success(f"✅ Created version: {version_id}")
                    
                    # List versions
                    versions = self.version_control.list_versions(limit=5)
                    if versions:
                        st.write("**Recent Versions:**")
                        for version in versions:
                            st.write(f"- {version['version_id'][:12]}... ({version['created_at'][:10]})")
                    
                    if st.button("Show All Versions"):
                        st.write("**All Versions:**")
                        all_versions = self.version_control.list_versions(limit=20)
                        for version in all_versions:
                            with st.expander(f"Version {version['version_id'][:12]}..."):
                                st.write(f"**Created:** {version['created_at']}")
                                st.write(f"**Description:** {version['description']}")
                                if st.button(f"Load Version {version['version_id'][:8]}", key=f"load_{version['version_id']}"):
                                    version_data = self.version_control.get_version(version['version_id'])
                                    if version_data:
                                        st.session_state.dashboard_code = version_data['dashboard_code']
                                        st.success("Version loaded!")
                                        st.rerun()
                
                # Cloud deployment
                with st.expander("☁️ Cloud Deployment"):
                    if st.session_state.get('dashboard_code'):
                        st.write("**Deploy Options:**")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            if st.button("Deploy to Streamlit Cloud"):
                                package_path = self.cloud_deployment.create_deployment_package(
                                    st.session_state.dashboard_code,
                                    "streamlit_cloud",
                                    "SKAI-DASH App",
                                    st.session_state.get('generated_dashboard', {}).get('metadata', {})
                                )
                                st.success(f"✅ Package created: {package_path}")
                                st.info("Upload to https://share.streamlit.io/ to deploy")
                        
                        with col2:
                            if st.button("Create Docker Package"):
                                package_path = self.cloud_deployment.create_deployment_package(
                                    st.session_state.dashboard_code,
                                    "docker",
                                    "SKAI-DASH App",
                                    st.session_state.get('generated_dashboard', {}).get('metadata', {})
                                )
                                st.success(f"✅ Docker package created: {package_path}")
                        
                        # List deployments
                        deployments = self.cloud_deployment.list_deployments()
                        if deployments:
                            st.write("**Previous Deployments:**")
                            for deployment in deployments[:3]:
                                st.write(f"- {deployment.get('deployment_id', 'Unknown')[:12]}... ({deployment.get('created_at', 'Unknown')[:10]})")
            else:
                st.info("No active session")


def main():
    """Main application entry point"""
    app = SKAIDashApp()
    app.run()


if __name__ == "__main__":
    main()

