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
from ui.visualization_controller import VisualizationController
from ui.dynamic_visualization_controller import DynamicVisualizationController
# Debug panel removed in Sprint 4 for production
# from ui.debug_panel import DebugPanel
from agents.data_analyzer import LibraryFirstDataAnalyzer
from agents.code_generator import DynamicCodeGenerator
from agents.plot_recommender import AIPlotRecommender
from core.ai_client import AIClient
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
            self.ai_client = AIClient()
            self.data_analyzer = LibraryFirstDataAnalyzer(self.ai_client)
        except Exception as e:
            st.warning(f"AI client unavailable: {e}. Running in offline mode.")
            self.ai_client = None
            self.data_analyzer = LibraryFirstDataAnalyzer(None)
        
        self.chatbot = ChatbotSidebar(self.data_analyzer)
        self.viz_engine = VisualizationEngine()
        self.visualization_controller = VisualizationController(self.ai_client)
        self.dynamic_visualization_controller = DynamicVisualizationController(self.ai_client)
        self.code_generator = DynamicCodeGenerator(self.ai_client)
        self.code_executor = CodeExecutor()
        # Debug panel removed for production (Sprint 4)
        # self.debug_panel = DebugPanel()
        self.plot_recommender = AIPlotRecommender(self.ai_client)
        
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
        # Sprint 2: AI recommendations
        if 'ai_recommendations' not in st.session_state:
            st.session_state.ai_recommendations = None
        if 'selected_recommendation_index' not in st.session_state:
            st.session_state.selected_recommendation_index = 0
        if 'filtered_data' not in st.session_state:
            st.session_state.filtered_data = None
        if 'data_was_filtered' not in st.session_state:
            st.session_state.data_was_filtered = False
    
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
            # Left column: Visualization with tabs
            self.render_visualization_area()
        
        with col2:
            # Right column: Data preview with filters
            self.render_data_preview_area()
    
    def render_visualization_area(self):
        """Render the main visualization area with tabs"""
        st.markdown("### 📊 Visualization Dashboard")
        
        # Check if data is loaded
        if st.session_state.current_data is None:
            self.render_welcome_screen()
            return
        
        # Create tabs for AI Recommended and Manual Selection
        tab1, tab2 = st.tabs(["🤖 AI Recommended", "📚 Plot Library"])
        
        with tab1:
            # Tab 1: AI-recommended plot with pre-filled parameters
            self.render_ai_recommended_plot()
        
        with tab2:
            # Tab 2: Manual plot selection from library
            self.render_manual_plot_selector()
    
    def render_ai_recommended_plot(self):
        """Render AI-recommended plot in Tab 1"""
        # Get or generate AI recommendations
        if st.session_state.ai_recommendations is None and st.session_state.current_data is not None:
            self._generate_ai_recommendations()
        
        # Show recommendations and plot
        if st.session_state.ai_recommendations:
            recommendations = st.session_state.ai_recommendations
            
            # Show top 3 recommendations with selection
            st.markdown("**AI Recommendations:**")
            
            # Display recommendation options
            rec_options = []
            for i, rec in enumerate(recommendations[:3]):
                rec_options.append(
                    f"{rec.plot_type.title()} - {rec.reasoning} (Confidence: {rec.confidence:.0%})"
                )
            
            selected_index = st.radio(
                "Select plot type:",
                range(len(rec_options)),
                format_func=lambda x: rec_options[x],
                key="ai_rec_selector"
            )
            
            st.session_state.selected_recommendation_index = selected_index
            selected_rec = recommendations[selected_index]
            
            # Show "Update Recommendation" button if data was filtered
            if st.session_state.data_was_filtered:
                if st.button("🔄 Update AI Recommendation", use_container_width=True):
                    self._update_recommendations_for_filtered_data()
                    st.rerun()
            
            # Create plot with AI-recommended parameters
            self._render_recommended_plot(selected_rec)
        else:
            # No recommendations yet
            if st.session_state.current_data is not None:
                if st.button("🤖 Get AI Recommendations", use_container_width=True):
                    self._generate_ai_recommendations()
                    st.rerun()
            else:
                st.info("📤 Upload a file to get AI-powered plot recommendations")
    
    def _generate_ai_recommendations(self):
        """Generate AI plot recommendations for current data"""
        if st.session_state.current_data is None:
            return
        
        with st.spinner("🤖 AI is analyzing your data..."):
            domain = None
            if st.session_state.current_analysis:
                domain = st.session_state.current_analysis.get('data_classification', {}).get('detected_domain')
            
            recommendations = self.plot_recommender.get_recommendations(
                st.session_state.current_data,
                domain=domain,
                top_n=3
            )
            
            st.session_state.ai_recommendations = recommendations
            print(f"[INFO] Generated {len(recommendations)} AI recommendations")
    
    def _update_recommendations_for_filtered_data(self):
        """Update recommendations when data is filtered"""
        if not st.session_state.filtered_data:
            return
        
        original_df = st.session_state.current_data
        filtered_df = st.session_state.filtered_data
        
        previous_rec = None
        if st.session_state.ai_recommendations:
            previous_rec = st.session_state.ai_recommendations[st.session_state.selected_recommendation_index]
        
        should_update, new_recommendations = self.plot_recommender.recommend_for_filtered_data(
            original_df, filtered_df, previous_rec, top_n=3
        )
        
        if should_update:
            st.session_state.ai_recommendations = new_recommendations
            st.info("✨ AI updated recommendations based on filtered data!")
    
    def _render_recommended_plot(self, recommendation):
        """Render plot based on AI recommendation with controls below"""
        import plotly.express as px
        import plotly.graph_objects as go
        
        df = st.session_state.filtered_data if st.session_state.filtered_data is not None else st.session_state.current_data
        
        if df is None:
            st.warning("No data available")
            return
        
        # Get column lists
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        all_cols = df.columns.tolist()
        
        # Plot controls UNDER the plot area (not in sidebar)
        with st.expander("🎨 Plot Controls", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                # X-Axis control
                x_axis = st.selectbox(
                    "X-Axis",
                    options=all_cols,
                    index=all_cols.index(recommendation.x_axis) if recommendation.x_axis and recommendation.x_axis in all_cols else 0,
                    key="ai_x_axis"
                )
            
            with col2:
                # Y-Axis control
                y_axis = st.selectbox(
                    "Y-Axis",
                    options=numeric_cols if numeric_cols else all_cols,
                    index=numeric_cols.index(recommendation.y_axis) if recommendation.y_axis and recommendation.y_axis in numeric_cols else 0,
                    key="ai_y_axis"
                ) if numeric_cols or recommendation.plot_type != "histogram" else None
            
            col3, col4 = st.columns(2)
            
            with col3:
                # Color By control
                color_options = ["None"] + categorical_cols + numeric_cols
                default_color_idx = 0
                if recommendation.color_by and recommendation.color_by in color_options:
                    default_color_idx = color_options.index(recommendation.color_by)
                
                color_by = st.selectbox(
                    "Color By",
                    options=color_options,
                    index=default_color_idx,
                    key="ai_color"
                )
                color_by = None if color_by == "None" else color_by
            
            with col4:
                # Size By control (for scatter plots)
                if recommendation.plot_type == "scatter":
                    size_options = ["None"] + numeric_cols
                    size_by = st.selectbox(
                        "Size By",
                        options=size_options,
                        index=0,
                        key="ai_size"
                    )
                    size_by = None if size_by == "None" else size_by
                else:
                    size_by = None
        
        # Create plot
        try:
            plot_type = recommendation.plot_type
            
            if plot_type == "scatter":
                fig = px.scatter(
                    df, 
                    x=x_axis, 
                    y=y_axis,
                    color=color_by,
                    size=size_by,
                    facet_row=facet_row,
                    facet_col=facet_col,
                    title=f"{y_axis} vs {x_axis}"
                )
            elif plot_type == "line":
                fig = px.line(
                    df,
                    x=x_axis,
                    y=y_axis,
                    color=color_by,
                    facet_row=facet_row,
                    facet_col=facet_col,
                    title=f"{y_axis} over {x_axis}"
                )
            elif plot_type == "bar":
                fig = px.bar(
                    df,
                    x=x_axis,
                    y=y_axis,
                    color=color_by,
                    facet_row=facet_row,
                    facet_col=facet_col,
                    title=f"{y_axis} by {x_axis}"
                )
            elif plot_type == "box":
                fig = px.box(
                    df,
                    x=x_axis,
                    y=y_axis,
                    color=color_by,
                    facet_row=facet_row,
                    facet_col=facet_col,
                    title=f"Distribution of {y_axis}"
                )
            elif plot_type == "histogram":
                fig = px.histogram(
                    df,
                    x=x_axis,
                    color=color_by,
                    facet_row=facet_row,
                    facet_col=facet_col,
                    title=f"Distribution of {x_axis}"
                )
            else:
                # Fallback to scatter
                if x_axis and y_axis:
                    fig = px.scatter(df, x=x_axis, y=y_axis, color=color_by,
                                   title=f"{plot_type.title()} Plot")
                else:
                    fig = go.Figure()
                    fig.add_annotation(text="Cannot create plot with current parameters",
                                     xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
            
            # Display plot
            st.plotly_chart(fig, use_container_width=True, key=f"ai_plot_{recommendation.plot_type}")
            
            # Show plot info
            with st.expander("ℹ️ Plot Details"):
                st.markdown(f"**Plot Type**: {recommendation.plot_type.title()}")
                st.markdown(f"**Reasoning**: {recommendation.reasoning}")
                st.markdown(f"**Confidence**: {recommendation.confidence:.0%}")
                if recommendation.x_axis:
                    st.markdown(f"**X-Axis**: {recommendation.x_axis}")
                if recommendation.y_axis:
                    st.markdown(f"**Y-Axis**: {recommendation.y_axis}")
                if recommendation.color_by:
                    st.markdown(f"**Color By**: {recommendation.color_by}")
                
        except Exception as e:
            st.error(f"Error creating plot: {e}")
            print(f"[ERROR] Plot creation failed: {e}")
    
    def render_manual_plot_selector(self):
        """Render manual plot library selector in Tab 2"""
        st.markdown("**📚 Manual Plot Selection**")
        st.caption("Choose from all available plot types")
        
        if st.session_state.current_data is None:
            st.info("📤 Upload a file to start creating plots")
            return
        
        # Get plot library
        from utils.plot_library_manager import PlotLibraryManager
        plot_manager = PlotLibraryManager()
        available_plots = plot_manager.get_available_plots()  # Returns List[str]
        
        # Organize plots by category
        plot_categories = {
            "Basic": ["scatter", "line", "bar", "histogram", "box"],
            "Distribution": ["violin", "box", "histogram"],
            "Categorical": ["bar", "box", "violin"],
        }
        
        # Category selector
        category = st.selectbox(
            "Plot Category",
            options=list(plot_categories.keys()),
            key="manual_category"
        )
        
        # Show plots in selected category
        st.markdown(f"**{category} Plots:**")
        
        # Get plots in category that are available
        category_plots = plot_categories.get(category, [])
        valid_plots = [p for p in category_plots if p in available_plots]
        
        # Display in grid
        cols = st.columns(3)
        for i, plot_type in enumerate(valid_plots):
            with cols[i % 3]:
                # Show plot button
                if st.button(
                    f"{plot_type.replace('_', ' ').title()}",
                    key=f"manual_{plot_type}",
                    use_container_width=True
                ):
                    st.session_state.manual_plot_selected = plot_type
                    st.rerun()
        
        # If plot selected, show configuration options
        if hasattr(st.session_state, 'manual_plot_selected') and st.session_state.manual_plot_selected:
            selected_plot = st.session_state.manual_plot_selected
            st.markdown("---")
            st.markdown(f"### Configure {selected_plot.replace('_', ' ').title()} Plot")
            
            self._render_manual_plot_config(selected_plot)
    
    def _render_manual_plot_config(self, plot_type: str):
        """Render manual plot configuration and create plot"""
        import plotly.express as px
        import plotly.graph_objects as go
        
        df = st.session_state.filtered_data if st.session_state.filtered_data is not None else st.session_state.current_data
        
        if df is None:
            st.warning("No data available")
            return
        
        # Get column lists
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        all_cols = df.columns.tolist()
        
        # Manual configuration
        col1, col2 = st.columns(2)
        
        with col1:
            x_axis = st.selectbox("X-Axis", options=all_cols, key="manual_x")
        
        with col2:
            y_axis = st.selectbox("Y-Axis", options=numeric_cols if numeric_cols else all_cols, key="manual_y") if plot_type != "histogram" else None
        
        col3, col4 = st.columns(2)
        
        with col3:
            color_options = ["None"] + categorical_cols + numeric_cols
            color_by = st.selectbox("Color By", options=color_options, key="manual_color")
            color_by = None if color_by == "None" else color_by
        
        with col4:
            if plot_type == "scatter":
                size_options = ["None"] + numeric_cols
                size_by = st.selectbox("Size By", options=size_options, key="manual_size")
                size_by = None if size_by == "None" else size_by
            else:
                size_by = None
        
        # Create plot button
        if st.button("🎨 Create Plot", use_container_width=True, type="primary"):
            try:
                # Create plot based on selections
                if plot_type == "scatter":
                    fig = px.scatter(df, x=x_axis, y=y_axis, color=color_by, size=size_by,
                                   title=f"{y_axis} vs {x_axis}")
                elif plot_type == "line":
                    fig = px.line(df, x=x_axis, y=y_axis, color=color_by,
                                title=f"{y_axis} over {x_axis}")
                elif plot_type == "bar":
                    fig = px.bar(df, x=x_axis, y=y_axis, color=color_by,
                               title=f"{y_axis} by {x_axis}")
                elif plot_type == "histogram":
                    fig = px.histogram(df, x=x_axis, color=color_by,
                                     title=f"Distribution of {x_axis}")
                elif plot_type == "box":
                    fig = px.box(df, x=x_axis if x_axis in categorical_cols else None, y=y_axis, color=color_by,
                               title=f"Distribution of {y_axis}")
                elif plot_type == "violin":
                    fig = px.violin(df, x=x_axis if x_axis in categorical_cols else None, y=y_axis, color=color_by,
                                  title=f"Violin Plot of {y_axis}")
                else:
                    # Fallback
                    if y_axis:
                        fig = px.scatter(df, x=x_axis, y=y_axis, color=color_by,
                                       title=f"{plot_type.title()} Plot")
                    else:
                        fig = px.histogram(df, x=x_axis, color=color_by,
                                         title=f"{plot_type.title()} Plot")
                
                # Display plot
                st.plotly_chart(fig, use_container_width=True, key=f"manual_plot_{plot_type}")
                st.success(f"✅ {plot_type.title()} plot created!")
                
            except Exception as e:
                st.error(f"Error creating plot: {e}")
                print(f"[ERROR] Manual plot creation failed: {e}")
    
    def render_data_preview_area(self):
        """Render data preview with dynamic filters"""
        st.markdown("### 📊 Data Preview")
        
        if st.session_state.current_data is None:
            st.info("👆 Upload a data file to see preview")
            return
        
        # Show filtered data info
        df = st.session_state.current_data
        st.caption(f"**Shape**: {df.shape[0]} rows × {df.shape[1]} columns")
        
        # Data preview with filters (Sprint 1.3)
        self.render_data_filter()
        
        # Download button
        st.download_button(
            label="📥 Download CSV",
            data=df.to_csv(index=False),
            file_name="filtered_data.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    def render_data_filter(self):
        """Render dynamic data filter"""
        if st.session_state.current_data is not None:
            from utils.dataframe_filter import filter_dataframe
            
            df = st.session_state.current_data
            
            # Apply filters
            filtered_df = filter_dataframe(df, key_suffix="_main")
            
            # Show filtered dataframe
            st.dataframe(filtered_df, use_container_width=True, height=350)
            
            # Show filter update button if data was filtered
            if hasattr(st.session_state, 'data_was_filtered') and st.session_state.data_was_filtered:
                st.info("💡 Data has been filtered. Update AI recommendation in the plot tab.")
    
    def render_data_info_area(self):
        """Render data information and controls area (DEPRECATED - moved to data_preview)"""
        # This method is deprecated in Sprint 1
        # Data preview now in render_data_preview_area()
        pass
    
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
        """Handle dashboard generation request from chatbot - now handled by event bus"""
        # This is now handled by the VisualizationController via events
        pass
    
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

