"""
Main Streamlit Application
Entry point for the SKAI-DASH application with integrated chatbot and visualization
"""

import streamlit as st
import sys
import os
import pandas as pd
from datetime import datetime
from typing import Dict, Any, Optional, List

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
from core.performance_optimizer import PerformanceOptimizer
from utils.config import Config
from utils.context_manager import ContextManager
from utils.plot_library_manager import PlotLibraryManager
from utils.smart_parameter_selector import SmartParameterSelector
from utils.dynamic_plot_renderer import DynamicPlotRenderer
from utils.smart_plot_engine import SmartPlotEngine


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
        
        # Initialize plot library components (JSON-driven)
        self.plot_library_manager = PlotLibraryManager()
        self.param_selector = SmartParameterSelector(self.plot_library_manager)
        self.plot_renderer = DynamicPlotRenderer(self.plot_library_manager)
        self.smart_plot_engine = SmartPlotEngine(self.ai_client, self.param_selector, self.plot_library_manager)
        
        self.chatbot = ChatbotSidebar(self.data_analyzer)
        self.viz_engine = VisualizationEngine()
        self.visualization_controller = VisualizationController(self.ai_client)
        self.dynamic_visualization_controller = DynamicVisualizationController(self.ai_client)
        self.code_generator = DynamicCodeGenerator(self.ai_client)
        self.code_executor = CodeExecutor()
        # Debug panel removed for production (Sprint 4)
        # self.debug_panel = DebugPanel()
        self.plot_recommender = AIPlotRecommender(self.ai_client)
        
        # Initialize context and performance management
        self.context_manager = ContextManager()
        self.performance_optimizer = PerformanceOptimizer()
    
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
                'About': "SKAI-DASH: AI-Powered Visualization Tool for Engineering Data"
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
    
    def get_split_by_columns(self, df: pd.DataFrame) -> List[str]:
        """
        Get columns suitable for Split By (low cardinality categoricals + numeric IDs)
        
        Args:
            df: DataFrame to analyze
        
        Returns:
            List of column names suitable for splitting
        """
        split_columns = []
        
        # Add pandas categorical columns
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        split_columns.extend(categorical_cols)
        
        # Add numeric columns with low cardinality (likely IDs/categories)
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        for col in numeric_cols:
            unique_count = df[col].dropna().nunique()
            # Include if unique count is reasonable for splitting (< 100 values)
            if unique_count <= 100 and unique_count > 1:
                split_columns.append(col)
        
        return split_columns
    
    def render_header(self):
        """Render application header"""
        st.markdown("""
        <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 1rem; margin-bottom: 2rem; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 3rem;">📊 SKAI-DASH</h1>
            <p style="color: white; margin: 0.5rem 0 0 0; font-size: 1.2rem;">
                AI-Powered Visualization Tool for Engineering data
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
        # Check if data is loaded
        if st.session_state.current_data is None:
            self.render_welcome_screen()
            return
        
        # Show header only when data is loaded
        st.markdown("### 📊 Visualization Dashboard")
        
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
            
            try:
                recommendations = self.plot_recommender.get_recommendations(
                    st.session_state.current_data,
                    domain=domain,
                    top_n=3
                )
                
                if recommendations:
                    st.session_state.ai_recommendations = recommendations
                    print(f"[SUCCESS] Generated {len(recommendations)} AI recommendations")
                    for i, rec in enumerate(recommendations, 1):
                        print(f"  {i}. {rec.plot_type}: x={rec.x_axis}, y={rec.y_axis}, color={rec.color_by}")
                else:
                    print(f"[WARNING] No recommendations returned from plot_recommender")
                    st.session_state.ai_recommendations = None
                    
            except Exception as e:
                print(f"[ERROR] Failed to get recommendations: {type(e).__name__}: {e}")
                import traceback
                traceback.print_exc()
                st.session_state.ai_recommendations = None
    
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
                # Size By control (for scatter plots) or Markers (for line plots)
                if recommendation.plot_type == "scatter":
                    size_options = ["None"] + numeric_cols
                    size_by = st.selectbox(
                        "Size By",
                        options=size_options,
                        index=0,
                        key="ai_size"
                    )
                    size_by = None if size_by == "None" else size_by
                    show_markers = False
                elif recommendation.plot_type == "line":
                    # Show markers toggle for line plots
                    show_markers = st.checkbox("Show Data Points", value=False, key="ai_markers")
                    size_by = None
                else:
                    size_by = None
                    show_markers = False
            
            # Add Split By control (universal)
            col5, col6 = st.columns(2)
            
            with col5:
                split_by_columns = self.get_split_by_columns(df)
                split_options = ["None"] + split_by_columns
                split_by = st.selectbox(
                    "🔀 Split By",
                    options=split_options,
                    index=0,
                    key="ai_split",
                    help="Create separate subplots for each unique value"
                )
                split_by = None if split_by == "None" else split_by
            
            with col6:
                st.caption("💡 Separate plots with labels & legend")
        
        # Create plot using Dynamic Plot Renderer
        try:
            plot_type = recommendation.plot_type
            
            # Build parameters for renderer
            params = {
                "x": x_axis,
                "y": y_axis,
                "color": color_by
            }
            
            if plot_type == "scatter" and size_by:
                params["size"] = size_by
            
            if plot_type == "line" and show_markers:
                params["markers"] = True
            
            # Add split_by if selected
            if split_by:
                params["split_by"] = split_by
            
            # Create plot dynamically
            fig, error, figs_list = self.plot_renderer.create_plot(
                plot_type=plot_type,
                df=df,
                params=params
            )
            
            if error:
                st.warning(f"Plot rendering issue: {error}")
            
            # Display plot(s)
            if figs_list:
                # Display separate figures for split_by
                for idx, individual_fig in enumerate(figs_list):
                    st.plotly_chart(individual_fig, use_container_width=True, key=f"ai_plot_{recommendation.plot_type}_split_{idx}")
            elif fig:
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
        
        # Get plot categories from JSON library
        plot_categories_metadata = self.plot_library_manager.get_categories()
        
        # Build category list with icons and sorted by priority
        categories_sorted = sorted(
            plot_categories_metadata.items(),
            key=lambda x: x[1].get("priority", 999)
        )
        
        category_names = [f"{meta['icon']} {cat_name}" for cat_name, meta in categories_sorted]
        
        # Category selector
        selected_category_display = st.selectbox(
            "Plot Category",
            options=category_names,
            key="manual_category"
        )
        
        # Extract actual category name (without icon)
        selected_category = selected_category_display.split(" ", 1)[1]
        
        # Show category description
        category_meta = plot_categories_metadata[selected_category]
        st.caption(category_meta["description"])
        
        # Get plots in selected category
        valid_plots = self.plot_library_manager.get_plots_by_category(selected_category)
        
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
        
        # Check if Smart Plot was used - auto-populate controls
        smart_params = st.session_state.get(f'smart_params_{plot_type}')
        smart_active = st.session_state.get(f'smart_plot_active_{plot_type}', False)
        
        # Determine default indices for selectors
        if smart_active and smart_params:
            # Use Smart Plot selections
            x_default_idx = all_cols.index(smart_params.get('x')) if smart_params.get('x') in all_cols else 0
            y_default_idx = (numeric_cols if numeric_cols else all_cols).index(smart_params.get('y')) if smart_params.get('y') in (numeric_cols if numeric_cols else all_cols) else 0
            
            color_val = smart_params.get('color')
            color_options = ["None"] + categorical_cols + numeric_cols
            color_default_idx = color_options.index(color_val) if color_val and color_val in color_options else 0
        else:
            # Use first available columns
            x_default_idx = 0
            y_default_idx = 0
            color_default_idx = 0
        
        # Manual configuration (auto-populated if Smart Plot was used)
        col1, col2 = st.columns(2)
        
        with col1:
            x_axis = st.selectbox("X-Axis", options=all_cols, index=x_default_idx, key="manual_x")
        
        with col2:
            y_axis = st.selectbox("Y-Axis", options=numeric_cols if numeric_cols else all_cols, index=y_default_idx, key="manual_y") if plot_type != "histogram" else None
        
        col3, col4 = st.columns(2)
        
        with col3:
            color_options = ["None"] + categorical_cols + numeric_cols
            color_by = st.selectbox("Color By", options=color_options, index=color_default_idx, key="manual_color")
            color_by = None if color_by == "None" else color_by
        
        with col4:
            if plot_type == "scatter":
                size_options = ["None"] + numeric_cols
                size_by = st.selectbox("Size By", options=size_options, key="manual_size")
                size_by = None if size_by == "None" else size_by
            elif plot_type == "line":
                # Show markers toggle for line plots
                show_markers = st.checkbox("Show Data Points", value=False, key="manual_markers")
            else:
                size_by = None
                show_markers = False
        
        # Split By control (universal for all plot types)
        col5, col6 = st.columns(2)
        
        with col5:
            split_by_columns = self.get_split_by_columns(df)
            split_options = ["None"] + split_by_columns
            split_by = st.selectbox(
                "🔀 Split By",
                options=split_options,
                index=0,
                key="manual_split",
                help="Create separate subplots for each unique value"
            )
            split_by = None if split_by == "None" else split_by
        
        with col6:
            st.caption("💡 Separate plots with labels & legend")
        
        # Create plot buttons (Create vs Smart Plot)
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            create_plot_clicked = st.button("🎨 Create Plot", use_container_width=True, type="primary", key="create_plot_btn")
        
        with col_btn2:
            smart_plot_clicked = st.button("✨ Apply Smart Filter", use_container_width=True, type="secondary", key="smart_plot_btn",
                                          help="Intelligent filtering and parameter selection based on data analysis")
        
        # Auto-display Smart Plot if active
        if smart_active and not create_plot_clicked and not st.session_state.get(f'smart_plot_displayed_{plot_type}', False):
            try:
                # Use smart filtered data
                display_df = st.session_state.get(f'smart_filtered_df_{plot_type}', df)
                
                # Build params from smart config
                params = {
                    "x": smart_params.get('x'),
                    "y": smart_params.get('y'),
                    "color": smart_params.get('color')
                }
                
                # Create plot
                fig, error, figs_list = self.plot_renderer.create_plot(
                    plot_type=plot_type,
                    df=display_df,
                    params=params
                )
                
                if not error:
                    if figs_list:
                        # Display separate figures for split_by
                        for idx, individual_fig in enumerate(figs_list):
                            st.plotly_chart(individual_fig, use_container_width=True, key=f"smart_plot_display_{plot_type}_split_{idx}")
                    elif fig:
                        st.plotly_chart(fig, use_container_width=True, key=f"smart_plot_display_{plot_type}")
                    
                    # Show Smart Filter info
                    smart_filters = st.session_state.get(f'smart_filters_{plot_type}', [])
                    st.success(f"✨ Smart Filter applied with {len(smart_filters)} intelligent filters!")
                    
                    with st.expander("🔍 Smart Filter Details", expanded=False):
                        st.markdown(f"**Data**: {len(display_df):,} rows (from {len(df):,} original)")
                        
                        if smart_filters:
                            st.markdown("**Applied Filters**:")
                            for i, f in enumerate(smart_filters, 1):
                                if f['type'] == 'range':
                                    st.caption(f"{i}. {f['column']}: [{f.get('min', 0):.2f}, {f.get('max', 0):.2f}]")
                                elif f['type'] == 'multiselect':
                                    st.caption(f"{i}. {f['column']}: {f.get('values', [])}")
                            
                            st.info("👉 See filters in **Data Preview** (right panel) → You can adjust or remove them!")
                        
                        st.caption("💡 Adjust parameters above and click 'Create Plot' to update")
                    
                    # Mark as displayed
                    st.session_state[f'smart_plot_displayed_{plot_type}'] = True
                    
            except Exception as e:
                print(f"[ERROR] Smart plot display error: {e}")
        
        # Handle Create Plot (manual configuration - overrides Smart Plot)
        if create_plot_clicked:
            try:
                # Clear smart plot flag when user manually creates
                st.session_state[f'smart_plot_active_{plot_type}'] = False
                st.session_state[f'smart_plot_displayed_{plot_type}'] = False
                
                # Build parameters for dynamic renderer
                params = {
                    "x": x_axis,
                    "y": y_axis,
                    "color": color_by
                }
                
                if plot_type == "scatter" and size_by:
                    params["size"] = size_by
                
                if plot_type == "line" and show_markers:
                    params["markers"] = True
                
                # Add split_by if selected
                if split_by:
                    params["split_by"] = split_by
                
                # Create plot using Dynamic Plot Renderer
                fig, error, figs_list = self.plot_renderer.create_plot(
                    plot_type=plot_type,
                    df=df,
                    params=params
                )
                
                if error:
                    st.error(f"Error creating plot: {error}")
                    print(f"[ERROR] Manual plot creation failed: {error}")
                else:
                    if figs_list:
                        # Display separate figures for split_by
                        for idx, individual_fig in enumerate(figs_list):
                            st.plotly_chart(individual_fig, use_container_width=True, key=f"manual_plot_{plot_type}_split_{idx}")
                        st.success(f"✅ {plot_type.title()} plots created ({len(figs_list)} separate plots)!")
                    elif fig:
                        # Display single plot
                        st.plotly_chart(fig, use_container_width=True, key=f"manual_plot_{plot_type}")
                        st.success(f"✅ {plot_type.title()} plot created!")
                
            except Exception as e:
                st.error(f"Error creating plot: {e}")
                print(f"[ERROR] Manual plot creation failed: {e}")
        
        # Handle Smart Plot (AI-powered)
        if smart_plot_clicked:
            self._handle_smart_plot(df, plot_type)
    
    def _handle_smart_plot(self, df: pd.DataFrame, plot_type: str):
        """Handle Apply Smart Filter button click - Rule-based intelligent filtering"""
        
        # Check if analysis exists (needed for confounders)
        if not st.session_state.current_analysis:
            st.warning("⚠️ Data analysis not available")
            st.info("Please reload the data file")
            return
        
        try:
            with st.spinner("✨ Creating smart plot configuration..."):
                # Generate smart configuration (rule-based)
                smart_config = self.smart_plot_engine.generate_smart_plot_config(
                    df,
                    plot_type,
                    st.session_state.current_analysis
                )
                
                # Get filtered dataframe
                filtered_df = smart_config['filtered_df']
                
                print(f"[SUCCESS] Smart config generated: {smart_config['filter_count']} filters, {len(filtered_df)} rows")
                
                # AUTO-UPDATE SESSION STATE to reflect smart plot settings
                # This makes it look like the user manually selected everything
                st.session_state[f'smart_plot_active_{plot_type}'] = True  # Mark as smart plot
                st.session_state[f'smart_filters_{plot_type}'] = smart_config['filters']  # Store filters
                st.session_state[f'smart_params_{plot_type}'] = smart_config['plot_params']  # Store params
                st.session_state[f'smart_filtered_df_{plot_type}'] = filtered_df  # Store filtered data
                
                # INTEGRATE WITH VISIBLE DATA PREVIEW FILTERS
                # Enable the "Add filters" checkbox in Data Preview
                st.session_state['filter_checkbox_main'] = True
                
                # Auto-select columns that have Smart Plot filters
                filter_columns = [f['column'] for f in smart_config['filters']]
                st.session_state['filter_cols_main'] = filter_columns
                
                # Set filter values for each column
                for f in smart_config['filters']:
                    col = f['column']
                    if f['type'] == 'multiselect':
                        # Set categorical filter values
                        st.session_state[f"{col}_main_cat"] = f['values']
                    elif f['type'] == 'range':
                        # Set range filter values
                        st.session_state[f"{col}_main_range"] = (f['min'], f['max'])
                
                print(f"[INFO] Updated session state for Smart Plot UI sync")
                print(f"[INFO] Integrated {len(filter_columns)} filters into Data Preview")
                
                # TRIGGER UI REFRESH to show filters and settings
                st.rerun()
                
        except ValueError as e:
            # Smart Filter not available
            st.warning(f"⚠️ Smart Filter unavailable: {str(e)}")
            st.info("💡 Use 'Create Plot' button for manual configuration")
            print(f"[ERROR] Smart Filter failed: {e}")
            
        except Exception as e:
            st.error(f"Unexpected error in Smart Filter: {e}")
            print(f"[ERROR] Smart Filter error: {e}")
            import traceback
            traceback.print_exc()
    
    def render_data_preview_area(self):
        """Render data preview with dynamic filters"""
        # Check if data is loaded first
        if st.session_state.current_data is None:
            return
        
        # Show header only when data is loaded
        st.markdown("### 📊 Data Preview")
        
        # Show filtered data info
        df = st.session_state.current_data
        
        # Check if Smart Plot filters are active
        smart_filters_active = st.session_state.get('filter_checkbox_main', False) and st.session_state.get('filter_cols_main')
        
        if smart_filters_active:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.caption(f"**Shape**: {df.shape[0]} rows × {df.shape[1]} columns")
            with col2:
                if st.button("🗑️ Clear Filters", use_container_width=True, key="clear_smart_filters"):
                    # Clear all Smart Plot filter states
                    st.session_state['filter_checkbox_main'] = False
                    st.session_state['filter_cols_main'] = []
                    # Clear all plot-specific smart plot states
                    for key in list(st.session_state.keys()):
                        if 'smart_plot_active_' in key or 'smart_filters_' in key or 'smart_params_' in key or 'smart_filtered_df_' in key or 'smart_plot_displayed_' in key:
                            del st.session_state[key]
                    st.rerun()
        else:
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
        <div style="text-align: center; padding: 2rem 0;">
            <h1>🎯 SKAI-DASH</h1>
            <p style="font-size: 1.2rem; color: #666;">AI-Powered Data Visualization</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown("""
            ### 🚀 Getting Started
            
            1. **Upload** your CSV or Excel file
            2. **Explore** AI-recommended visualizations
            3. **Apply Smart Filter** for focused insights
            4. **Customize** plots and filters as needed
            
            ---
            
            #### 💡 Quick Tips
            - Multiple Excel sheets? Select from dropdown
            - Try "Apply Smart Filter" for instant insights
            - All filters are adjustable in Data Preview
            
            **Ready?** Upload your data using the sidebar! 👈
            """)
            
            # Show example data option
            st.markdown("")
            if st.button("📚 Load Example Dataset", use_container_width=True):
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
                    dashboard = self.code_generator.generate_dashboard(
                        st.session_state.current_data,
                        st.session_state.current_analysis,
                        user_preferences={}
                    )
                    
                    st.session_state.generated_dashboard = dashboard
                    st.session_state.dashboard_code = dashboard.get('code', '')
                    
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
        """Render simplified session info (removed complex session manager)"""
        # Session manager removed - using Streamlit's built-in session state
        # Advanced features (version control, cloud deployment, performance metrics) removed
        # Focus on core visualization functionality
        pass


def main():
    """Main application entry point"""
    app = SKAIDashApp()
    app.run()


if __name__ == "__main__":
    main()

