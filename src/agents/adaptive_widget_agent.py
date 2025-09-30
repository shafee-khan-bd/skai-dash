#!/usr/bin/env python3
"""
Adaptive Widget Agent for SKAI-DASH
AI-powered widget generation based on user requests and plot types
"""

import json
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass

from core.ollama_client import OllamaClient
from utils.plot_library_manager import PlotLibraryManager
from utils.widget_generator import WidgetGenerator

@dataclass
class WidgetSuggestion:
    """Widget suggestion data structure"""
    widget_type: str
    label: str
    options: List[Any]
    default_value: Any
    description: str
    plot_option: str  # Which plot option this controls
    priority: int  # Higher priority widgets appear first

class AdaptiveWidgetAgent:
    """AI-powered adaptive widget generator"""
    
    def __init__(self, ai_client: Optional[OllamaClient] = None):
        self.ai_client = ai_client
        self.plot_manager = PlotLibraryManager()
        self.widget_generator = WidgetGenerator()
        
        # Load widget and plot libraries
        self.widget_library = self._load_widget_library()
        self.plot_library = self.plot_manager.get_available_plots()
    
    def _load_widget_library(self) -> Dict[str, Any]:
        """Load comprehensive widget library"""
        return {
            "axis_controls": {
                "x_axis_selector": {
                    "type": "selectbox",
                    "description": "Choose X-axis variable",
                    "category": "axis_control"
                },
                "y_axis_selector": {
                    "type": "selectbox", 
                    "description": "Choose Y-axis variable",
                    "category": "axis_control"
                }
            },
            "color_controls": {
                "color_by": {
                    "type": "selectbox",
                    "description": "Color points/bars by variable",
                    "category": "color_control"
                },
                "color_scale": {
                    "type": "selectbox",
                    "description": "Choose color scale",
                    "category": "color_control"
                }
            },
            "filter_controls": {
                "category_filter": {
                    "type": "multiselect",
                    "description": "Filter by categories",
                    "category": "filter_control"
                },
                "range_filter": {
                    "type": "slider",
                    "description": "Filter by value range",
                    "category": "filter_control"
                }
            },
            "style_controls": {
                "opacity": {
                    "type": "slider",
                    "description": "Control opacity",
                    "category": "style_control"
                },
                "size": {
                    "type": "slider",
                    "description": "Control point/bar size",
                    "category": "style_control"
                }
            },
            "facet_controls": {
                "facet_col": {
                    "type": "selectbox",
                    "description": "Create column facets",
                    "category": "facet_control"
                },
                "facet_row": {
                    "type": "selectbox",
                    "description": "Create row facets", 
                    "category": "facet_control"
                }
            }
        }
    
    def generate_widget_suggestions(self, 
                                  user_request: str,
                                  plot_type: str,
                                  data: pd.DataFrame,
                                  current_plot_options: Dict[str, Any] = None) -> List[WidgetSuggestion]:
        """Generate widget suggestions based on user request"""
        
        print(f"🔍 [DEBUG] AdaptiveWidgetAgent.generate_widget_suggestions called")
        print(f"🔍 [DEBUG] User request: {user_request}")
        print(f"🔍 [DEBUG] Plot type: {plot_type}")
        print(f"🔍 [DEBUG] Data shape: {data.shape}")
        
        # Get plot information
        plot_info = self.plot_manager.get_plot_info(plot_type)
        if not plot_info:
            print(f"❌ [ERROR] Plot type {plot_type} not found in library")
            return []
        
        # Analyze user request for specific widget needs
        requested_widgets = self._analyze_user_request(user_request)
        print(f"🔍 [DEBUG] Requested widgets: {requested_widgets}")
        
        # Generate base widgets for this plot type
        base_widgets = self._generate_base_widgets(plot_type, data, plot_info)
        
        # Generate custom widgets based on user request
        custom_widgets = self._generate_custom_widgets(user_request, plot_type, data, plot_info)
        
        # Combine and prioritize widgets
        all_widgets = base_widgets + custom_widgets
        prioritized_widgets = self._prioritize_widgets(all_widgets, requested_widgets)
        
        print(f"🔍 [DEBUG] Generated {len(prioritized_widgets)} widget suggestions")
        return prioritized_widgets
    
    def _analyze_user_request(self, user_request: str) -> List[str]:
        """Analyze user request to identify requested widget types"""
        request_lower = user_request.lower()
        requested_widgets = []
        
        # Axis control keywords
        if any(word in request_lower for word in ["x axis", "x-axis", "x variable", "horizontal"]):
            requested_widgets.append("x_axis_selector")
        if any(word in request_lower for word in ["y axis", "y-axis", "y variable", "vertical"]):
            requested_widgets.append("y_axis_selector")
        
        # Color control keywords
        if any(word in request_lower for word in ["color", "colour", "color by", "colour by", "hue"]):
            requested_widgets.append("color_by")
        
        # Filter control keywords
        if any(word in request_lower for word in ["filter", "subset", "select", "choose"]):
            requested_widgets.append("category_filter")
        
        # Style control keywords
        if any(word in request_lower for word in ["opacity", "transparency", "alpha"]):
            requested_widgets.append("opacity")
        if any(word in request_lower for word in ["size", "bigger", "smaller"]):
            requested_widgets.append("size")
        
        # Facet control keywords
        if any(word in request_lower for word in ["facet", "subplot", "panel", "grid"]):
            requested_widgets.append("facet_col")
        
        return requested_widgets
    
    def _generate_base_widgets(self, plot_type: str, data: pd.DataFrame, plot_info: Dict[str, Any]) -> List[WidgetSuggestion]:
        """Generate base widgets for a plot type"""
        widgets = []
        
        # Get available columns by type
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # X-axis selector (if plot supports it)
        if 'x' in plot_info.get('data_requirements', {}):
            widgets.append(WidgetSuggestion(
                widget_type="selectbox",
                label="X-Axis Variable",
                options=[""] + numeric_cols + categorical_cols,
                default_value=numeric_cols[0] if numeric_cols else categorical_cols[0] if categorical_cols else "",
                description="Choose the variable for the X-axis",
                plot_option="x",
                priority=10
            ))
        
        # Y-axis selector (if plot supports it)
        if 'y' in plot_info.get('data_requirements', {}):
            widgets.append(WidgetSuggestion(
                widget_type="selectbox",
                label="Y-Axis Variable", 
                options=[""] + numeric_cols,
                default_value=numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0] if numeric_cols else "",
                description="Choose the variable for the Y-axis",
                plot_option="y",
                priority=10
            ))
        
        # Color selector (if plot supports it)
        if 'color' in plot_info.get('data_requirements', {}).get('optional', []):
            widgets.append(WidgetSuggestion(
                widget_type="selectbox",
                label="Color By",
                options=[""] + categorical_cols + numeric_cols,
                default_value="",
                description="Color points/bars by a variable",
                plot_option="color",
                priority=8
            ))
        
        return widgets
    
    def _generate_custom_widgets(self, user_request: str, plot_type: str, data: pd.DataFrame, plot_info: Dict[str, Any]) -> List[WidgetSuggestion]:
        """Generate custom widgets based on user request using AI"""
        if not self.ai_client:
            return []
        
        try:
            # Prepare context for AI
            context = self._prepare_ai_context(user_request, plot_type, data, plot_info)
            
            # Get AI suggestions
            ai_response = self.ai_client.generate_response(
                prompt=f"""
                Based on the user request and plot information, suggest specific widgets that would be useful.
                
                User Request: {user_request}
                Plot Type: {plot_type}
                Available Data Columns: {list(data.columns)}
                Data Types: {data.dtypes.to_dict()}
                
                Suggest 2-4 specific widgets that would help the user achieve their request.
                Return as JSON array with format:
                [
                    {{
                        "widget_type": "selectbox|multiselect|slider|checkbox",
                        "label": "Widget Label",
                        "plot_option": "plotly_option_name",
                        "description": "What this widget does",
                        "priority": 1-10
                    }}
                ]
                """,
                context=context
            )
            
            # Parse AI response
            suggestions = self._parse_ai_widget_suggestions(ai_response, data)
            return suggestions
            
        except Exception as e:
            print(f"❌ [ERROR] AI widget generation failed: {e}")
            return []
    
    def _prepare_ai_context(self, user_request: str, plot_type: str, data: pd.DataFrame, plot_info: Dict[str, Any]) -> str:
        """Prepare context for AI widget generation"""
        return f"""
        Widget Library: {json.dumps(self.widget_library, indent=2)}
        Plot Library: {json.dumps(plot_info, indent=2)}
        Data Sample: {data.head(3).to_dict()}
        """
    
    def _parse_ai_widget_suggestions(self, ai_response: str, data: pd.DataFrame) -> List[WidgetSuggestion]:
        """Parse AI response into widget suggestions"""
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\[.*\]', ai_response, re.DOTALL)
            if not json_match:
                return []
            
            suggestions_data = json.loads(json_match.group())
            suggestions = []
            
            for suggestion in suggestions_data:
                # Get options based on widget type and plot option
                options = self._get_widget_options(suggestion, data)
                
                suggestions.append(WidgetSuggestion(
                    widget_type=suggestion.get('widget_type', 'selectbox'),
                    label=suggestion.get('label', 'Widget'),
                    options=options,
                    default_value=options[0] if options else "",
                    description=suggestion.get('description', ''),
                    plot_option=suggestion.get('plot_option', ''),
                    priority=suggestion.get('priority', 5)
                ))
            
            return suggestions
            
        except Exception as e:
            print(f"❌ [ERROR] Failed to parse AI suggestions: {e}")
            return []
    
    def _get_widget_options(self, suggestion: Dict[str, Any], data: pd.DataFrame) -> List[Any]:
        """Get appropriate options for a widget"""
        widget_type = suggestion.get('widget_type', 'selectbox')
        plot_option = suggestion.get('plot_option', '')
        
        if plot_option in ['x', 'y', 'color']:
            if plot_option in ['x', 'y']:
                # For axis selectors, prefer numeric columns for Y, allow both for X
                if plot_option == 'y':
                    return data.select_dtypes(include=['number']).columns.tolist()
                else:
                    return data.columns.tolist()
            else:
                # For color, prefer categorical but allow numeric
                categorical = data.select_dtypes(include=['object', 'category']).columns.tolist()
                numeric = data.select_dtypes(include=['number']).columns.tolist()
                return categorical + numeric
        
        elif widget_type == 'multiselect':
            # For multiselect, get unique values from a categorical column
            categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
            if categorical_cols:
                col = categorical_cols[0]
                return data[col].unique().tolist()[:20]  # Limit to 20 options
        
        elif widget_type == 'slider':
            # For sliders, return numeric range
            numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
            if numeric_cols:
                col = numeric_cols[0]
                return [data[col].min(), data[col].max()]
        
        return []
    
    def _prioritize_widgets(self, widgets: List[WidgetSuggestion], requested_widgets: List[str]) -> List[WidgetSuggestion]:
        """Prioritize widgets based on user requests"""
        # Sort by priority (higher first), then by whether it was requested
        def sort_key(widget):
            base_priority = widget.priority
            if widget.plot_option in requested_widgets:
                base_priority += 100  # Boost requested widgets
            return -base_priority  # Negative for descending sort
        
        return sorted(widgets, key=sort_key)
    
    def generate_streamlit_code(self, widgets: List[WidgetSuggestion], plot_type: str) -> str:
        """Generate Streamlit code for the widgets"""
        code_lines = []
        code_lines.append("# Dynamic Widget Controls")
        code_lines.append("st.markdown('### 🎛️ Plot Controls')")
        
        # Group widgets by category
        widget_groups = {}
        for widget in widgets:
            category = self._get_widget_category(widget.plot_option)
            if category not in widget_groups:
                widget_groups[category] = []
            widget_groups[category].append(widget)
        
        # Generate code for each group
        for category, group_widgets in widget_groups.items():
            if category:
                code_lines.append(f"st.markdown('#### {category.replace('_', ' ').title()}')")
            
            for widget in group_widgets:
                code_lines.append(self._generate_widget_code(widget))
        
        return "\n".join(code_lines)
    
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
    
    def _generate_widget_code(self, widget: WidgetSuggestion) -> str:
        """Generate Streamlit code for a single widget"""
        if widget.widget_type == "selectbox":
            return f"""
{widget.plot_option} = st.selectbox(
    "{widget.label}",
    options={widget.options},
    index={widget.options.index(widget.default_value) if widget.default_value in widget.options else 0},
    help="{widget.description}"
)"""
        
        elif widget.widget_type == "multiselect":
            return f"""
{widget.plot_option} = st.multiselect(
    "{widget.label}",
    options={widget.options},
    default={widget.options[:3] if len(widget.options) > 3 else widget.options},
    help="{widget.description}"
)"""
        
        elif widget.widget_type == "slider":
            if len(widget.options) == 2:
                return f"""
{widget.plot_option} = st.slider(
    "{widget.label}",
    min_value={widget.options[0]},
    max_value={widget.options[1]},
    value=({widget.options[0]}, {widget.options[1]}),
    help="{widget.description}"
)"""
            else:
                return f"""
{widget.plot_option} = st.slider(
    "{widget.label}",
    min_value=0.0,
    max_value=1.0,
    value=1.0,
    help="{widget.description}"
)"""
        
        else:
            return f"""
# {widget.label}: {widget.description}
{widget.plot_option} = None"""
