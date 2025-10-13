"""
Widget Generation Library
Generates dynamic Streamlit widgets based on data characteristics
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta


class WidgetGenerator:
    """Generates dynamic Streamlit widgets based on data analysis"""
    
    def __init__(self):
        self.widget_templates = self._initialize_widget_templates()
        self.filter_strategies = self._initialize_filter_strategies()
    
    def _initialize_widget_templates(self) -> Dict[str, str]:
        """Initialize widget code templates"""
        return {
            "multiselect": "st.multiselect(\"{label}\", options={options}, default={default})",
            "selectbox": "st.selectbox(\"{label}\", options={options}, index={index})",
            "slider": "st.slider(\"{label}\", min_value={min_val}, max_value={max_val}, value={value})",
            "checkbox": "st.checkbox(\"{label}\", value={value})",
            "number_input": "st.number_input(\"{label}\", min_value={min_val}, max_value={max_val}, value={value})",
            "date_input": "st.date_input(\"{label}\", value={value})",
            "text_input": "st.text_input(\"{label}\", value=\"{value}\")",
            "range_slider": "st.slider(\"{label}\", min_value={min_val}, max_value={max_val}, value=({min_val}, {max_val}))"
        }
    
    def _initialize_filter_strategies(self) -> Dict[str, Dict[str, Any]]:
        """Initialize filtering strategies for different data types"""
        return {
            "categorical": {
                "low_cardinality_threshold": 20,
                "medium_cardinality_threshold": 100,
                "high_cardinality_threshold": 1000
            },
            "numeric": {
                "discrete_threshold": 0.95,  # Ratio of unique values
                "continuous_threshold": 0.05
            },
            "datetime": {
                "date_range_default_days": 30
            }
        }
    
    def generate_filters(self, df: pd.DataFrame, column_types: Dict[str, List[str]]) -> Dict[str, str]:
        """
        Generate filter widgets for categorical columns
        
        Args:
            df: DataFrame to generate filters for
            column_types: Classification of columns by type
            
        Returns:
            Dictionary mapping column names to widget code
        """
        filters = {}
        
        # Generate filters for low cardinality categorical columns
        for col in column_types.get("low_cardinality_categorical", []):
            unique_values = df[col].unique()
            if len(unique_values) <= self.filter_strategies["categorical"]["low_cardinality_threshold"]:
                widget_code = self._generate_multiselect_widget(col, unique_values)
                filters[col] = widget_code
        
        # Generate filters for medium cardinality categorical columns
        for col in column_types.get("high_cardinality_categorical", []):
            unique_values = df[col].unique()
            if len(unique_values) <= self.filter_strategies["categorical"]["medium_cardinality_threshold"]:
                widget_code = self._generate_multiselect_widget(col, unique_values[:50])  # Limit options
                filters[col] = widget_code
        
        return filters
    
    def generate_axis_controls(self, df: pd.DataFrame, column_types: Dict[str, List[str]]) -> Dict[str, str]:
        """
        Generate axis control widgets for numeric columns
        
        Args:
            df: DataFrame to generate controls for
            column_types: Classification of columns by type
            
        Returns:
            Dictionary mapping column names to widget code
        """
        controls = {}
        
        for col in column_types.get("numeric", []):
            if col in df.columns:
                col_min, col_max = df[col].min(), df[col].max()
                
                # Determine if column is discrete or continuous
                unique_ratio = df[col].nunique() / len(df)
                
                if unique_ratio < self.filter_strategies["numeric"]["discrete_threshold"]:
                    # Discrete data - use multiselect
                    unique_values = sorted(df[col].unique())
                    if len(unique_values) <= 50:
                        widget_code = self._generate_multiselect_widget(col, unique_values)
                        controls[col] = widget_code
                    else:
                        # Use range slider for many discrete values
                        widget_code = self._generate_range_slider_widget(col, col_min, col_max)
                        controls[col] = widget_code
                else:
                    # Continuous data - use range slider
                    widget_code = self._generate_range_slider_widget(col, col_min, col_max)
                    controls[col] = widget_code
        
        return controls
    
    def generate_date_filters(self, df: pd.DataFrame, column_types: Dict[str, List[str]]) -> Dict[str, str]:
        """
        Generate date filter widgets for datetime columns
        
        Args:
            df: DataFrame to generate filters for
            column_types: Classification of columns by type
            
        Returns:
            Dictionary mapping column names to widget code
        """
        date_filters = {}
        
        for col in column_types.get("datetime", []):
            if col in df.columns:
                date_min = df[col].min()
                date_max = df[col].max()
                
                # Generate date range picker
                widget_code = f'''st.date_input(
    "{col} Range",
    value=(pd.to_datetime("{date_min}").date(), pd.to_datetime("{date_max}").date()),
    min_value=pd.to_datetime("{date_min}").date(),
    max_value=pd.to_datetime("{date_max}").date()
)'''
                date_filters[col] = widget_code
        
        return date_filters
    
    def generate_plot_controls(self, plot_type: str, data_info: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate plot-specific control widgets
        
        Args:
            plot_type: Type of plot being generated
            data_info: Information about the data
            
        Returns:
            Dictionary mapping control names to widget code
        """
        controls = {}
        
        # Common plot controls
        controls["plot_height"] = "st.slider(\"Plot Height\", 300, 800, 500)"
        controls["plot_theme"] = '''st.selectbox(
    "Theme",
    ["plotly", "plotly_white", "plotly_dark", "ggplot2", "seaborn"],
    index=0
)'''
        controls["show_grid"] = "st.checkbox(\"Show Grid\", value=True)"
        controls["show_legend"] = "st.checkbox(\"Show Legend\", value=True)"
        
        # Plot-specific controls
        if plot_type in ["scatter", "line"]:
            controls["point_size"] = "st.slider(\"Point Size\", 1, 20, 5)"
            controls["line_width"] = "st.slider(\"Line Width\", 1, 10, 2)"
        
        if plot_type in ["bar", "histogram"]:
            controls["opacity"] = "st.slider(\"Opacity\", 0.0, 1.0, 0.8)"
            controls["orientation"] = '''st.selectbox(
    "Orientation",
    ["Vertical", "Horizontal"],
    index=0
)'''
        
        if plot_type == "heatmap":
            controls["color_scale"] = '''st.selectbox(
    "Color Scale",
    ["Viridis", "Plasma", "Inferno", "Magma", "Blues", "Reds"],
    index=0
)'''
            controls["show_values"] = "st.checkbox(\"Show Values\", value=False)"
        
        if plot_type in ["box", "violin"]:
            controls["show_points"] = '''st.selectbox(
    "Show Points",
    ["outliers", "all", "none"],
    index=0
)'''
        
        return controls
    
    def generate_spectrum_analyzer_controls(self, df: pd.DataFrame) -> Dict[str, str]:
        """Generate specialized controls for spectrum analyzer data"""
        controls = {}
        
        # Frequency controls
        if "frequency_hz" in df.columns or "frequency_ghz" in df.columns:
            freq_col = "frequency_ghz" if "frequency_ghz" in df.columns else "frequency_hz"
            freq_min, freq_max = df[freq_col].min(), df[freq_col].max()
            
            controls["frequency_unit"] = '''st.selectbox(
    "Frequency Unit",
    ["Hz", "kHz", "MHz", "GHz"],
    index=3
)'''
            controls["frequency_range"] = f'''st.slider(
    "Frequency Range",
    min_value={freq_min},
    max_value={freq_max},
    value=({freq_min}, {freq_max})
)'''
        
        # Power controls
        if "power_dbm" in df.columns:
            power_min, power_max = df["power_dbm"].min(), df["power_dbm"].max()
            controls["power_range"] = f'''st.slider(
    "Power Range (dBm)",
    min_value={power_min},
    max_value={power_max},
    value=({power_min}, {power_max})
)'''
        
        # Display options
        controls["show_phase"] = "st.checkbox(\"Show Phase\", value=False)"
        controls["show_harmonics"] = "st.checkbox(\"Show Harmonics\", value=True)"
        controls["show_noise_floor"] = "st.checkbox(\"Show Noise Floor\", value=True)"
        
        return controls
    
    def generate_oscilloscope_controls(self, df: pd.DataFrame) -> Dict[str, str]:
        """Generate specialized controls for oscilloscope data"""
        controls = {}
        
        # Channel controls
        channel_cols = [col for col in df.columns if "channel" in col.lower()]
        for col in channel_cols:
            channel_num = col.split("_")[1] if "_" in col else col[-1]
            controls[f"channel_{channel_num}_enable"] = f"st.checkbox(\"Channel {channel_num}\", value=True)"
        
        # Time controls
        if "time_s" in df.columns or "time_ns" in df.columns:
            time_col = "time_ns" if "time_ns" in df.columns else "time_s"
            time_min, time_max = df[time_col].min(), df[time_col].max()
            
            controls["time_range"] = f'''st.slider(
    "Time Range (ns)",
    min_value={time_min},
    max_value={time_max},
    value={time_max}
)'''
        
        # Voltage controls
        voltage_cols = [col for col in df.columns if "channel" in col.lower() and "v" in col]
        if voltage_cols:
            # Use first voltage column for range
            voltage_min, voltage_max = df[voltage_cols[0]].min(), df[voltage_cols[0]].max()
            controls["voltage_range"] = f'''st.slider(
    "Voltage Range (V)",
    min_value={voltage_min},
    max_value={voltage_max},
    value=({voltage_min}, {voltage_max})
)'''
        
        # Measurement controls
        controls["show_rms"] = "st.checkbox(\"RMS\", value=True)"
        controls["show_peak"] = "st.checkbox(\"Peak-to-Peak\", value=True)"
        controls["show_freq"] = "st.checkbox(\"Frequency\", value=True)"
        
        return controls
    
    def generate_optical_controls(self, df: pd.DataFrame) -> Dict[str, str]:
        """Generate specialized controls for optical measurements"""
        controls = {}
        
        # Device type filter
        if "device_type" in df.columns:
            device_types = df["device_type"].unique().tolist()
            controls["device_types"] = f'''st.multiselect(
    "Device Types",
    options={device_types},
    default={device_types}
)'''
        
        # Wavelength controls
        if "center_wavelength_nm" in df.columns:
            wavelength_min, wavelength_max = df["center_wavelength_nm"].min(), df["center_wavelength_nm"].max()
            controls["wavelength_range"] = f'''st.slider(
    "Wavelength Range (nm)",
    min_value={wavelength_min},
    max_value={wavelength_max},
    value=({wavelength_min}, {wavelength_max})
)'''
        
        # Power controls
        if "input_power_dbm" in df.columns or "output_power_dbm" in df.columns:
            power_col = "output_power_dbm" if "output_power_dbm" in df.columns else "input_power_dbm"
            power_min, power_max = df[power_col].min(), df[power_col].max()
            controls["power_range"] = f'''st.slider(
    "Power Range (dBm)",
    min_value={power_min},
    max_value={power_max},
    value=({power_min}, {power_max})
)'''
        
        # Temperature controls
        if "temperature_c" in df.columns:
            temp_min, temp_max = df["temperature_c"].min(), df["temperature_c"].max()
            controls["temperature_range"] = f'''st.slider(
    "Temperature Range (°C)",
    min_value={temp_min},
    max_value={temp_max},
    value=({temp_min}, {temp_max})
)'''
        
        # Performance filters
        if "efficiency_pct" in df.columns:
            controls["min_efficiency"] = "st.slider(\"Min Efficiency (%)\", 0.0, 100.0, 0.0)"
        
        if "snr_db" in df.columns:
            controls["min_snr"] = "st.slider(\"Min SNR (dB)\", 0.0, 50.0, 0.0)"
        
        return controls
    
    def generate_data_controls(self) -> Dict[str, str]:
        """Generate standard data control widgets"""
        controls = {}
        
        controls["show_data"] = "st.checkbox(\"Show Data Preview\", value=True)"
        controls["show_stats"] = "st.checkbox(\"Show Statistics\", value=False)"
        controls["download_data"] = '''if st.button("📥 Download Data"):
    csv = df.to_csv(index=False)
    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="data_export.csv",
        mime="text/csv"
    )'''
        
        return controls
    
    def _generate_multiselect_widget(self, col: str, options: List[Any]) -> str:
        """Generate multiselect widget code"""
        return f'''st.multiselect(
    "Filter by {col}",
    options={options},
    default={options}
)'''
    
    def _generate_range_slider_widget(self, col: str, min_val: float, max_val: float) -> str:
        """Generate range slider widget code"""
        return f'''st.slider(
    "{col} Range",
    min_value={min_val},
    max_value={max_val},
    value=({min_val}, {max_val})
)'''
    
    def generate_sidebar_code(self, widgets: Dict[str, str], sections: Dict[str, List[str]] = None) -> str:
        """
        Generate complete sidebar code with organized sections
        
        Args:
            widgets: Dictionary of widget code
            sections: Dictionary mapping section names to widget names
            
        Returns:
            Complete sidebar code as string
        """
        if not sections:
            sections = {
                "Data Controls": ["show_data", "show_stats", "download_data"],
                "Plot Controls": ["plot_height", "plot_theme", "show_grid", "show_legend"],
                "Filters": [key for key in widgets.keys() if key not in ["show_data", "show_stats", "download_data", "plot_height", "plot_theme", "show_grid", "show_legend"]]
            }
        
        sidebar_code = '''with st.sidebar:
    st.markdown("### 🎛️ Controls")\n'''
        
        for section_name, widget_names in sections.items():
            if any(name in widgets for name in widget_names):
                sidebar_code += f'''    st.markdown("#### {section_name}")\n'''
                
                for widget_name in widget_names:
                    if widget_name in widgets:
                        sidebar_code += f"    {widgets[widget_name]}\n"
                
                sidebar_code += "\n"
        
        return sidebar_code
    
    def generate_filter_logic(self, filters: Dict[str, str]) -> str:
        """
        Generate filter application logic
        
        Args:
            filters: Dictionary of filter widgets
            
        Returns:
            Filter logic code as string
        """
        if not filters:
            return "# No filters applied\n"
        
        filter_logic = "# Apply filters\n"
        filter_logic += "filtered_df = df.copy()\n\n"
        
        for col, widget_code in filters.items():
            # Extract the variable name from widget code
            var_name = f"filter_{col.replace(' ', '_').lower()}"
            
            # Generate filter application
            if "multiselect" in widget_code:
                filter_logic += f"{var_name} = {widget_code}\n"
                filter_logic += f"if {var_name}:\n"
                filter_logic += f"    filtered_df = filtered_df[filtered_df['{col}'].isin({var_name})]\n\n"
            elif "slider" in widget_code and "value=(" in widget_code:
                filter_logic += f"{var_name} = {widget_code}\n"
                filter_logic += f"if {var_name}:\n"
                filter_logic += f"    min_val, max_val = {var_name}\n"
                filter_logic += f"    filtered_df = filtered_df[(filtered_df['{col}'] >= min_val) & (filtered_df['{col}'] <= max_val)]\n\n"
        
        filter_logic += "# Use filtered data for plotting\n"
        filter_logic += "df = filtered_df\n"
        
        return filter_logic
