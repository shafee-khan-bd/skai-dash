#!/usr/bin/env python3
"""
Debug Panel for SKAI-DASH
Shows real-time debugging information
"""

import streamlit as st
import pandas as pd
from typing import Dict, Any
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.event_bus import event_bus, EventType

class DebugPanel:
    """Debug panel for monitoring application state"""
    
    def __init__(self):
        pass
    
    def render_debug_panel(self):
        """Render the debug panel"""
        with st.expander("🐛 Debug Information", expanded=False):
            st.markdown("### 🔍 Session State")
            
            # Show key session state variables
            session_vars = [
                'current_data', 'current_analysis', 'current_visualization', 
                'generated_dashboard', 'dashboard_code', 'visualization_suggestions',
                'chat_messages', 'current_filename'
            ]
            
            for var in session_vars:
                if hasattr(st.session_state, var):
                    value = getattr(st.session_state, var)
                    if value is not None:
                        if var == 'current_data' and hasattr(value, 'shape'):
                            st.write(f"**{var}**: DataFrame {value.shape}")
                        elif var == 'chat_messages':
                            st.write(f"**{var}**: {len(value)} messages")
                        else:
                            st.write(f"**{var}**: {type(value).__name__} (exists)")
                    else:
                        st.write(f"**{var}**: None")
                else:
                    st.write(f"**{var}**: Not in session state")
            
            st.markdown("### 📡 Event History")
            recent_events = event_bus.get_recent_events(limit=10)
            
            if recent_events:
                for event in recent_events:
                    st.write(f"**{event.event_type.value}** ({event.source}) - {event.timestamp}")
            else:
                st.write("No recent events")
            
            st.markdown("### 🔧 Quick Actions")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("Clear Session"):
                    # Clear all session state
                    for key in list(st.session_state.keys()):
                        del st.session_state[key]
                    st.rerun()
            
            with col2:
                if st.button("Test Event"):
                    event_bus.publish_sync(
                        EventType.USER_ACTION,
                        {'action': 'debug_test', 'message': 'Debug test event'},
                        'debug_panel'
                    )
                    st.success("Test event published!")
            
            with col3:
                if st.button("Show Data Info"):
                    if hasattr(st.session_state, 'current_data') and st.session_state.current_data is not None:
                        df = st.session_state.current_data
                        st.write(f"Shape: {df.shape}")
                        st.write(f"Columns: {list(df.columns)}")
                        st.write(f"Dtypes: {df.dtypes.to_dict()}")
                    else:
                        st.warning("No data available")
    
    def render_data_preview(self):
        """Render a data preview with debug info"""
        if hasattr(st.session_state, 'current_data') and st.session_state.current_data is not None:
            st.markdown("### 📋 Data Preview")
            
            df = st.session_state.current_data
            
            # Show basic info
            st.write(f"**Shape:** {df.shape[0]} rows × {df.shape[1]} columns")
            st.write(f"**Memory Usage:** {df.memory_usage(deep=True).sum() / 1024:.2f} KB")
            
            # Show first few rows
            st.dataframe(df.head(10), use_container_width=True)
            
            # Show column info
            with st.expander("Column Information"):
                col_info = []
                for col in df.columns:
                    col_info.append({
                        'Column': col,
                        'Type': str(df[col].dtype),
                        'Non-Null': df[col].count(),
                        'Null': df[col].isnull().sum(),
                        'Unique': df[col].nunique()
                    })
                
                st.dataframe(pd.DataFrame(col_info), use_container_width=True)
        else:
            st.info("No data loaded. Upload a file to see data preview.")
