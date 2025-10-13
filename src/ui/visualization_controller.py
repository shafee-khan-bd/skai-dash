#!/usr/bin/env python3
"""
Visualization Controller for SKAI-DASH
Decoupled visualization management system
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any, Optional, List
from datetime import datetime

from core.event_bus import event_bus, EventType, Event
from agents.code_generator import DynamicCodeGenerator
from core.code_executor import CodeExecutor

class VisualizationController:
    """Decoupled visualization controller"""
    
    def __init__(self, ai_client=None):
        self.code_generator = DynamicCodeGenerator(ai_client)
        self.code_executor = CodeExecutor()
        self.current_visualization = None
        self.visualization_history = []
        
        # Subscribe to events
        event_bus.subscribe(EventType.VISUALIZATION_REQUESTED, self.handle_visualization_request)
        event_bus.subscribe(EventType.DASHBOARD_REQUESTED, self.handle_dashboard_request)
        event_bus.subscribe(EventType.DATA_UPLOADED, self.handle_data_uploaded)
        event_bus.subscribe(EventType.ANALYSIS_COMPLETED, self.handle_analysis_completed)
        
        # Track last filename to detect new file uploads
        self.last_filename = None
    
    def handle_visualization_request(self, event: Event):
        """Handle visualization request from chatbot"""
        print(f"🔍 [DEBUG] VisualizationController.handle_visualization_request called")
        print(f"🔍 [DEBUG] Event data: {event.data}")
        
        try:
            plot_type = event.data.get('plot_type')
            data = event.data.get('data')
            
            print(f"🔍 [DEBUG] Plot type: {plot_type}")
            print(f"🔍 [DEBUG] Data type: {type(data)}")
            print(f"🔍 [DEBUG] Data shape: {data.shape if hasattr(data, 'shape') else 'No shape'}")
            
            if data is not None and plot_type:
                print(f"🔍 [DEBUG] Creating visualization with plot_type={plot_type}")
                result = self.create_visualization(data, plot_type)
                print(f"🔍 [DEBUG] Visualization creation result: {result is not None}")
            else:
                print(f"🔍 [DEBUG] Missing data or plot_type - data: {data is not None}, plot_type: {plot_type}")
        except Exception as e:
            print(f"❌ [ERROR] Error handling visualization request: {e}")
            import traceback
            traceback.print_exc()
    
    def handle_dashboard_request(self, event: Event):
        """Handle dashboard request from chatbot"""
        try:
            data = event.data.get('data')
            analysis = event.data.get('analysis')
            
            if data is not None:
                self.create_dashboard(data, analysis)
        except Exception as e:
            print(f"Error handling dashboard request: {e}")
    
    def handle_data_uploaded(self, event: Event):
        """Handle data upload event"""
        print(f"🔍 [DEBUG] VisualizationController.handle_data_uploaded called")
        try:
            data = event.data.get('data')
            filename = event.data.get('filename')
            
            print(f"🔍 [DEBUG] Storing data in session state")
            # Store current data
            st.session_state.current_data = data
            st.session_state.current_filename = filename
            
            # Only clear visualizations if this is a new file
            if filename != self.last_filename:
                print(f"🔍 [DEBUG] New file detected: {filename} (was: {self.last_filename})")
                self.clear_visualizations()
                self.last_filename = filename
            else:
                print(f"🔍 [DEBUG] Same file, keeping existing visualizations")
            
        except Exception as e:
            print(f"❌ [ERROR] Error handling data upload: {e}")
            import traceback
            traceback.print_exc()
    
    def handle_analysis_completed(self, event: Event):
        """Handle analysis completion event"""
        try:
            analysis = event.data.get('analysis')
            st.session_state.current_analysis = analysis
            
            # Update visualization suggestions
            self.update_visualization_suggestions(analysis)
            
        except Exception as e:
            print(f"Error handling analysis completion: {e}")
    
    def create_visualization(self, data: pd.DataFrame, plot_type: str, **kwargs):
        """Create a visualization"""
        print(f"🔍 [DEBUG] create_visualization called with plot_type={plot_type}")
        print(f"🔍 [DEBUG] Data columns: {list(data.columns) if hasattr(data, 'columns') else 'No columns'}")
        print(f"🔍 [DEBUG] Data dtypes: {data.dtypes.to_dict() if hasattr(data, 'dtypes') else 'No dtypes'}")
        
        try:
            # Generate plot based on type
            print(f"🔍 [DEBUG] Creating {plot_type} plot...")
            if plot_type == 'line':
                fig = self._create_line_plot(data, **kwargs)
            elif plot_type == 'scatter':
                fig = self._create_scatter_plot(data, **kwargs)
            elif plot_type == 'bar':
                fig = self._create_bar_plot(data, **kwargs)
            elif plot_type == 'histogram':
                fig = self._create_histogram(data, **kwargs)
            elif plot_type == 'box':
                fig = self._create_box_plot(data, **kwargs)
            else:
                print(f"🔍 [DEBUG] Using default plot for unknown type: {plot_type}")
                fig = self._create_default_plot(data, plot_type, **kwargs)
            
            print(f"🔍 [DEBUG] Figure created: {fig is not None}")
            
            # Store visualization
            visualization = {
                'type': plot_type,
                'figure': fig,
                'data_shape': data.shape,
                'created_at': datetime.now().isoformat(),
                'options': kwargs
            }
            
            self.current_visualization = visualization
            self.visualization_history.append(visualization)
            
            # Store in session state so it persists across reruns
            st.session_state.current_visualization = visualization
            
            print(f"🔍 [DEBUG] Visualization stored successfully")
            print(f"🔍 [DEBUG] Current visualization: {self.current_visualization is not None}")
            print(f"🔍 [DEBUG] Session state visualization: {hasattr(st.session_state, 'current_visualization')}")
            
            # Publish visualization created event
            event_bus.publish_sync(
                EventType.USER_ACTION,
                {
                    'action': 'visualization_created',
                    'plot_type': plot_type,
                    'data_shape': data.shape
                },
                'visualization_controller'
            )
            
            print(f"✅ [SUCCESS] Visualization created successfully")
            return visualization
            
        except Exception as e:
            print(f"❌ [ERROR] Error creating visualization: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def create_dashboard(self, data: pd.DataFrame, analysis: Dict[str, Any] = None):
        """Create a dashboard"""
        try:
            # Generate dashboard code
            dashboard_code = self.code_generator.generate_dashboard(
                data, 
                analysis or {}, 
                {}
            )
            
            # Store dashboard
            dashboard = {
                'code': dashboard_code,
                'data_shape': data.shape,
                'analysis': analysis,
                'created_at': datetime.now().isoformat()
            }
            
            st.session_state.generated_dashboard = dashboard
            st.session_state.dashboard_code = dashboard_code
            
            # Publish dashboard created event
            event_bus.publish_sync(
                EventType.CODE_GENERATED,
                {
                    'code_type': 'dashboard',
                    'data_shape': data.shape,
                    'code_length': len(dashboard_code)
                },
                'visualization_controller'
            )
            
            return dashboard
            
        except Exception as e:
            print(f"Error creating dashboard: {e}")
            return None
    
    def _create_line_plot(self, data: pd.DataFrame, **kwargs):
        """Create a line plot"""
        # Find numeric columns
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        
        if len(numeric_cols) >= 2:
            x_col = numeric_cols[0]
            y_col = numeric_cols[1]
            
            fig = px.line(data, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
        else:
            # Fallback to first column as x-axis
            fig = px.line(data, title="Line Plot")
        
        return fig
    
    def _create_scatter_plot(self, data: pd.DataFrame, **kwargs):
        """Create a scatter plot"""
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        
        if len(numeric_cols) >= 2:
            x_col = numeric_cols[0]
            y_col = numeric_cols[1]
            
            fig = px.scatter(data, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
        else:
            fig = px.scatter(data, title="Scatter Plot")
        
        return fig
    
    def _create_bar_plot(self, data: pd.DataFrame, **kwargs):
        """Create a bar plot"""
        # Find categorical column
        categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        
        if categorical_cols and numeric_cols:
            cat_col = categorical_cols[0]
            num_col = numeric_cols[0]
            
            # Group by categorical column and sum numeric column
            grouped_data = data.groupby(cat_col)[num_col].sum().reset_index()
            fig = px.bar(grouped_data, x=cat_col, y=num_col, title=f"{num_col} by {cat_col}")
        else:
            fig = px.bar(data, title="Bar Plot")
        
        return fig
    
    def _create_histogram(self, data: pd.DataFrame, **kwargs):
        """Create a histogram"""
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        
        if numeric_cols:
            col = numeric_cols[0]
            fig = px.histogram(data, x=col, title=f"Distribution of {col}")
        else:
            fig = px.histogram(data, title="Histogram")
        
        return fig
    
    def _create_box_plot(self, data: pd.DataFrame, **kwargs):
        """Create a box plot"""
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        
        if numeric_cols:
            col = numeric_cols[0]
            fig = px.box(data, y=col, title=f"Box Plot of {col}")
        else:
            fig = px.box(data, title="Box Plot")
        
        return fig
    
    def _create_default_plot(self, data: pd.DataFrame, plot_type: str, **kwargs):
        """Create a default plot"""
        fig = px.scatter(data, title=f"{plot_type.title()} Plot")
        return fig
    
    def update_visualization_suggestions(self, analysis: Dict[str, Any]):
        """Update visualization suggestions based on analysis"""
        try:
            suggestions = analysis.get('data_classification', {}).get('visualization_suggestions', [])
            st.session_state.visualization_suggestions = suggestions
        except Exception as e:
            print(f"Error updating visualization suggestions: {e}")
    
    def clear_visualizations(self):
        """Clear current visualizations"""
        print(f"🔍 [DEBUG] Clearing visualizations")
        self.current_visualization = None
        if hasattr(st.session_state, 'current_visualization'):
            st.session_state.current_visualization = None
        if hasattr(st.session_state, 'generated_dashboard'):
            st.session_state.generated_dashboard = None
        if hasattr(st.session_state, 'dashboard_code'):
            st.session_state.dashboard_code = None
    
    def render_visualization(self):
        """Render the current visualization"""
        print(f"🔍 [DEBUG] render_visualization called")
        print(f"🔍 [DEBUG] Instance visualization exists: {self.current_visualization is not None}")
        print(f"🔍 [DEBUG] Session visualization exists: {hasattr(st.session_state, 'current_visualization') and st.session_state.current_visualization is not None}")
        
        # Check both instance and session state
        visualization = self.current_visualization or getattr(st.session_state, 'current_visualization', None)
        
        if visualization:
            print(f"🔍 [DEBUG] Rendering visualization of type: {visualization['type']}")
            fig = visualization['figure']
            
            try:
                st.plotly_chart(fig, use_container_width=True)
                print(f"✅ [SUCCESS] Plotly chart rendered successfully")
            except Exception as e:
                print(f"❌ [ERROR] Failed to render plotly chart: {e}")
                st.error(f"Failed to render visualization: {e}")
                import traceback
                traceback.print_exc()
            
            # Show visualization info
            with st.expander("📊 Visualization Details"):
                st.write(f"**Type:** {visualization['type']}")
                st.write(f"**Data Shape:** {visualization['data_shape']}")
                st.write(f"**Created:** {visualization['created_at']}")
        else:
            print(f"🔍 [DEBUG] No visualization to render")
            st.info("No visualization available. Upload data and request a visualization.")
    
    def render_dashboard(self):
        """Render the generated dashboard"""
        if hasattr(st.session_state, 'generated_dashboard') and st.session_state.generated_dashboard:
            dashboard = st.session_state.generated_dashboard
            
            # Show dashboard info
            st.markdown("### 🎨 Generated Dashboard")
            
            # Execute dashboard code
            try:
                exec(dashboard['code'], {
                    'st': st,
                    'pd': pd,
                    'px': px,
                    'go': go,
                    'data': st.session_state.current_data,
                    'analysis': dashboard.get('analysis', {})
                })
            except Exception as e:
                st.error(f"Error executing dashboard: {e}")
                with st.expander("View Dashboard Code"):
                    st.code(dashboard['code'], language='python')
        else:
            st.info("No dashboard available. Generate a dashboard from the chatbot or sidebar.")
    
    def get_visualization_history(self) -> List[Dict[str, Any]]:
        """Get visualization history"""
        return self.visualization_history
    
    def export_visualization(self, format: str = 'png') -> str:
        """Export current visualization"""
        if self.current_visualization:
            fig = self.current_visualization['figure']
            filename = f"visualization_{self.current_visualization['type']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format}"
            
            if format == 'png':
                fig.write_image(filename)
            elif format == 'html':
                fig.write_html(filename)
            elif format == 'json':
                fig.write_json(filename)
            
            return filename
        return None
