"""
Streamlit Template Library
Pre-built professional templates for optical engineering visualizations
"""

from typing import Dict, List, Any, Optional
import os


class StreamlitTemplateLibrary:
    """Library of professional Streamlit templates for data visualization"""
    
    def __init__(self):
        self.templates = self._initialize_templates()
        self.widget_templates = self._initialize_widget_templates()
        self.layout_configs = self._initialize_layout_configs()
    
    def _initialize_templates(self) -> Dict[str, str]:
        """Initialize core Streamlit templates"""
        return {
            "standard_dashboard": self._get_standard_template(),
            "spectrum_analyzer": self._get_spectrum_analyzer_template(),
            "oscilloscope": self._get_oscilloscope_template(),
            "optical_measurements": self._get_optical_measurements_template(),
            "electrical_circuits": self._get_electrical_circuits_template(),
            "test_results": self._get_test_results_template(),
            "engineering_metrics": self._get_engineering_metrics_template()
        }
    
    def _initialize_widget_templates(self) -> Dict[str, str]:
        """Initialize widget generation templates"""
        return {
            "sidebar_header": self._get_sidebar_header_template(),
            "data_controls": self._get_data_controls_template(),
            "plot_controls": self._get_plot_controls_template(),
            "filter_controls": self._get_filter_controls_template(),
            "main_plot": self._get_main_plot_template(),
            "data_preview": self._get_data_preview_template(),
            "category_filters": self._get_category_filters_template()
        }
    
    def _initialize_layout_configs(self) -> Dict[str, Dict[str, Any]]:
        """Initialize layout configurations"""
        return {
            "standard": {
                "sidebar_width": 300,
                "main_columns": [2, 1],
                "plot_height": 500,
                "responsive": True
            },
            "compact": {
                "sidebar_width": 250,
                "main_columns": [3, 1],
                "plot_height": 400,
                "responsive": True
            },
            "wide": {
                "sidebar_width": 350,
                "main_columns": [1, 1],
                "plot_height": 600,
                "responsive": True
            },
            "full_width": {
                "sidebar_width": 300,
                "main_columns": [1],
                "plot_height": 700,
                "responsive": True
            }
        }
    
    def _get_standard_template(self) -> str:
        """Standard dashboard template"""
        return '''
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# Page configuration
st.set_page_config(
    page_title="SKAI-DASH",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #3498db;
        padding-bottom: 0.5rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #3498db;
    }
</style>
""", unsafe_allow_html=True)

# Load data (assume df is available)
# df = pd.read_csv("your_data.csv")  # Uncomment and modify as needed

# Sidebar controls
with st.sidebar:
    st.markdown('<div class="main-header">🎛️ SKAI-DASH Controls</div>', unsafe_allow_html=True)
    
    # Data controls section
    st.markdown("### 📊 Data Controls")
    show_data = st.checkbox("Show Data Preview", value=True)
    show_stats = st.checkbox("Show Statistics", value=False)
    
    if st.button("📥 Download Data"):
        csv = df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="data_export.csv",
            mime="text/csv"
        )
    
    # Plot controls section
    st.markdown("### 📈 Plot Controls")
    plot_height = st.slider("Plot Height", 300, 800, 500)
    plot_theme = st.selectbox(
        "Theme",
        ["plotly", "plotly_white", "plotly_dark", "ggplot2", "seaborn"],
        index=0
    )
    
    # Filter controls section
    st.markdown("### 🔍 Filters")
    # Dynamic filters will be inserted here
    
    # Styling controls
    st.markdown("### 🎨 Styling")
    show_grid = st.checkbox("Show Grid", value=True)
    show_legend = st.checkbox("Show Legend", value=True)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('<div class="section-header">📊 Visualization</div>', unsafe_allow_html=True)
    
    # Plot area
    # Plot code will be inserted here
    
    if show_data:
        st.markdown("### 📋 Data Preview")
        st.dataframe(df.head(10), use_container_width=True)
    
    if show_stats:
        st.markdown("### 📈 Statistics")
        col_stats1, col_stats2 = st.columns(2)
        with col_stats1:
            st.metric("Total Rows", len(df))
            st.metric("Total Columns", len(df.columns))
        with col_stats2:
            st.metric("Missing Values", df.isnull().sum().sum())
            st.metric("Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")

with col2:
    st.markdown("### 🎯 Category Filters")
    # Dynamic category filters will be inserted here
    
    st.markdown("### 📊 Quick Metrics")
    # Quick metrics will be inserted here
'''
    
    def _get_spectrum_analyzer_template(self) -> str:
        """Specialized template for spectrum analyzer data"""
        return '''
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(page_title="Spectrum Analyzer - SKAI-DASH", layout="wide")

# Custom CSS for spectrum analyzer
st.markdown("""
<style>
    .spectrum-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="spectrum-header"><h1>📡 Spectrum Analyzer Dashboard</h1></div>', unsafe_allow_html=True)

# Sidebar for spectrum analyzer controls
with st.sidebar:
    st.header("🔧 Spectrum Controls")
    
    # Frequency controls
    st.subheader("📡 Frequency Settings")
    freq_unit = st.selectbox("Frequency Unit", ["Hz", "kHz", "MHz", "GHz"], index=3)
    freq_range = st.slider("Frequency Range", 0.0, 100.0, (0.0, 100.0))
    
    # Power controls
    st.subheader("⚡ Power Settings")
    power_unit = st.selectbox("Power Unit", ["dBm", "dBW", "W", "mW"], index=0)
    power_range = st.slider("Power Range (dBm)", -120.0, 20.0, (-120.0, 20.0))
    
    # Display options
    st.subheader("📊 Display Options")
    show_phase = st.checkbox("Show Phase", value=False)
    show_harmonics = st.checkbox("Show Harmonics", value=True)
    show_noise_floor = st.checkbox("Show Noise Floor", value=True)
    
    # Export options
    st.subheader("💾 Export")
    if st.button("📥 Export Spectrum Data"):
        # Export functionality
        pass

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    # Spectrum plot
    # Spectrum plot code will be inserted here
    
    # Phase plot (if enabled)
    if show_phase:
        st.subheader("📈 Phase Response")
        # Phase plot code will be inserted here

with col2:
    # Spectrum metrics
    st.subheader("📊 Spectrum Metrics")
    # Metrics will be inserted here
    
    # Peak detection
    st.subheader("🔍 Peak Detection")
    # Peak detection results will be inserted here
'''
    
    def _get_oscilloscope_template(self) -> str:
        """Specialized template for oscilloscope data"""
        return '''
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(page_title="Oscilloscope - SKAI-DASH", layout="wide")

st.markdown("""
<style>
    .oscilloscope-header {
        background: linear-gradient(90deg, #ff6b6b 0%, #ee5a24 100%);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="oscilloscope-header"><h1>📺 Oscilloscope Dashboard</h1></div>', unsafe_allow_html=True)

# Sidebar for oscilloscope controls
with st.sidebar:
    st.header("🎛️ Oscilloscope Controls")
    
    # Channel controls
    st.subheader("📡 Channel Settings")
    channel1_enable = st.checkbox("Channel 1", value=True)
    channel2_enable = st.checkbox("Channel 2", value=False)
    channel3_enable = st.checkbox("Channel 3", value=False)
    
    # Time base controls
    st.subheader("⏱️ Time Base")
    time_range = st.slider("Time Range (ns)", 1.0, 1000.0, 100.0)
    trigger_level = st.slider("Trigger Level", -5.0, 5.0, 0.0)
    
    # Voltage controls
    st.subheader("⚡ Voltage Settings")
    voltage_range = st.slider("Voltage Range (V)", 0.1, 10.0, 2.0)
    
    # Measurement controls
    st.subheader("📏 Measurements")
    show_rms = st.checkbox("RMS", value=True)
    show_peak = st.checkbox("Peak-to-Peak", value=True)
    show_freq = st.checkbox("Frequency", value=True)
    
    # Export options
    st.subheader("💾 Export")
    if st.button("📥 Export Waveform Data"):
        # Export functionality
        pass

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    # Oscilloscope plot
    # Oscilloscope plot code will be inserted here
    
    # FFT plot (if enabled)
    if st.checkbox("Show FFT"):
        st.subheader("📈 Frequency Domain")
        # FFT plot code will be inserted here

with col2:
    # Signal metrics
    st.subheader("📊 Signal Metrics")
    # Metrics will be inserted here
    
    # Jitter analysis
    st.subheader("📈 Jitter Analysis")
    # Jitter analysis will be inserted here
'''
    
    def _get_optical_measurements_template(self) -> str:
        """Specialized template for optical measurements"""
        return '''
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(page_title="Optical Measurements - SKAI-DASH", layout="wide")

st.markdown("""
<style>
    .optical-header {
        background: linear-gradient(90deg, #00c9ff 0%, #92fe9d 100%);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="optical-header"><h1>🔬 Optical Measurements Dashboard</h1></div>', unsafe_allow_html=True)

# Sidebar for optical measurements controls
with st.sidebar:
    st.header("🔧 Optical Controls")
    
    # Device type filter
    st.subheader("🔬 Device Selection")
    device_types = st.multiselect(
        "Device Types",
        options=["Laser_Diode", "Photodiode", "Modulator", "Amplifier"],
        default=["Laser_Diode", "Photodiode", "Modulator", "Amplifier"]
    )
    
    # Wavelength controls
    st.subheader("🌈 Wavelength Settings")
    wavelength_range = st.slider("Wavelength Range (nm)", 1500.0, 1600.0, (1500.0, 1600.0))
    
    # Power controls
    st.subheader("⚡ Power Settings")
    power_range = st.slider("Power Range (dBm)", -20.0, 10.0, (-20.0, 10.0))
    
    # Temperature controls
    st.subheader("🌡️ Temperature Settings")
    temp_range = st.slider("Temperature Range (°C)", 0.0, 80.0, (0.0, 80.0))
    
    # Performance metrics
    st.subheader("📊 Performance Filters")
    min_efficiency = st.slider("Min Efficiency (%)", 0.0, 100.0, 0.0)
    min_snr = st.slider("Min SNR (dB)", 0.0, 50.0, 0.0)
    
    # Export options
    st.subheader("💾 Export")
    if st.button("📥 Export Optical Data"):
        # Export functionality
        pass

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    # Optical performance plot
    # Optical plot code will be inserted here
    
    # Wavelength response (if applicable)
    if st.checkbox("Show Wavelength Response"):
        st.subheader("🌈 Wavelength Response")
        # Wavelength plot code will be inserted here

with col2:
    # Device summary
    st.subheader("📊 Device Summary")
    # Device summary will be inserted here
    
    # Performance metrics
    st.subheader("⚡ Performance Metrics")
    # Performance metrics will be inserted here
    
    # Quality indicators
    st.subheader("✅ Quality Indicators")
    # Quality indicators will be inserted here
'''
    
    def _get_electrical_circuits_template(self) -> str:
        """Specialized template for electrical circuits"""
        return '''
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(page_title="Electrical Circuits - SKAI-DASH", layout="wide")

st.markdown("""
<style>
    .electrical-header {
        background: linear-gradient(90deg, #ffecd2 0%, #fcb69f 100%);
        color: #2c3e50;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="electrical-header"><h1>⚡ Electrical Circuits Dashboard</h1></div>', unsafe_allow_html=True)

# Sidebar for electrical circuit controls
with st.sidebar:
    st.header("🔧 Circuit Controls")
    
    # Circuit type filter
    st.subheader("⚡ Circuit Types")
    circuit_types = st.multiselect(
        "Circuit Types",
        options=["Amplifier", "Filter", "Oscillator", "Mixer", "Attenuator"],
        default=["Amplifier", "Filter", "Oscillator", "Mixer", "Attenuator"]
    )
    
    # Frequency controls
    st.subheader("📡 Frequency Settings")
    freq_range = st.slider("Frequency Range (MHz)", 1.0, 10000.0, (1.0, 10000.0))
    
    # S-parameter controls
    st.subheader("📊 S-Parameters")
    s11_threshold = st.slider("S11 Threshold (dB)", -40.0, 0.0, -20.0)
    s21_threshold = st.slider("S21 Threshold (dB)", -20.0, 20.0, -3.0)
    
    # Power controls
    st.subheader("⚡ Power Settings")
    power_range = st.slider("Power Range (W)", 0.0, 10.0, (0.0, 10.0))
    temp_range = st.slider("Temperature Range (°C)", 0.0, 100.0, (0.0, 100.0))
    
    # Performance filters
    st.subheader("📈 Performance Filters")
    min_noise_figure = st.slider("Min Noise Figure (dB)", 0.0, 10.0, 0.0)
    min_ip3 = st.slider("Min IP3 (dBm)", 0.0, 50.0, 0.0)
    
    # Export options
    st.subheader("💾 Export")
    if st.button("📥 Export Circuit Data"):
        # Export functionality
        pass

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    # Circuit performance plot
    # Circuit plot code will be inserted here
    
    # S-parameter plot (if applicable)
    if st.checkbox("Show S-Parameters"):
        st.subheader("📊 S-Parameter Response")
        # S-parameter plot code will be inserted here

with col2:
    # Circuit summary
    st.subheader("📊 Circuit Summary")
    # Circuit summary will be inserted here
    
    # Performance metrics
    st.subheader("⚡ Performance Metrics")
    # Performance metrics will be inserted here
    
    # Reliability data
    st.subheader("🛡️ Reliability Data")
    # Reliability data will be inserted here
'''
    
    def _get_test_results_template(self) -> str:
        """Specialized template for test results"""
        return '''
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(page_title="Test Results - SKAI-DASH", layout="wide")

st.markdown("""
<style>
    .test-header {
        background: linear-gradient(90deg, #a8edea 0%, #fed6e3 100%);
        color: #2c3e50;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="test-header"><h1>🧪 Test Results Dashboard</h1></div>', unsafe_allow_html=True)

# Sidebar for test results controls
with st.sidebar:
    st.header("🔧 Test Controls")
    
    # Component type filter
    st.subheader("🧪 Component Types")
    component_types = st.multiselect(
        "Component Types",
        options=["Laser_Diode", "Photodiode", "Optical_Modulator", "Amplifier", "Filter", "Splitter", "Coupler", "Isolator"],
        default=["Laser_Diode", "Photodiode", "Optical_Modulator", "Amplifier"]
    )
    
    # Test category filter
    st.subheader("📋 Test Categories")
    test_categories = st.multiselect(
        "Test Categories",
        options=["Electrical", "Optical", "Mechanical", "Environmental", "Reliability"],
        default=["Electrical", "Optical", "Mechanical", "Environmental", "Reliability"]
    )
    
    # Pass/fail filter
    st.subheader("✅ Pass/Fail Filter")
    pass_fail_filter = st.selectbox("Test Results", ["All", "Pass Only", "Fail Only"], index=0)
    
    # Date range filter
    st.subheader("📅 Date Range")
    date_range = st.date_input("Test Date Range", value=[])
    
    # Operator filter
    st.subheader("👤 Operators")
    operators = st.multiselect("Operators", options=[], default=[])
    
    # Test station filter
    st.subheader("🏭 Test Stations")
    stations = st.multiselect("Test Stations", options=[], default=[])
    
    # Export options
    st.subheader("💾 Export")
    if st.button("📥 Export Test Data"):
        # Export functionality
        pass

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    # Test results plot
    # Test results plot code will be inserted here
    
    # Test duration analysis (if applicable)
    if st.checkbox("Show Test Duration Analysis"):
        st.subheader("⏱️ Test Duration Analysis")
        # Duration analysis plot code will be inserted here

with col2:
    # Test summary
    st.subheader("📊 Test Summary")
    # Test summary will be inserted here
    
    # Pass/fail metrics
    st.subheader("✅ Pass/Fail Metrics")
    # Pass/fail metrics will be inserted here
    
    # Quality indicators
    st.subheader("🎯 Quality Indicators")
    # Quality indicators will be inserted here
'''
    
    def _get_engineering_metrics_template(self) -> str:
        """Specialized template for engineering metrics"""
        return '''
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(page_title="Engineering Metrics - SKAI-DASH", layout="wide")

st.markdown("""
<style>
    .metrics-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="metrics-header"><h1>📈 Engineering Metrics Dashboard</h1></div>', unsafe_allow_html=True)

# Sidebar for engineering metrics controls
with st.sidebar:
    st.header("🔧 Metrics Controls")
    
    # Date range filter
    st.subheader("📅 Date Range")
    date_range = st.date_input("Select Date Range", value=[])
    
    # Metric type filter
    st.subheader("📊 Metric Types")
    metric_types = st.multiselect(
        "Metric Types",
        options=["Production", "Quality", "Performance", "Cost", "Customer"],
        default=["Production", "Quality", "Performance", "Cost", "Customer"]
    )
    
    # Aggregation level
    st.subheader("📈 Aggregation")
    aggregation = st.selectbox("Aggregation Level", ["Daily", "Weekly", "Monthly"], index=0)
    
    # Trend analysis
    st.subheader("📈 Trend Analysis")
    show_trend = st.checkbox("Show Trend Line", value=True)
    show_forecast = st.checkbox("Show Forecast", value=False)
    
    # Performance targets
    st.subheader("🎯 Performance Targets")
    yield_target = st.slider("Yield Target (%)", 80.0, 100.0, 95.0)
    efficiency_target = st.slider("Efficiency Target (%)", 70.0, 100.0, 85.0)
    
    # Export options
    st.subheader("💾 Export")
    if st.button("📥 Export Metrics Data"):
        # Export functionality
        pass

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    # Metrics plot
    # Metrics plot code will be inserted here
    
    # Trend analysis (if enabled)
    if show_trend:
        st.subheader("📈 Trend Analysis")
        # Trend analysis plot code will be inserted here

with col2:
    # KPI summary
    st.subheader("📊 KPI Summary")
    # KPI summary will be inserted here
    
    # Performance vs targets
    st.subheader("🎯 Performance vs Targets")
    # Performance vs targets will be inserted here
    
    # Cost breakdown
    st.subheader("💰 Cost Breakdown")
    # Cost breakdown will be inserted here
'''
    
    def _get_sidebar_header_template(self) -> str:
        """Template for sidebar header"""
        return '''
st.markdown("### 🎛️ Controls")
'''
    
    def _get_data_controls_template(self) -> str:
        """Template for data controls section"""
        return '''
st.markdown("#### 📊 Data Controls")
show_data = st.checkbox("Show Data Preview", value=True)
show_stats = st.checkbox("Show Statistics", value=False)

if st.button("📥 Download Data"):
    csv = df.to_csv(index=False)
    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="data_export.csv",
        mime="text/csv"
    )
'''
    
    def _get_plot_controls_template(self) -> str:
        """Template for plot controls section"""
        return '''
st.markdown("#### 📈 Plot Controls")
plot_height = st.slider("Plot Height", 300, 800, 500)
plot_theme = st.selectbox(
    "Theme",
    ["plotly", "plotly_white", "plotly_dark", "ggplot2", "seaborn"],
    index=0
)
show_grid = st.checkbox("Show Grid", value=True)
show_legend = st.checkbox("Show Legend", value=True)
'''
    
    def _get_filter_controls_template(self) -> str:
        """Template for filter controls section"""
        return '''
st.markdown("#### 🔍 Filters")
# Dynamic filters will be inserted here
'''
    
    def _get_main_plot_template(self) -> str:
        """Template for main plot area"""
        return '''
st.markdown("### 📊 Visualization")
# Plot code will be inserted here
'''
    
    def _get_data_preview_template(self) -> str:
        """Template for data preview section"""
        return '''
if show_data:
    st.markdown("### 📋 Data Preview")
    st.dataframe(df.head(10), use_container_width=True)

if show_stats:
    st.markdown("### 📈 Statistics")
    col_stats1, col_stats2 = st.columns(2)
    with col_stats1:
        st.metric("Total Rows", len(df))
        st.metric("Total Columns", len(df.columns))
    with col_stats2:
        st.metric("Missing Values", df.isnull().sum().sum())
        st.metric("Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")
'''
    
    def _get_category_filters_template(self) -> str:
        """Template for category filters section"""
        return '''
st.markdown("### 🎯 Category Filters")
# Dynamic category filters will be inserted here
'''
    
    def get_template(self, template_name: str) -> str:
        """Get a specific template by name"""
        return self.templates.get(template_name, self.templates["standard_dashboard"])
    
    def get_widget_template(self, widget_name: str) -> str:
        """Get a specific widget template by name"""
        return self.widget_templates.get(widget_name, "")
    
    def get_layout_config(self, layout_name: str) -> Dict[str, Any]:
        """Get layout configuration by name"""
        return self.layout_configs.get(layout_name, self.layout_configs["standard"])
    
    def list_available_templates(self) -> List[str]:
        """List all available templates"""
        return list(self.templates.keys())
    
    def list_available_widgets(self) -> List[str]:
        """List all available widget templates"""
        return list(self.widget_templates.keys())
    
    def list_available_layouts(self) -> List[str]:
        """List all available layout configurations"""
        return list(self.layout_configs.keys())
