"""
Enhanced Chatbot Sidebar
Interactive chatbot interface with file upload and AI-powered assistance
"""

import streamlit as st
import pandas as pd
import sys
import os
from typing import Dict, Any, List, Optional
from datetime import datetime

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from agents.data_analyzer import LibraryFirstDataAnalyzer
from core.event_bus import event_bus, EventType, Event


class ChatbotSidebar:
    """Enhanced chatbot interface for user interaction"""
    
    def __init__(self, data_analyzer: LibraryFirstDataAnalyzer):
        self.data_analyzer = data_analyzer
        self.initialize_chat_state()
    
    def initialize_chat_state(self):
        """Initialize chatbot state"""
        if 'chat_messages' not in st.session_state:
            st.session_state.chat_messages = []
        if 'current_filename' not in st.session_state:
            st.session_state.current_filename = None
        if 'uploaded_data' not in st.session_state:
            st.session_state.uploaded_data = None
        if 'last_uploaded_filename' not in st.session_state:
            st.session_state.last_uploaded_filename = None
    
    def render_sidebar(self) -> None:
        """Render the enhanced chatbot sidebar"""
        with st.sidebar:
            self.render_header()
            self.render_file_upload()
            self.render_ai_insights_toggle()
            self.render_chat_interface()
            self.render_quick_actions()
            self.render_visualization_suggestions()
    
    def render_ai_insights_toggle(self):
        """Render AI insights toggle (opt-in feature)"""
        with st.expander("🧠 AI Deep Insights (Optional)", expanded=False):
            st.caption("Enable for advanced AI-powered data analysis (uses more AI resources)")
            
            enable_insights = st.checkbox(
                "Enable AI Insights",
                value=False,
                key="enable_ai_insights",
                help="When enabled, AI will provide detailed statistical analysis and recommendations"
            )
            
            if enable_insights and st.session_state.current_data is not None:
                with st.spinner("🔍 AI is analyzing your data deeply..."):
                    insights = self._get_deep_ai_insights()
                    if insights:
                        st.markdown("**AI Insights:**")
                        st.markdown(insights)
                    else:
                        st.info("No additional insights available")
    
    def _get_deep_ai_insights(self):
        """Get deep AI insights (heavy AI usage ~500-1000 tokens)"""
        if not self.data_analyzer or not self.data_analyzer.ai_client:
            return "AI client not available for deep insights"
        
        try:
            df = st.session_state.current_data
            
            # Create comprehensive data summary
            summary = f"""Dataset Analysis:
- Shape: {df.shape[0]} rows x {df.shape[1]} columns
- Columns: {', '.join(df.columns.tolist())}
- Numeric columns: {', '.join(df.select_dtypes(include=['number']).columns.tolist())}
- Categorical columns: {', '.join(df.select_dtypes(include=['object', 'category']).columns.tolist())}
- Missing values: {df.isnull().sum().sum()}
- Memory usage: {df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB

Provide deep insights including:
1. Statistical anomalies or patterns
2. Correlation insights
3. Data quality observations
4. Recommended next analysis steps
Keep response under 300 words."""
            
            insights = self.data_analyzer.ai_client.analyze_data(summary)
            return insights
            
        except Exception as e:
            return f"Error getting AI insights: {e}"
    
    def render_header(self):
        """Render chatbot header"""
        st.markdown("""
        <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 1rem; border-radius: 0.5rem; margin-bottom: 1rem; text-align: center;">
            <h3 style="color: white; margin: 0;">🤖 AI Assistant</h3>
            <p style="color: white; margin: 0.5rem 0 0 0; font-size: 0.9rem;">
                Your Data Visualization Companion
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_file_upload(self):
        """Render file upload section"""
        st.markdown("### 📁 Upload Data")
        
        uploaded_file = st.file_uploader(
            "Choose a CSV or Excel file",
            type=['csv', 'xlsx', 'xls'],
            help="Upload your optical engineering data for analysis and visualization"
        )
        
        if uploaded_file is not None:
            self.handle_file_upload(uploaded_file)
    
    def handle_file_upload(self, uploaded_file) -> None:
        """Handle uploaded file and process data"""
        try:
            # Check if this is the same file as before
            if uploaded_file.name == st.session_state.last_uploaded_filename:
                return
            
            # Determine file type and read data
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(uploaded_file)
            else:
                st.error("Unsupported file format. Please upload CSV or Excel files.")
                return
            
            # Publish data uploaded event
            
            event_bus.publish_sync(
                EventType.DATA_UPLOADED,
                {
                    'data': df,
                    'filename': uploaded_file.name,
                    'file_size': len(df),
                    'columns': list(df.columns)
                },
                'chatbot_sidebar'
            )
            
            # Track the uploaded filename
            st.session_state.last_uploaded_filename = uploaded_file.name
            
            
            # Analyze the data
            with st.spinner("🔍 Analyzing your data..."):
                analysis_result = self.data_analyzer.analyze_dataset(df, uploaded_file.name)
                
                # Publish analysis completed event
                event_bus.publish_sync(
                    EventType.ANALYSIS_COMPLETED,
                    {
                        'analysis': analysis_result,
                        'filename': uploaded_file.name
                    },
                    'chatbot_sidebar'
                )
            
            # Add success message to chat
            self.add_chat_message(
                "assistant",
                f"✅ **Data uploaded successfully!**\n\n"
                f"📊 **File:** {uploaded_file.name}\n"
                f"📏 **Shape:** {df.shape[0]} rows, {df.shape[1]} columns\n"
                f"🎯 **Detected Pattern:** {analysis_result['data_classification']['pattern_match'].get('best_match', 'Unknown')}\n"
                f"💡 **Ready for visualization!** What would you like to explore?"
            )
            
            st.success(f"✅ Data loaded: {df.shape[0]} rows, {df.shape[1]} columns")
            
        except Exception as e:
            error_msg = f"❌ Error loading file: {str(e)}"
            st.error(error_msg)
            self.add_chat_message("assistant", error_msg)
    
    def render_chat_interface(self):
        """Render chat interface"""
        st.markdown("### 💬 Chat with AI")
        
        # Display chat history
        self.display_chat_history()
        
        # Chat input
        user_input = st.text_input(
            "Ask me anything about your data...",
            placeholder="e.g., 'What visualizations would work best for this data?'",
            key="chat_input"
        )
        
        # Send button
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Send", type="primary", use_container_width=True):
                if user_input:
                    self.process_user_message(user_input)
                    st.rerun()
        
        with col2:
            if st.button("Clear Chat", use_container_width=True):
                st.session_state.chat_messages = []
                st.rerun()
    
    def display_chat_history(self):
        """Display chat message history"""
        chat_container = st.container()
        
        with chat_container:
            for message in st.session_state.chat_messages[-10:]:  # Show last 10 messages
                if message["role"] == "user":
                    st.markdown(f"""
                    <div style="background-color: #f0f2f6; padding: 0.5rem; 
                                border-radius: 0.5rem; margin: 0.5rem 0; text-align: right;">
                        <strong>You:</strong> {message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="background-color: #e8f4fd; padding: 0.5rem; 
                                border-radius: 0.5rem; margin: 0.5rem 0;">
                        <strong>🤖 AI:</strong> {message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
    
    def add_chat_message(self, role: str, content: str):
        """Add message to chat history"""
        st.session_state.chat_messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def process_user_message(self, message: str) -> None:
        """Process user message and generate response"""
        # Add user message to chat
        self.add_chat_message("user", message)
        
        # Check if data is loaded
        if st.session_state.current_data is None:
            response = self.get_no_data_response(message)
        else:
            response = self.get_data_response(message)
        
        # Add AI response to chat
        self.add_chat_message("assistant", response)
    
    def get_no_data_response(self, message: str) -> str:
        """Get response when no data is loaded"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["upload", "file", "data", "csv", "excel"]):
            return """
            📁 **To upload data:**
            1. Use the file uploader above
            2. Supported formats: CSV, Excel (.xlsx, .xls)
            3. Once uploaded, I'll analyze your data and suggest visualizations
            
            💡 **Tip:** I work best with optical engineering data like spectrum analyzer, oscilloscope, or device measurements!
            """
        elif any(word in message_lower for word in ["help", "what", "how"]):
            return """
            🚀 **How I can help:**
            
            📊 **Data Analysis:**
            - Upload your CSV/Excel files
            - Get automatic data classification
            - Receive visualization suggestions
            
            📈 **Visualization:**
            - Interactive plots with Plotly
            - Professional dashboard templates
            - Smart filtering and controls
            
            🔍 **Optical Engineering Focus:**
            - Spectrum analyzer data
            - Oscilloscope measurements
            - Device characterization
            - Test results and quality metrics
            
            **Ready to start?** Upload your data above!
            """
        else:
            return """
            👋 Hi! I'm your AI assistant for data visualization.
            
            To get started, please upload a data file using the uploader above.
            I can help you analyze and visualize your optical engineering data!
            
            💬 **Ask me:**
            - "What data formats do you support?"
            - "How do I upload my data?"
            - "What can you help me with?"
            """
    
    def get_data_response(self, message: str) -> str:
        """Get response when data is loaded"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["visualization", "plot", "chart", "graph"]):
            return self.get_visualization_suggestions()
        elif any(word in message_lower for word in ["dropdown", "widget", "control", "axis", "color", "filter"]):
            return self.handle_widget_request(message)
        elif any(word in message_lower for word in ["analyze", "analysis", "insights", "pattern"]):
            return self.get_analysis_insights()
        elif any(word in message_lower for word in ["filter", "subset", "select"]):
            return self.get_filtering_help()
        elif any(word in message_lower for word in ["export", "download", "save"]):
            return self.get_export_help()
        elif any(word in message_lower for word in ["dashboard", "create", "generate"]):
            return self.trigger_dashboard_creation()
        else:
            return self.get_general_data_response(message)
    
    def get_visualization_suggestions(self) -> str:
        """Get visualization suggestions based on current data"""
        # Check if we have data but no analysis - trigger analysis
        if st.session_state.current_data is not None and st.session_state.current_analysis is None:
            # Trigger analysis
            with st.spinner("🔍 Analyzing data for visualization suggestions..."):
                analysis_result = self.data_analyzer.analyze_dataset(
                    st.session_state.current_data, 
                    st.session_state.current_filename or "uploaded_data"
                )
                st.session_state.current_analysis = analysis_result
            
            # Force a rerun to update the interface
            st.rerun()
        
        # Now check for analysis results
        if st.session_state.current_analysis:
            suggestions = st.session_state.current_analysis['data_classification'].get('visualization_suggestions', [])
            
            response = "📊 **Recommended Visualizations:**\n\n"
            
            for i, suggestion in enumerate(suggestions[:3], 1):
                response += f"{i}. **{suggestion['plot_type'].title()}** - {suggestion['reason']}\n"
            
            response += "\n💡 **To create a visualization:**\n"
            response += "- Click on the visualization type below\n"
            response += "- Or ask me: 'Create a [plot type] chart'\n"
            
            return response
        else:
            return "📊 I can suggest visualizations once your data is analyzed. Please wait a moment..."
    
    def trigger_dashboard_creation(self) -> str:
        """Trigger dashboard creation"""
        # Check if we have data but no analysis - trigger analysis first
        if st.session_state.current_data is not None and st.session_state.current_analysis is None:
            # Trigger analysis
            with st.spinner("🔍 Analyzing data for dashboard creation..."):
                analysis_result = self.data_analyzer.analyze_dataset(
                    st.session_state.current_data, 
                    st.session_state.current_filename or "uploaded_data"
                )
                st.session_state.current_analysis = analysis_result
            
            # Force a rerun to update the interface
            st.rerun()
        
        # Now trigger dashboard creation
        if hasattr(st.session_state, 'current_data') and st.session_state.current_data is not None:
            # Publish dashboard request event
            event_bus.publish_sync(
                EventType.DASHBOARD_REQUESTED,
                {
                    'data': st.session_state.current_data,
                    'analysis': getattr(st.session_state, 'current_analysis', {}),
                    'timestamp': datetime.now().isoformat()
                },
                'chatbot_sidebar'
            )
            
            return """
            🎨 **Creating your dashboard...**
            
            I'm generating a custom interactive dashboard based on your data analysis.
            This will include:
            - Interactive visualizations
            - Data filtering controls
            - Professional styling
            - Export capabilities
            
            Please wait while I create your dashboard!
            """
        else:
            return "🎨 I can create a dashboard once your data is analyzed. Please upload data first."
    
    def handle_widget_request(self, message: str) -> str:
        """Handle requests for widget controls"""
        message_lower = message.lower()
        
        # Determine plot type from context
        plot_type = "box"  # Default, could be enhanced with context analysis
        
        if hasattr(st.session_state, 'current_visualization') and st.session_state.current_visualization:
            plot_type = st.session_state.current_visualization.get('type', 'box')
        
        # Extract specific widget requests
        if any(word in message_lower for word in ["x axis", "x-axis", "x variable"]):
            widget_type = "x_axis_selector"
        elif any(word in message_lower for word in ["y axis", "y-axis", "y variable"]):
            widget_type = "y_axis_selector"
        elif any(word in message_lower for word in ["color", "colour", "color by"]):
            widget_type = "color_by"
        else:
            widget_type = "multiple"
        
        # Create visualization with widget controls
        if hasattr(st.session_state, 'current_data') and st.session_state.current_data is not None:
            self.create_visualization(plot_type, message)
            
            return f"""
            🎛️ **Adding Widget Controls**
            
            I'm creating a {plot_type} plot with interactive controls based on your request:
            "{message}"
            
            You'll be able to:
            - Choose X and Y axis variables
            - Set color by different columns
            - Filter and customize the visualization
            
            The controls will appear in the sidebar!
            """
        else:
            return "🎛️ I can add widget controls once your data is loaded. Please upload data first."
    
    def get_analysis_insights(self) -> str:
        """Get analysis insights"""
        # Check if we have data but no analysis - trigger analysis
        if st.session_state.current_data is not None and st.session_state.current_analysis is None:
            # Trigger analysis
            with st.spinner("🔍 Analyzing data for insights..."):
                analysis_result = self.data_analyzer.analyze_dataset(
                    st.session_state.current_data, 
                    st.session_state.current_filename or "uploaded_data"
                )
                st.session_state.current_analysis = analysis_result
            
            # Force a rerun to update the interface
            st.rerun()
        
        # Now check for analysis results
        if st.session_state.current_analysis:
            analysis = st.session_state.current_analysis
            classification = analysis['data_classification']
            
            response = "🔍 **Data Analysis Insights:**\n\n"
            
            # Pattern match
            pattern_match = classification.get('pattern_match', {})
            if pattern_match:
                response += f"🎯 **Data Type:** {pattern_match.get('best_match', 'Unknown')}\n"
                response += f"📊 **Confidence:** {pattern_match.get('match_score', 0):.1%}\n\n"
            
            # Data quality
            quality = classification.get('quality_assessment', {})
            if quality:
                response += f"✅ **Data Quality:** {quality.get('quality_score', 0):.1%}\n"
                response += f"📈 **Missing Data:** {quality.get('missing_data_percentage', 0):.1f}%\n\n"
            
            # AI insights
            ai_insights = analysis.get('ai_insights', '')
            if ai_insights and ai_insights != "Standard library-based analysis complete.":
                response += f"🤖 **AI Insights:**\n{ai_insights}\n"
            
            return response
        else:
            return "🔍 Analysis results will appear here once your data is processed."
    
    def get_filtering_help(self) -> str:
        """Get help with data filtering"""
        return """
        🔍 **Data Filtering Options:**
        
        📊 **Available Filters:**
        - Categorical columns: Multi-select dropdowns
        - Numeric columns: Range sliders
        - Date columns: Date range pickers
        
        💡 **Filter Tips:**
        - Filters are automatically generated based on your data
        - Use multiple filters to narrow down your data
        - Clear filters to see all data again
        
        🎯 **Current Data Columns:**
        """ + self.get_column_info()
    
    def get_export_help(self) -> str:
        """Get help with data export"""
        return """
        💾 **Export Options:**
        
        📊 **Data Export:**
        - Download filtered data as CSV
        - Export visualization as PNG/HTML
        - Save dashboard configuration
        
        📈 **Visualization Export:**
        - High-resolution PNG images
        - Interactive HTML files
        - Shareable dashboard links
        
        💡 **Use the controls in the main dashboard to export your data and visualizations!**
        """
    
    def get_general_data_response(self, message: str) -> str:
        """Get general response for data-related questions"""
        df = st.session_state.current_data
        
        response = f"""
        📊 **Your Data Summary:**
        - **File:** {st.session_state.current_filename}
        - **Rows:** {len(df):,}
        - **Columns:** {len(df.columns)}
        - **Size:** {df.memory_usage(deep=True).sum() / 1024:.1f} KB
        
        💬 **What would you like to do?**
        - "Show me visualization suggestions"
        - "Analyze this data"
        - "Help me filter the data"
        - "Export options"
        """
        
        return response
    
    def get_column_info(self) -> str:
        """Get information about data columns"""
        if st.session_state.current_data is not None:
            df = st.session_state.current_data
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
            
            response = f"- **Numeric:** {', '.join(numeric_cols[:5])}"
            if len(numeric_cols) > 5:
                response += f" (+{len(numeric_cols)-5} more)"
            
            response += f"\n- **Categorical:** {', '.join(categorical_cols[:3])}"
            if len(categorical_cols) > 3:
                response += f" (+{len(categorical_cols)-3} more)"
            
            return response
        return "No data loaded"
    
    def render_quick_actions(self):
        """Render quick action buttons"""
        st.markdown("### ⚡ Quick Actions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 Analyze Data", use_container_width=True):
                if st.session_state.current_data is not None:
                    self.process_user_message("Analyze this data")
                else:
                    st.warning("Please upload data first")
        
        with col2:
            if st.button("📈 Visualizations", use_container_width=True):
                if st.session_state.current_data is not None:
                    self.process_user_message("Show me visualization suggestions")
                else:
                    st.warning("Please upload data first")
        
        if st.button("🔄 Reset Session", use_container_width=True):
            self.reset_session()
    
    def reset_session(self):
        """Reset the entire session"""
        st.session_state.current_data = None
        st.session_state.current_analysis = None
        st.session_state.current_visualization = None
        st.session_state.chat_messages = []
        st.session_state.current_filename = None
        st.rerun()
    
    def render_visualization_suggestions(self):
        """Render visualization suggestion buttons"""
        if st.session_state.current_data is not None:
            # Check if we need to trigger analysis
            if st.session_state.current_analysis is None:
                if st.button("🔍 Analyze Data for Visualizations", use_container_width=True):
                    with st.spinner("🔍 Analyzing data..."):
                        analysis_result = self.data_analyzer.analyze_dataset(
                            st.session_state.current_data, 
                            st.session_state.current_filename or "uploaded_data"
                        )
                        st.session_state.current_analysis = analysis_result
                    st.rerun()
            else:
                st.markdown("### 📊 Quick Visualizations")
                
                suggestions = st.session_state.current_analysis['data_classification'].get('visualization_suggestions', [])
                
                for suggestion in suggestions[:3]:
                    plot_type = suggestion['plot_type']
                    if st.button(f"📈 {plot_type.title()}", use_container_width=True):
                        self.create_visualization(plot_type)
    
    def create_visualization(self, plot_type: str, user_request: str = None):
        """Create visualization based on plot type"""
        
        if hasattr(st.session_state, 'current_data') and st.session_state.current_data is not None:
            # Publish visualization request event
            event_bus.publish_sync(
                EventType.VISUALIZATION_REQUESTED,
                {
                    'plot_type': plot_type,
                    'data': st.session_state.current_data,
                    'user_request': user_request or f"Create a {plot_type} plot",
                    'timestamp': datetime.now().isoformat()
                },
                'chatbot_sidebar'
            )
            
            
            # Add message to chat
            request_text = f" with custom controls" if user_request and any(word in user_request.lower() for word in ["dropdown", "widget", "control", "axis", "color"]) else ""
            self.add_chat_message(
                "assistant",
                f"🎨 Creating {plot_type} visualization{request_text} for your data...\n\n"
                f"📊 The visualization will appear in the main dashboard area with interactive controls."
            )
            
            st.rerun()
        else:
            self.add_chat_message(
                "assistant",
                "❌ No data available. Please upload data first."
            )

