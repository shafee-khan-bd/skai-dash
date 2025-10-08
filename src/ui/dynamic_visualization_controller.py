#!/usr/bin/env python3
"""
Dynamic Visualization Controller for SKAI-DASH
Handles dynamic widget generation and plot updates
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any, Optional, List
from datetime import datetime

from core.event_bus import event_bus, EventType, Event
from agents.adaptive_widget_agent import AdaptiveWidgetAgent, WidgetSuggestion
from agents.code_generator import DynamicCodeGenerator
from core.code_executor import CodeExecutor

class DynamicVisualizationController:
    """Enhanced visualization controller with dynamic widget support"""
    
    def __init__(self, ai_client=None):
        self.adaptive_widget_agent = AdaptiveWidgetAgent(ai_client)
        self.code_generator = DynamicCodeGenerator(ai_client)
        self.code_executor = CodeExecutor()
        self.current_visualization = None
        self.current_widgets = []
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
        print(f"🔍 [DEBUG] DynamicVisualizationController.handle_visualization_request called")
        print(f"🔍 [DEBUG] Event data: {event.data}")
        
        try:
            plot_type = event.data.get('plot_type')
            data = event.data.get('data')
            user_request = event.data.get('user_request', f"Create a {plot_type} plot")
            
            print(f"🔍 [DEBUG] Plot type: {plot_type}")
            print(f"🔍 [DEBUG] User request: {user_request}")
            print(f"🔍 [DEBUG] Data type: {type(data)}")
            print(f"🔍 [DEBUG] Data shape: {data.shape if hasattr(data, 'shape') else 'No shape'}")
            
            if data is not None and plot_type:
                print(f"🔍 [DEBUG] Creating dynamic visualization with widgets")
                result = self.create_dynamic_visualization(data, plot_type, user_request)
                print(f"🔍 [DEBUG] Dynamic visualization creation result: {result is not None}")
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
        print(f"🔍 [DEBUG] DynamicVisualizationController.handle_data_uploaded called")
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
    
    def create_dynamic_visualization(self, data: pd.DataFrame, plot_type: str, user_request: str = None, **kwargs):
        """Create a visualization with dynamic widgets"""
        print(f"🔍 [DEBUG] create_dynamic_visualization called with plot_type={plot_type}")
        print(f"🔍 [DEBUG] User request: {user_request}")
        print(f"🔍 [DEBUG] Data columns: {list(data.columns) if hasattr(data, 'columns') else 'No columns'}")
        
        try:
            # Generate widget suggestions based on user request
            user_request = user_request or f"Create a {plot_type} plot"
            widget_suggestions = self.adaptive_widget_agent.generate_widget_suggestions(
                user_request, plot_type, data
            )
            
            print(f"🔍 [DEBUG] Generated {len(widget_suggestions)} widget suggestions")
            
            # Store widget suggestions for rendering
            self.current_widgets = widget_suggestions
            
            # Create initial plot
            fig = self._create_plot_with_widgets(data, plot_type, widget_suggestions, **kwargs)
            
            print(f"🔍 [DEBUG] Figure created: {fig is not None}")
            
            # Store visualization
            visualization = {
                'type': plot_type,
                'figure': fig,
                'data_shape': data.shape,
                'created_at': datetime.now().isoformat(),
                'options': kwargs,
                'widgets': widget_suggestions,
                'user_request': user_request
            }
            
            self.current_visualization = visualization
            self.visualization_history.append(visualization)
            
            # Store in session state so it persists across reruns
            st.session_state.current_visualization = visualization
            st.session_state.current_widgets = widget_suggestions
            
            # Initialize widget values in session state
            for widget in widget_suggestions:
                widget_key = f"widget_{widget.plot_option}"
                if not hasattr(st.session_state, widget_key):
                    setattr(st.session_state, widget_key, widget.default_value)
                print(f"🔍 [DEBUG] Initialized widget {widget_key} = {getattr(st.session_state, widget_key)}")
            
            print(f"🔍 [DEBUG] Dynamic visualization stored successfully")
            print(f"🔍 [DEBUG] Current visualization: {self.current_visualization is not None}")
            print(f"🔍 [DEBUG] Session state visualization: {hasattr(st.session_state, 'current_visualization')}")
            
            # Publish visualization created event
            event_bus.publish_sync(
                EventType.USER_ACTION,
                {
                    'action': 'dynamic_visualization_created',
                    'plot_type': plot_type,
                    'data_shape': data.shape,
                    'widget_count': len(widget_suggestions)
                },
                'dynamic_visualization_controller'
            )
            
            print(f"✅ [SUCCESS] Dynamic visualization created successfully")
            return visualization
            
        except Exception as e:
            print(f"❌ [ERROR] Error creating dynamic visualization: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _create_plot_with_widgets(self, data: pd.DataFrame, plot_type: str, widgets: List[WidgetSuggestion], **kwargs):
        """Create plot with widget-driven parameters"""
        
        # Extract widget values from session state
        plot_options = {}
        
        for widget in widgets:
            widget_key = f"widget_{widget.plot_option}"
            if hasattr(st.session_state, widget_key):
                value = getattr(st.session_state, widget_key)
                if value:  # Only add non-empty values
                    plot_options[widget.plot_option] = value
        
        print(f"🔍 [DEBUG] Plot options from widgets: {plot_options}")
        
        # Create plot based on type
        if plot_type == 'line':
            fig = self._create_line_plot(data, **plot_options)
        elif plot_type == 'scatter':
            fig = self._create_scatter_plot(data, **plot_options)
        elif plot_type == 'bar':
            fig = self._create_bar_plot(data, **plot_options)
        elif plot_type == 'histogram':
            fig = self._create_histogram(data, **plot_options)
        elif plot_type == 'box':
            fig = self._create_box_plot(data, **plot_options)
        else:
            fig = self._create_default_plot(data, plot_type, **plot_options)
        
        return fig
    
    def _create_line_plot(self, data: pd.DataFrame, **kwargs):
        """Create a line plot"""
        # Find numeric columns
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        
        x_col = kwargs.get('x', numeric_cols[0] if numeric_cols else data.columns[0])
        y_col = kwargs.get('y', numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0] if numeric_cols else data.columns[1])
        color_col = kwargs.get('color')
        
        if color_col:
            fig = px.line(data, x=x_col, y=y_col, color=color_col, title=f"{y_col} vs {x_col}")
        else:
            fig = px.line(data, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
        
        return fig
    
    def _create_scatter_plot(self, data: pd.DataFrame, **kwargs):
        """Create a scatter plot"""
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        
        x_col = kwargs.get('x', numeric_cols[0] if numeric_cols else data.columns[0])
        y_col = kwargs.get('y', numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0] if numeric_cols else data.columns[1])
        color_col = kwargs.get('color')
        
        if color_col:
            fig = px.scatter(data, x=x_col, y=y_col, color=color_col, title=f"{y_col} vs {x_col}")
        else:
            fig = px.scatter(data, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
        
        return fig
    
    def _create_bar_plot(self, data: pd.DataFrame, **kwargs):
        """Create a bar plot"""
        categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        
        x_col = kwargs.get('x', categorical_cols[0] if categorical_cols else data.columns[0])
        y_col = kwargs.get('y', numeric_cols[0] if numeric_cols else data.columns[1])
        color_col = kwargs.get('color')
        
        # Group by x column and aggregate y column
        if x_col and y_col:
            grouped_data = data.groupby(x_col)[y_col].mean().reset_index()
            if color_col:
                fig = px.bar(grouped_data, x=x_col, y=y_col, color=color_col, title=f"{y_col} by {x_col}")
            else:
                fig = px.bar(grouped_data, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
        else:
            fig = px.bar(data, title="Bar Plot")
        
        return fig
    
    def _create_histogram(self, data: pd.DataFrame, **kwargs):
        """Create a histogram"""
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        
        col = kwargs.get('x', numeric_cols[0] if numeric_cols else data.columns[0])
        color_col = kwargs.get('color')
        
        if color_col:
            fig = px.histogram(data, x=col, color=color_col, title=f"Distribution of {col}")
        else:
            fig = px.histogram(data, x=col, title=f"Distribution of {col}")
        
        return fig
    
    def _create_box_plot(self, data: pd.DataFrame, **kwargs):
        """Create a box plot"""
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
        
        y_col = kwargs.get('y', numeric_cols[0] if numeric_cols else data.columns[0])
        x_col = kwargs.get('x')
        color_col = kwargs.get('color')
        
        if x_col and color_col:
            fig = px.box(data, x=x_col, y=y_col, color=color_col, title=f"Box Plot of {y_col}")
        elif x_col:
            fig = px.box(data, x=x_col, y=y_col, title=f"Box Plot of {y_col}")
        elif color_col:
            fig = px.box(data, y=y_col, color=color_col, title=f"Box Plot of {y_col}")
        else:
            fig = px.box(data, y=y_col, title=f"Box Plot of {y_col}")
        
        return fig
    
    def _create_default_plot(self, data: pd.DataFrame, plot_type: str, **kwargs):
        """Create a default plot with intelligent column selection"""
        # Get numeric and categorical columns
        numeric_cols = data.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Select appropriate columns based on plot type
        x_col = None
        y_col = None
        color_col = None
        
        if len(numeric_cols) >= 2:
            # Use first two numeric columns
            x_col = numeric_cols[0]
            y_col = numeric_cols[1]
            if len(categorical_cols) > 0:
                color_col = categorical_cols[0]
        elif len(numeric_cols) == 1:
            # Use index as x, single numeric as y
            x_col = data.index.name if data.index.name else "Index"
            y_col = numeric_cols[0]
            if len(categorical_cols) > 0:
                color_col = categorical_cols[0]
        else:
            # No numeric columns, create a simple count plot
            if len(categorical_cols) > 0:
                x_col = categorical_cols[0]
                y_col = "count"
        
        # Create plot based on type
        try:
            if plot_type in ['scatter', 'scatterplot']:
                if x_col and y_col and x_col in data.columns and y_col in data.columns:
                    fig = px.scatter(data, x=x_col, y=y_col, color=color_col if color_col else None,
                                   title=f"Scatter: {y_col} vs {x_col}")
                else:
                    # Fallback: create empty plot with message
                    fig = go.Figure()
                    fig.add_annotation(text="Please select columns for x and y axes using the controls",
                                     xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
            
            elif plot_type in ['line', 'lineplot']:
                if x_col and y_col and x_col in data.columns and y_col in data.columns:
                    fig = px.line(data, x=x_col, y=y_col, color=color_col if color_col else None,
                                title=f"Line: {y_col} vs {x_col}")
                else:
                    fig = go.Figure()
                    fig.add_annotation(text="Please select columns for x and y axes",
                                     xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
            
            elif plot_type in ['bar', 'barplot']:
                if x_col and y_col:
                    if x_col in data.columns and y_col in data.columns:
                        fig = px.bar(data, x=x_col, y=y_col, color=color_col if color_col else None,
                                   title=f"Bar: {y_col} by {x_col}")
                    elif y_col == "count" and x_col in data.columns:
                        # Count plot
                        counts = data[x_col].value_counts().reset_index()
                        counts.columns = [x_col, 'count']
                        fig = px.bar(counts, x=x_col, y='count', title=f"Count of {x_col}")
                    else:
                        fig = go.Figure()
                        fig.add_annotation(text="Please select columns for the bar chart",
                                         xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
                else:
                    fig = go.Figure()
                    fig.add_annotation(text="Please select columns for the bar chart",
                                     xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
            
            elif plot_type in ['histogram', 'hist']:
                if len(numeric_cols) > 0:
                    fig = px.histogram(data, x=numeric_cols[0], title=f"Histogram of {numeric_cols[0]}")
                else:
                    fig = go.Figure()
                    fig.add_annotation(text="No numeric columns found for histogram",
                                     xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
            
            elif plot_type in ['box', 'boxplot']:
                if len(numeric_cols) > 0:
                    fig = px.box(data, y=numeric_cols[0], x=categorical_cols[0] if categorical_cols else None,
                               title=f"Box Plot of {numeric_cols[0]}")
                else:
                    fig = go.Figure()
                    fig.add_annotation(text="No numeric columns found for box plot",
                                     xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
            
            else:
                # Default to scatter plot
                if len(numeric_cols) >= 2:
                    fig = px.scatter(data, x=numeric_cols[0], y=numeric_cols[1], 
                                   color=color_col if color_col else None,
                                   title=f"{plot_type.title()}: {numeric_cols[1]} vs {numeric_cols[0]}")
                else:
                    fig = go.Figure()
                    fig.add_annotation(text=f"Cannot create {plot_type} plot. Please use the controls to select columns.",
                                     xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
            
            return fig
            
        except Exception as e:
            print(f"❌ [ERROR] Error creating {plot_type} plot: {e}")
            # Return empty figure with error message
            fig = go.Figure()
            fig.add_annotation(text=f"Error creating plot. Please select appropriate columns using the controls.",
                             xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
            return fig
    
    def render_visualization_with_widgets(self):
        """Render the current visualization with dynamic widgets"""
        print(f"🔍 [DEBUG] render_visualization_with_widgets called")
        
        # Check both instance and session state
        visualization = self.current_visualization or getattr(st.session_state, 'current_visualization', None)
        widgets = self.current_widgets or getattr(st.session_state, 'current_widgets', [])
        
        print(f"🔍 [DEBUG] Visualization exists: {visualization is not None}")
        print(f"🔍 [DEBUG] Widgets count: {len(widgets)}")
        print(f"🔍 [DEBUG] Widget details: {[f'{w.plot_option}: {w.label}' for w in widgets] if widgets else 'No widgets'}")
        
        if visualization:
            if widgets:
                print(f"🔍 [DEBUG] Rendering visualization with {len(widgets)} widgets")
                
                # Render widgets in the main area (not sidebar to avoid conflicts)
                st.markdown("### 🎛️ Plot Controls")
                
                # Group widgets by category
                widget_groups = {}
                for widget in widgets:
                    category = self._get_widget_category(widget.plot_option)
                    if category not in widget_groups:
                        widget_groups[category] = []
                    widget_groups[category].append(widget)
                
                # Render widget groups in columns
                for category, group_widgets in widget_groups.items():
                    if category:
                        st.markdown(f"#### {category}")
                    
                    # Render widgets in columns
                    cols = st.columns(min(len(group_widgets), 3))
                    for i, widget in enumerate(group_widgets):
                        with cols[i % 3]:
                            self._render_single_widget(widget)
                
                # Add separator
                st.markdown("---")
                
                # Render the plot (will update based on widget values)
                self._render_updated_plot(visualization)
            else:
                print(f"🔍 [DEBUG] Rendering visualization without widgets")
                # Render basic visualization
                fig = visualization['figure']
                st.plotly_chart(fig, use_container_width=True)
                
                # Show visualization info
                with st.expander("📊 Visualization Details"):
                    st.write(f"**Type:** {visualization['type']}")
                    st.write(f"**Data Shape:** {visualization['data_shape']}")
                    st.write(f"**Created:** {visualization['created_at']}")
        else:
            print(f"🔍 [DEBUG] No visualization to render")
            st.info("No visualization available. Upload data and request a visualization.")
    
    def _render_single_widget(self, widget: WidgetSuggestion):
        """Render a single widget"""
        widget_key = f"widget_{widget.plot_option}"
        
        try:
            if widget.widget_type == "selectbox":
                current_value = getattr(st.session_state, widget_key, widget.default_value)
                options = widget.options
                index = options.index(current_value) if current_value in options else 0
                
                new_value = st.selectbox(
                    widget.label,
                    options=options,
                    index=index,
                    help=widget.description,
                    key=widget_key
                )
                
            elif widget.widget_type == "multiselect":
                current_value = getattr(st.session_state, widget_key, widget.options[:3] if len(widget.options) > 3 else widget.options)
                
                new_value = st.multiselect(
                    widget.label,
                    options=widget.options,
                    default=current_value,
                    help=widget.description,
                    key=widget_key
                )
                
            elif widget.widget_type == "slider":
                if len(widget.options) == 2:
                    new_value = st.slider(
                        widget.label,
                        min_value=widget.options[0],
                        max_value=widget.options[1],
                        value=getattr(st.session_state, widget_key, (widget.options[0], widget.options[1])),
                        help=widget.description,
                        key=widget_key
                    )
                else:
                    new_value = st.slider(
                        widget.label,
                        min_value=0.0,
                        max_value=1.0,
                        value=getattr(st.session_state, widget_key, 1.0),
                        help=widget.description,
                        key=widget_key
                    )
            else:
                st.write(f"Unsupported widget type: {widget.widget_type}")
                return
            
            # Check if value changed and update plot
            if new_value != getattr(st.session_state, widget_key, None):
                setattr(st.session_state, widget_key, new_value)
                print(f"🔍 [DEBUG] Widget {widget.plot_option} changed to: {new_value}")
                # Trigger plot update
                self._update_plot_from_widgets()
                
        except Exception as e:
            print(f"❌ [ERROR] Error rendering widget {widget.plot_option}: {e}")
    
    def _get_widget_category(self, plot_option: str) -> str:
        """Get widget category from plot option"""
        if plot_option in ['x', 'y']:
            return "Axis Controls"
        elif plot_option in ['color', 'color_discrete_sequence']:
            return "Color Controls"
        elif plot_option in ['opacity', 'size']:
            return "Style Controls"
        elif plot_option in ['facet_col', 'facet_row']:
            return "Facet Controls"
        else:
            return "Other Controls"
    
    def _render_updated_plot(self, visualization):
        """Render the plot with current widget values"""
        try:
            # Recreate the plot with current widget values
            data = st.session_state.current_data
            plot_type = visualization['type']
            widgets = getattr(st.session_state, 'current_widgets', [])
            
            # Extract current widget values
            plot_options = {}
            for widget in widgets:
                widget_key = f"widget_{widget.plot_option}"
                if hasattr(st.session_state, widget_key):
                    value = getattr(st.session_state, widget_key)
                    if value:  # Only add non-empty values
                        plot_options[widget.plot_option] = value
            
            print(f"🔍 [DEBUG] Recreating plot with options: {plot_options}")
            
            # Create updated plot
            fig = self._create_plot_with_widgets(data, plot_type, widgets, **plot_options)
            
            # Render the plot
            st.plotly_chart(fig, use_container_width=True)
            print(f"✅ [SUCCESS] Updated plot rendered successfully")
            
            # Show visualization info
            with st.expander("📊 Visualization Details"):
                st.write(f"**Type:** {visualization['type']}")
                st.write(f"**Data Shape:** {visualization['data_shape']}")
                st.write(f"**Created:** {visualization['created_at']}")
                st.write(f"**Widgets:** {len(widgets)} controls")
                
                if hasattr(st.session_state, 'current_widgets'):
                    st.write("**Active Controls:**")
                    for widget in st.session_state.current_widgets:
                        widget_key = f"widget_{widget.plot_option}"
                        if hasattr(st.session_state, widget_key):
                            value = getattr(st.session_state, widget_key)
                            st.write(f"- {widget.label}: {value}")
            
        except Exception as e:
            print(f"❌ [ERROR] Error rendering updated plot: {e}")
            st.error(f"Error updating plot: {e}")
    
    def _update_plot_from_widgets(self):
        """Update the plot when widgets change"""
        # This will be handled by the rerun triggered by widget changes
        pass
    
    def update_visualization_suggestions(self, analysis: Dict[str, Any]):
        """Update visualization suggestions based on analysis"""
        try:
            suggestions = analysis.get('data_classification', {}).get('visualization_suggestions', [])
            st.session_state.visualization_suggestions = suggestions
        except Exception as e:
            print(f"Error updating visualization suggestions: {e}")
    
    def clear_visualizations(self):
        """Clear current visualizations"""
        print(f"🔍 [DEBUG] Clearing dynamic visualizations")
        self.current_visualization = None
        self.current_widgets = []
        if hasattr(st.session_state, 'current_visualization'):
            st.session_state.current_visualization = None
        if hasattr(st.session_state, 'current_widgets'):
            st.session_state.current_widgets = None
        if hasattr(st.session_state, 'generated_dashboard'):
            st.session_state.generated_dashboard = None
        if hasattr(st.session_state, 'dashboard_code'):
            st.session_state.dashboard_code = None
    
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
                'dynamic_visualization_controller'
            )
            
            return dashboard
            
        except Exception as e:
            print(f"Error creating dashboard: {e}")
            return None
    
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
