#!/usr/bin/env python3
"""
Dynamic DataFrame Filter Component
Inspired by: https://github.com/tylerjrichards/st-filter-dataframe

Provides interactive filtering UI for pandas DataFrames in Streamlit
"""

import streamlit as st
import pandas as pd
from pandas.api.types import (
    is_categorical_dtype,
    is_datetime64_any_dtype,
    is_numeric_dtype,
    is_object_dtype,
)

def filter_dataframe(df: pd.DataFrame, key_suffix: str = "") -> pd.DataFrame:
    """
    Adds a UI on top of a dataframe to let viewers filter columns

    Args:
        df (pd.DataFrame): Original dataframe
        key_suffix (str): Unique key suffix to avoid widget conflicts

    Returns:
        pd.DataFrame: Filtered dataframe
    """
    modify = st.checkbox(f"🔍 Add filters", key=f"filter_checkbox{key_suffix}")

    if not modify:
        return df

    df = df.copy()

    # Try to convert datetimes into standard format (datetime, no timezone)
    for col in df.columns:
        if is_object_dtype(df[col]):
            try:
                # Try to infer datetime with common formats, suppress warnings
                df[col] = pd.to_datetime(df[col], format='mixed', errors='coerce')
            except Exception:
                pass

        if is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.tz_localize(None)

    modification_container = st.container()

    with modification_container:
        to_filter_columns = st.multiselect(
            "Filter on columns",
            df.columns,
            key=f"filter_cols{key_suffix}"
        )
        
        filters = {}
        
        for column in to_filter_columns:
            left, right = st.columns((1, 20))
            
            # Render different filter widget based on column type
            left.write("↳")
            
            if is_categorical_dtype(df[column]) or df[column].nunique() < 10:
                # Categorical filter
                user_cat_input = right.multiselect(
                    f"Values for {column}",
                    df[column].unique(),
                    default=list(df[column].unique()),
                    key=f"{column}{key_suffix}_cat"
                )
                filters[column] = ('categorical', user_cat_input)
                
            elif is_numeric_dtype(df[column]):
                # Numeric range filter
                _min = float(df[column].min())
                _max = float(df[column].max())
                
                step = (_max - _min) / 100 if _max != _min else 0.01
                
                user_num_input = right.slider(
                    f"Values for {column}",
                    min_value=_min,
                    max_value=_max,
                    value=(_min, _max),
                    step=step,
                    key=f"{column}{key_suffix}_num"
                )
                filters[column] = ('numeric', user_num_input)
                
            elif is_datetime64_any_dtype(df[column]):
                # Date filter
                user_date_input = right.date_input(
                    f"Values for {column}",
                    value=(
                        df[column].min(),
                        df[column].max(),
                    ),
                    key=f"{column}{key_suffix}_date"
                )
                
                if len(user_date_input) == 2:
                    user_date_input = tuple(map(pd.to_datetime, user_date_input))
                    start_date, end_date = user_date_input
                    filters[column] = ('datetime', (start_date, end_date))
                    
            else:
                # Text search filter
                user_text_input = right.text_input(
                    f"Search in {column}",
                    key=f"{column}{key_suffix}_text"
                )
                if user_text_input:
                    filters[column] = ('text', user_text_input)
    
    # Apply filters
    filtered_df = df.copy()
    
    for column, (filter_type, filter_value) in filters.items():
        if filter_type == 'categorical':
            filtered_df = filtered_df[filtered_df[column].isin(filter_value)]
        elif filter_type == 'numeric':
            filtered_df = filtered_df[filtered_df[column].between(*filter_value)]
        elif filter_type == 'datetime':
            start_date, end_date = filter_value
            filtered_df = filtered_df[
                (filtered_df[column] >= start_date) & 
                (filtered_df[column] <= end_date)
            ]
        elif filter_type == 'text':
            filtered_df = filtered_df[
                filtered_df[column].astype(str).str.contains(filter_value, case=False, na=False)
            ]
    
    # Show filter results
    if len(filtered_df) != len(df):
        st.caption(f"✅ Filtered: {len(filtered_df)} / {len(df)} rows")
        
        # Store filtered data in session state
        st.session_state.filtered_data = filtered_df
        st.session_state.data_was_filtered = True
    else:
        st.session_state.filtered_data = None
        st.session_state.data_was_filtered = False
    
    return filtered_df
