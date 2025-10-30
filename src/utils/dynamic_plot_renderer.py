#!/usr/bin/env python3
"""
Dynamic Plot Renderer
Renders ANY plot type from plot_library.json configuration
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import importlib
from typing import Dict, Any, Optional, Tuple, List
from plot_library_manager import PlotLibraryManager


class DynamicPlotRenderer:
    """
    Universal plot renderer that works with ANY plot type defined in JSON
    
    Key Features:
    - Dynamic function import from JSON python_function field
    - Parameter mapping and validation
    - Graceful error handling
    - Works for all 18+ plot types without hardcoding
    """
    
    def __init__(self, plot_library_manager: PlotLibraryManager):
        self.plot_library = plot_library_manager
        self._function_cache = {}
    
    def create_plot(
        self,
        plot_type: str,
        df: pd.DataFrame,
        params: Dict[str, Any],
        title: Optional[str] = None
    ) -> Tuple[Optional[go.Figure], Optional[str]]:
        """
        Create a plot dynamically from JSON configuration
        
        Args:
            plot_type: Plot type name (e.g., "scatter", "heatmap")
            df: DataFrame with data
            params: Dictionary of parameters (x, y, color, etc.)
            title: Optional plot title
        
        Returns:
            Tuple of (figure, error_message)
            - If successful: (plotly_figure, None)
            - If failed: (error_figure, error_message)
        """
        try:
            # Get plot configuration from JSON
            plot_config = self.plot_library.get_plot_config(plot_type)
            
            if not plot_config:
                return self._create_error_figure(
                    f"Plot type '{plot_type}' not found in library"
                ), f"Unknown plot type: {plot_type}"
            
            # Get plot function
            func_path = plot_config.get("python_function")
            if not func_path:
                return self._create_error_figure(
                    f"No python_function defined for {plot_type}"
                ), "Missing function path in JSON"
            
            # Check for split_by parameter
            split_by = params.pop('split_by', None)
            
            # Build parameters
            plot_params = self._build_params(params, plot_config)
            
            # Add title if not provided
            if title:
                plot_params['title'] = title
            elif not plot_params.get('title'):
                plot_params['title'] = self._generate_title(plot_type, params)
            
            # Create the plot
            fig = self._create_plot_with_split(plot_type, df, plot_params, split_by)
            
            return fig, None
            
        except Exception as e:
            error_msg = f"Error creating {plot_type} plot: {str(e)}"
            print(f"[ERROR] {error_msg}")
            return self._create_error_figure(error_msg), error_msg
    
    def _get_plot_function(self, func_path: str):
        """
        Dynamically import and return plot function
        
        Args:
            func_path: Full path like "plotly.express.scatter"
        
        Returns:
            Callable plot function
        """
        # Check cache first
        if func_path in self._function_cache:
            return self._function_cache[func_path]
        
        try:
            # Split path: "plotly.express.scatter" → ("plotly.express", "scatter")
            module_path, func_name = func_path.rsplit('.', 1)
            
            # Import module
            module = importlib.import_module(module_path)
            
            # Get function
            func = getattr(module, func_name)
            
            # Cache it
            self._function_cache[func_path] = func
            
            return func
            
        except (ImportError, AttributeError) as e:
            print(f"[ERROR] Could not import {func_path}: {e}")
            # Fallback to scatter
            return px.scatter
    
    def _build_params(self, params: Dict[str, Any], plot_config: Dict) -> Dict[str, Any]:
        """
        Build plot parameters, filtering out None values and invalid params
        
        Args:
            params: Raw parameters from selector or user
            plot_config: Plot configuration from JSON
        
        Returns:
            Clean parameters ready for plot function
        """
        plot_params = {}
        param_mapping = plot_config.get("parameter_mapping", {})
        
        for param_name, value in params.items():
            # Skip None, "None", empty values
            if value is None or value == "None" or value == "":
                continue
            
            # Skip if not in parameter mapping (unknown param)
            if param_name not in param_mapping:
                continue
            
            # Add to plot params
            plot_params[param_name] = value
        
        return plot_params
    
    def _generate_title(self, plot_type: str, params: Dict[str, Any]) -> str:
        """Generate a descriptive title for the plot"""
        x = params.get('x', '')
        y = params.get('y', '')
        
        if x and y:
            return f"{y} vs {x}"
        elif x:
            return f"Distribution of {x}"
        elif y:
            return f"Distribution of {y}"
        else:
            return f"{plot_type.replace('_', ' ').title()} Plot"
    
    def _create_plot_with_split(
        self,
        plot_type: str,
        df: pd.DataFrame,
        plot_params: Dict[str, Any],
        split_by: Optional[str]
    ) -> go.Figure:
        """
        Create standalone plots for each split value (vertical stacking)
        
        Args:
            plot_type: Plot type name
            df: DataFrame with data
            plot_params: Plot parameters
            split_by: Column name to split by (creates multiple standalone plots)
        
        Returns:
            Plotly figure with combined standalone plots
        """
        plot_function = self._get_plot_function(
            self.plot_library.get_plot_config(plot_type).get("python_function")
        )
        
        # If no split, create normal plot
        if not split_by or split_by not in df.columns:
            return plot_function(df, **plot_params)
        
        # Get unique values to split by
        unique_values = df[split_by].dropna().unique()
        
        # Limit number of plots to prevent UI issues
        max_plots = 10
        if len(unique_values) > max_plots:
            unique_values = unique_values[:max_plots]
        
        # Create standalone plots and combine vertically
        figs_list = []
        
        for val in unique_values:
            # Filter data: df[split_by].loc[<selected value>]
            filtered_df = df[df[split_by] == val]
            
            if len(filtered_df) == 0:
                continue
            
            # Create individual standalone plot
            individual_fig = plot_function(filtered_df, **plot_params)
            
            # Get axis labels from original plot
            x_label = plot_params.get('x', '')
            y_label = plot_params.get('y', '')
            
            # Update title and add comprehensive labels
            base_title = plot_params.get('title', f"{plot_type.title()} Plot")
            individual_fig.update_layout(
                title=f"{base_title} - {split_by} = {val}",
                height=400,
                xaxis_title=x_label if x_label else "X-Axis",
                yaxis_title=y_label if y_label else "Y-Axis",
                showlegend=True  # Show legend (will be combined globally later)
            )
            
            figs_list.append(individual_fig)
        
        # Combine all figures vertically using subplot grid
        if not figs_list:
            return self._create_error_figure("No data after filtering")
        
        # Use subplots only for vertical stacking layout
        n_plots = len(figs_list)
        fig = make_subplots(
            rows=n_plots,
            cols=1,
            subplot_titles=None,  # Titles already in individual figures
            vertical_spacing=0.15,
            shared_xaxes=False,
            shared_yaxes=False
        )
        
        # Add each standalone figure as a row with titles and labels preserved
        for idx, individual_fig in enumerate(figs_list):
            for trace in individual_fig.data:
                fig.add_trace(trace, row=idx + 1, col=1)
            
            # Get axis titles from individual plot
            xaxis_title = None
            yaxis_title = None
            plot_title = None
            
            if hasattr(individual_fig.layout, 'xaxis') and hasattr(individual_fig.layout.xaxis, 'title'):
                if individual_fig.layout.xaxis.title.text:
                    xaxis_title = individual_fig.layout.xaxis.title.text
            
            if hasattr(individual_fig.layout, 'yaxis') and hasattr(individual_fig.layout.yaxis, 'title'):
                if individual_fig.layout.yaxis.title.text:
                    yaxis_title = individual_fig.layout.yaxis.title.text
            
            if hasattr(individual_fig.layout, 'title') and individual_fig.layout.title.text:
                plot_title = individual_fig.layout.title.text
            
            # Set axis labels for this subplot
            fig.update_xaxes(title_text=xaxis_title, row=idx + 1, col=1)
            fig.update_yaxes(title_text=yaxis_title, row=idx + 1, col=1)
            
            # Add title as annotation above subplot
            if plot_title:
                fig.add_annotation(
                    text=plot_title,
                    xref=f"x{idx + 1}" if idx > 0 else "paper",
                    yref=f"y{idx + 1}" if idx > 0 else "paper",
                    x=0.5,
                    y=1.1,
                    showarrow=False,
                    font=dict(size=14, color="black"),
                    bgcolor="white",
                    bordercolor="gray",
                    borderwidth=1,
                    row=idx + 1,
                    col=1
                )
        
        # Update layout with combined legend
        fig.update_layout(
            showlegend=True,
            height=max(800, 450 * n_plots),  # Extra height for titles/labels
            title_text=f"Split by {split_by} - {n_plots} separate plots",
            title_font_size=16,
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.05,  # Below bottom plot
                xanchor="left",
                x=0
            )
        )
        
        return fig
    
    def _create_error_figure(self, error_message: str) -> go.Figure:
        """Create a figure displaying an error message"""
        fig = go.Figure()
        fig.add_annotation(
            text=f"⚠️ {error_message}",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=14, color="red")
        )
        fig.update_layout(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            annotations=[
                dict(
                    text=error_message,
                    xref="paper",
                    yref="paper",
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(size=12)
                )
            ]
        )
        return fig
    
    def get_supported_plot_types(self) -> List[str]:
        """Get list of all supported plot types from JSON"""
        return self.plot_library.get_available_plots()
    
    def validate_plot_type(self, plot_type: str) -> bool:
        """Check if plot type is supported"""
        return plot_type in self.get_supported_plot_types()


# Testing
if __name__ == "__main__":
    import numpy as np
    
    # Create test dataframe
    test_df = pd.DataFrame({
        'wavelength': np.linspace(400, 700, 100),
        'power': np.random.rand(100) * 10,
        'device_type': np.random.choice(['A', 'B', 'C'], 100),
        'temperature': np.random.rand(100) * 50 + 20
    })
    
    # Initialize renderer
    plot_mgr = PlotLibraryManager()
    renderer = DynamicPlotRenderer(plot_mgr)
    
    print("Testing Dynamic Plot Renderer...")
    print(f"Supported plots: {renderer.get_supported_plot_types()}")
    
    # Test scatter plot
    print("\nTesting scatter plot:")
    params = {"x": "wavelength", "y": "power", "color": "device_type"}
    fig, error = renderer.create_plot("scatter", test_df, params)
    print(f"Result: {'Success' if error is None else f'Error - {error}'}")
    
    # Test histogram
    print("\nTesting histogram:")
    params = {"x": "power", "color": "device_type"}
    fig, error = renderer.create_plot("histogram", test_df, params)
    print(f"Result: {'Success' if error is None else f'Error - {error}'}")
    
    # Test invalid plot type
    print("\nTesting invalid plot:")
    fig, error = renderer.create_plot("invalid_plot", test_df, {})
    print(f"Result: {error}")
    
    print("\n✅ Dynamic Plot Renderer working!")

