"""
Dynamic Code Generator Agent
Generates custom Streamlit dashboards using library-first approach with minimal AI assistance
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))

from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime
from streamlit_templates import StreamlitTemplateLibrary
from widget_generator import WidgetGenerator
from plot_library_manager import PlotLibraryManager
from core.ollama_client import OllamaClient


class DynamicCodeGenerator:
    """Library-first code generator with minimal AI usage"""
    
    def __init__(self, ai_client: Optional[OllamaClient] = None):
        self.template_library = StreamlitTemplateLibrary()
        self.widget_generator = WidgetGenerator()
        self.plot_manager = PlotLibraryManager()
        self.ai_client = ai_client
        self.code_cache = {}
    
    def generate_dashboard(self, data: pd.DataFrame, analysis: Dict[str, Any], 
                          user_preferences: Dict[str, Any] = None) -> Dict[str, str]:
        """
        Generate complete dashboard code using library-first approach
        
        Args:
            data: DataFrame to create dashboard for
            analysis: Data analysis results
            user_preferences: Optional user preferences
            
        Returns:
            Dictionary with dashboard code and metadata
        """
        # Get template recommendation
        template_name = self._get_template_recommendation(analysis)
        
        # Generate widgets based on data characteristics
        column_types = analysis.get('data_classification', {}).get('column_types', {})
        filters = self.widget_generator.generate_filters(data, column_types)
        axis_controls = self.widget_generator.generate_axis_controls(data, column_types)
        
        # Get visualization suggestions
        suggestions = analysis.get('data_classification', {}).get('visualization_suggestions', [])
        
        # Generate specialized controls if pattern detected
        pattern_match = analysis.get('data_classification', {}).get('pattern_match', {})
        specialized_controls = self._generate_specialized_controls(data, pattern_match)
        
        # Combine all controls
        all_widgets = {**filters, **axis_controls, **specialized_controls}
        
        # Generate dashboard code
        dashboard_code = self._generate_dashboard_code(
            template_name, data, analysis, all_widgets, suggestions, user_preferences
        )
        
        return {
            'code': dashboard_code,
            'template': template_name,
            'widgets': list(all_widgets.keys()),
            'suggestions': suggestions,
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'data_shape': data.shape,
                'pattern_detected': pattern_match.get('best_match', 'unknown'),
                'generation_method': 'library_first'
            }
        }
    
    def generate_visualization_code(self, plot_type: str, data: pd.DataFrame, 
                                   plot_config: Dict[str, Any] = None) -> str:
        """
        Generate code for a specific visualization
        
        Args:
            plot_type: Type of plot to generate
            data: DataFrame with data
            plot_config: Optional plot configuration
            
        Returns:
            Generated visualization code
        """
        if not plot_config:
            plot_config = self._get_default_plot_config(plot_type, data)
        
        # Get plot information from library
        plot_info = self.plot_manager.get_plot_info(plot_type)
        if not plot_info:
            return f"# Unknown plot type: {plot_type}"
        
        # Generate column mappings
        column_mappings = self._generate_column_mappings(data, plot_config)
        
        # Generate plot code
        plot_code = self._generate_plotly_code(plot_type, plot_config, column_mappings, plot_info)
        
        return plot_code
    
    def generate_custom_dashboard(self, requirements: str, data: pd.DataFrame, 
                                 analysis: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate custom dashboard based on user requirements using AI assistance
        
        Args:
            requirements: User's custom requirements
            data: DataFrame with data
            analysis: Data analysis results
            
        Returns:
            Generated dashboard code with metadata
        """
        if not self.ai_client:
            return self._generate_fallback_dashboard(data, analysis, requirements)
        
        try:
            # Use AI for custom requirements only
            ai_enhancement = self._get_ai_enhancement(requirements, data, analysis)
            
            # Generate base dashboard
            base_dashboard = self.generate_dashboard(data, analysis)
            
            # Enhance with AI suggestions
            enhanced_code = self._integrate_ai_enhancement(base_dashboard['code'], ai_enhancement)
            
            return {
                'code': enhanced_code,
                'template': 'custom',
                'ai_enhanced': True,
                'requirements': requirements,
                'metadata': {
                    'generated_at': datetime.now().isoformat(),
                    'data_shape': data.shape,
                    'generation_method': 'ai_enhanced',
                    'ai_enhancement': ai_enhancement
                }
            }
            
        except Exception as e:
            # Fallback to library-based generation
            return self._generate_fallback_dashboard(data, analysis, requirements)
    
    def _get_template_recommendation(self, analysis: Dict[str, Any]) -> str:
        """Get recommended template based on analysis"""
        pattern_match = analysis.get('data_classification', {}).get('pattern_match', {})
        best_match = pattern_match.get('best_match')
        
        if best_match and best_match in self.template_library.list_available_templates():
            return best_match
        else:
            return 'standard_dashboard'
    
    def _generate_specialized_controls(self, data: pd.DataFrame, pattern_match: Dict[str, Any]) -> Dict[str, str]:
        """Generate specialized controls based on detected pattern"""
        best_match = pattern_match.get('best_match', '')
        
        if 'spectrum_analyzer' in best_match:
            return self.widget_generator.generate_spectrum_analyzer_controls(data)
        elif 'oscilloscope' in best_match:
            return self.widget_generator.generate_oscilloscope_controls(data)
        elif 'optical' in best_match:
            return self.widget_generator.generate_optical_controls(data)
        else:
            return {}
    
    def _generate_dashboard_code(self, template_name: str, data: pd.DataFrame, 
                               analysis: Dict[str, Any], widgets: Dict[str, str],
                               suggestions: List[Dict[str, Any]], 
                               user_preferences: Dict[str, Any] = None) -> str:
        """Generate complete dashboard code from template"""
        # Get base template
        template_code = self.template_library.get_template(template_name)
        
        # Generate sidebar code
        sidebar_code = self.widget_generator.generate_sidebar_code(widgets)
        
        # Generate filter logic
        filter_logic = self.widget_generator.generate_filter_logic(widgets)
        
        # Generate visualization code
        viz_code = self._generate_visualization_section(suggestions, data)
        
        # Generate data info section
        data_info_code = self._generate_data_info_section(data, analysis)
        
        # Combine all sections
        dashboard_code = self._combine_dashboard_sections(
            template_code, sidebar_code, filter_logic, viz_code, data_info_code
        )
        
        return dashboard_code
    
    def _generate_visualization_section(self, suggestions: List[Dict[str, Any]], data: pd.DataFrame) -> str:
        """Generate visualization section code"""
        if not suggestions:
            return '''
# Default visualization - data preview
if not df.empty:
    st.markdown("### 📊 Data Preview")
    st.dataframe(df.head(10), use_container_width=True)
else:
    st.info("No data available for visualization")
'''
        
        # Use first suggestion as primary visualization
        primary_suggestion = suggestions[0]
        plot_type = primary_suggestion['plot_type']
        
        # Generate plot code
        plot_config = self._get_default_plot_config(plot_type, data)
        plot_code = self.generate_visualization_code(plot_type, data, plot_config)
        
        viz_section = f'''
# Primary Visualization: {plot_type.title()}
st.markdown("### 📊 {plot_type.title()} Visualization")

{plot_code}

# Additional visualization options
st.markdown("#### 📈 Other Recommended Plots")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📊 Box Plot"):
        # Box plot code would be generated here
        st.info("Box plot visualization")
        
with col2:
    if st.button("📈 Line Plot"):
        # Line plot code would be generated here
        st.info("Line plot visualization")
        
with col3:
    if st.button("📊 Scatter Plot"):
        # Scatter plot code would be generated here
        st.info("Scatter plot visualization")
'''
        
        return viz_section
    
    def _generate_data_info_section(self, data: pd.DataFrame, analysis: Dict[str, Any]) -> str:
        """Generate data information section code"""
        data_info_code = f'''
# Data Information Section
st.markdown("### 📊 Data Information")

# Basic metrics
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Rows", len(df))
with col2:
    st.metric("Total Columns", len(df.columns))
with col3:
    st.metric("Missing Values", df.isnull().sum().sum())
with col4:
    st.metric("Memory Usage", f"{{df.memory_usage(deep=True).sum() / 1024:.1f}} KB")

# Data types
st.markdown("#### 📋 Column Types")
numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

st.write(f"**Numeric:** {{len(numeric_cols)}} columns")
st.write(f"**Categorical:** {{len(categorical_cols)}} columns")

# Show column details
if st.checkbox("Show Column Details"):
    col_details = []
    for col in df.columns:
        col_details.append({{
            'Column': col,
            'Type': str(df[col].dtype),
            'Non-Null': df[col].count(),
            'Unique': df[col].nunique()
        }})
    
    col_df = pd.DataFrame(col_details)
    st.dataframe(col_df, use_container_width=True)
'''
        
        # Add analysis results if available
        pattern_match = analysis.get('data_classification', {}).get('pattern_match', {})
        if pattern_match.get('best_match'):
            data_info_code += f'''
# Analysis Results
st.markdown("#### 🔍 Analysis Results")
st.success(f"**Detected Pattern:** {pattern_match.get('best_match', 'Unknown')}")
st.write(f"**Confidence:** {pattern_match.get('match_score', 0):.2f}")

# Quality assessment
quality = {analysis.get('data_classification', {}).get('quality_assessment', {})}
if quality.get('quality_score'):
    quality_score = quality['quality_score']
    if quality_score >= 0.9:
        st.success(f"✅ **Data Quality:** Excellent ({{quality_score:.2f}})")
    elif quality_score >= 0.7:
        st.warning(f"⚠️ **Data Quality:** Good ({{quality_score:.2f}})")
    else:
        st.error(f"❌ **Data Quality:** Needs attention ({{quality_score:.2f}})")
'''
        
        return data_info_code
    
    def _combine_dashboard_sections(self, template_code: str, sidebar_code: str, 
                                  filter_logic: str, viz_code: str, data_info_code: str) -> str:
        """Combine all dashboard sections into final code"""
        # Find insertion points in template
        combined_code = template_code
        
        # Replace placeholder sections
        if '# Plot code will be inserted here' in combined_code:
            combined_code = combined_code.replace('# Plot code will be inserted here', viz_code)
        
        if '# Filter logic will be inserted here' in combined_code:
            combined_code = combined_code.replace('# Filter logic will be inserted here', filter_logic)
        
        if '# Data info will be inserted here' in combined_code:
            combined_code = combined_code.replace('# Data info will be inserted here', data_info_code)
        
        # Insert sidebar code if not already present
        if 'with st.sidebar:' not in combined_code:
            # Insert sidebar before main content
            main_content_start = combined_code.find('# Main content')
            if main_content_start != -1:
                combined_code = combined_code[:main_content_start] + sidebar_code + '\n\n' + combined_code[main_content_start:]
        
        return combined_code
    
    def _generate_plotly_code(self, plot_type: str, plot_config: Dict[str, Any], 
                            column_mappings: Dict[str, str], plot_info: Dict[str, Any]) -> str:
        """Generate Plotly code for specific plot type"""
        x_col = column_mappings.get('x', 'x_column')
        y_col = column_mappings.get('y', 'y_column')
        color_col = column_mappings.get('color', None)
        
        # Base plot code
        if plot_type == 'scatter':
            if color_col:
                plot_code = f'''
fig = px.scatter(
    df,
    x='{x_col}',
    y='{y_col}',
    color='{color_col}',
    title='{x_col} vs {y_col}',
    labels={{"{x_col}": "{x_col}", "{y_col}": "{y_col}"}}
)
'''
            else:
                plot_code = f'''
fig = px.scatter(
    df,
    x='{x_col}',
    y='{y_col}',
    title='{x_col} vs {y_col}',
    labels={{"{x_col}": "{x_col}", "{y_col}": "{y_col}"}}
)
'''
        
        elif plot_type == 'line':
            if color_col:
                plot_code = f'''
fig = px.line(
    df,
    x='{x_col}',
    y='{y_col}',
    color='{color_col}',
    title='{y_col} over {x_col}',
    labels={{"{x_col}": "{x_col}", "{y_col}": "{y_col}"}}
)
'''
            else:
                plot_code = f'''
fig = px.line(
    df,
    x='{x_col}',
    y='{y_col}',
    title='{y_col} over {x_col}',
    labels={{"{x_col}": "{x_col}", "{y_col}": "{y_col}"}}
)
'''
        
        elif plot_type == 'bar':
            if color_col:
                plot_code = f'''
fig = px.bar(
    df,
    x='{x_col}',
    y='{y_col}',
    color='{color_col}',
    title='{y_col} by {x_col}',
    labels={{"{x_col}": "{x_col}", "{y_col}": "{y_col}"}}
)
'''
            else:
                plot_code = f'''
fig = px.bar(
    df,
    x='{x_col}',
    y='{y_col}',
    title='{y_col} by {x_col}',
    labels={{"{x_col}": "{x_col}", "{y_col}": "{y_col}"}}
)
'''
        
        elif plot_type == 'histogram':
            plot_code = f'''
fig = px.histogram(
    df,
    x='{x_col}',
    title='Distribution of {x_col}',
    labels={{"{x_col}": "{x_col}"}}
)
'''
        
        elif plot_type == 'box':
            labels_expr = f'{{"{x_col}": "{x_col}", "{y_col}": "{y_col}"}}' if x_col else f'{{"{y_col}": "{y_col}"}}'
            plot_code = f'''
fig = px.box(
    df,
    x='{x_col}' if '{x_col}' in df.columns else None,
    y='{y_col}',
    title='Box plot of {y_col}' + (' by {x_col}' if '{x_col}' in df.columns else ''),
    labels={labels_expr}
)
'''
        
        else:
            # Default to scatter plot
            plot_code = f'''
fig = px.scatter(
    df,
    x='{x_col}',
    y='{y_col}',
    title='{x_col} vs {y_col}'
)
'''
        
        # Add styling and display
        plot_code += '''
# Apply styling options
if 'theme' in plot_config:
    fig.update_layout(template=plot_config['theme'])

if 'height' in plot_config:
    fig.update_layout(height=plot_config['height'])

if not plot_config.get('show_legend', True):
    fig.update_layout(showlegend=False)

# Display the plot
st.plotly_chart(fig, use_container_width=True)
'''
        
        return plot_code
    
    def _generate_column_mappings(self, data: pd.DataFrame, plot_config: Dict[str, Any]) -> Dict[str, str]:
        """Generate column mappings for plot"""
        mappings = {}
        
        # Get column types
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Map columns based on plot type and available data
        if plot_config.get('x_column'):
            mappings['x'] = plot_config['x_column']
        elif numeric_cols:
            mappings['x'] = numeric_cols[0]
        
        if plot_config.get('y_column'):
            mappings['y'] = plot_config['y_column']
        elif len(numeric_cols) > 1:
            mappings['y'] = numeric_cols[1]
        elif numeric_cols:
            mappings['y'] = numeric_cols[0]
        
        if plot_config.get('color_column') and plot_config['color_column'] in categorical_cols:
            mappings['color'] = plot_config['color_column']
        elif categorical_cols:
            mappings['color'] = categorical_cols[0]
        
        return mappings
    
    def _get_default_plot_config(self, plot_type: str, data: pd.DataFrame) -> Dict[str, Any]:
        """Get default configuration for plot type"""
        numeric_cols = data.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
        
        config = {
            'plot_type': plot_type,
            'theme': 'plotly_white',
            'height': 500,
            'show_legend': True
        }
        
        # Set default columns based on data
        if numeric_cols:
            config['x_column'] = numeric_cols[0]
            if len(numeric_cols) > 1:
                config['y_column'] = numeric_cols[1]
        
        if categorical_cols and len(categorical_cols) > 0:
            config['color_column'] = categorical_cols[0]
        
        return config
    
    def _get_ai_enhancement(self, requirements: str, data: pd.DataFrame, analysis: Dict[str, Any]) -> str:
        """Get AI enhancement for custom requirements"""
        if not self.ai_client:
            return "AI client not available"
        
        try:
            # Create minimal prompt for AI
            data_summary = f"""
Data: {data.shape[0]} rows, {data.shape[1]} columns
Types: {len(data.select_dtypes(include=['number']).columns)} numeric, {len(data.select_dtypes(include=['object']).columns)} categorical
Pattern: {analysis.get('data_classification', {}).get('pattern_match', {}).get('best_match', 'unknown')}
Requirements: {requirements}
"""
            
            prompt = f"Based on this data and requirements, suggest specific enhancements for a Streamlit dashboard:\n\n{data_summary}\n\nProvide specific, actionable suggestions for widgets, layouts, and visualizations."
            
            ai_response = self.ai_client.generate_response(prompt)
            return ai_response
            
        except Exception as e:
            return f"AI enhancement unavailable: {str(e)}"
    
    def _integrate_ai_enhancement(self, base_code: str, ai_enhancement: str) -> str:
        """Integrate AI enhancement into base code"""
        # Add AI enhancement as comments for now
        enhanced_code = f'''
# AI Enhancement Suggestions:
# {ai_enhancement}

{base_code}
'''
        return enhanced_code
    
    def _generate_fallback_dashboard(self, data: pd.DataFrame, analysis: Dict[str, Any], 
                                   requirements: str) -> Dict[str, str]:
        """Generate fallback dashboard when AI is unavailable"""
        # Generate standard dashboard
        standard_dashboard = self.generate_dashboard(data, analysis)
        
        # Add requirements as comments
        enhanced_code = f'''
# Custom Requirements: {requirements}
# Note: AI enhancement unavailable, using standard template

{standard_dashboard['code']}
'''
        
        return {
            'code': enhanced_code,
            'template': 'fallback',
            'ai_enhanced': False,
            'requirements': requirements,
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'data_shape': data.shape,
                'generation_method': 'fallback',
                'note': 'AI enhancement unavailable'
            }
        }
