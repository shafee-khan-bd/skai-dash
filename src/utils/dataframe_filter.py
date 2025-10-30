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

    # Carefully convert datetime-like columns only when they really look like dates
    for col in df.columns:
        series = df[col]
        # If already datetime, normalize tz
        if is_datetime64_any_dtype(series):
            df[col] = series.dt.tz_localize(None)
            continue

        # For object dtype, attempt conversion only if a strong majority parses
        if is_object_dtype(series):
            non_null_sample = series.dropna()
            # Limit sample size for speed
            sample = non_null_sample.head(200)
            parse_ratio = 0.0
            if not sample.empty:
                try:
                    parsed = pd.to_datetime(sample, format='mixed', errors='coerce')
                    parse_ratio = parsed.notna().mean()
                except Exception:
                    parse_ratio = 0.0

            # Convert only if at least 60% of sample parses to datetime
            if parse_ratio >= 0.6:
                try:
                    df[col] = pd.to_datetime(series, format='mixed', errors='coerce')
                    df[col] = df[col].dt.tz_localize(None)
                    continue
                except Exception:
                    # Fall back to original if conversion fails
                    df[col] = series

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
            
            if is_categorical_dtype(df[column]) or df[column].nunique(dropna=True) < 20 or is_object_dtype(df[column]):
                # Categorical-like filter (object/categorical/low-cardinality)
                col_series = df[column]
                # Identify special values
                has_nulls = col_series.isna().any()
                has_empty = (col_series.astype(str) == "").any()

                # Build options excluding nulls/empties, then append placeholders
                unique_vals = pd.unique(col_series.dropna())
                # Keep original types for exact matching
                options = list(unique_vals)
                # Append placeholders if present
                NULL_TOKEN = "<NULL>"
                EMPTY_TOKEN = "<EMPTY>"
                if has_empty:
                    options.append(EMPTY_TOKEN)
                if has_nulls:
                    options.append(NULL_TOKEN)

                # Defaults select everything present
                default_vals = list(unique_vals)
                if has_empty:
                    default_vals.append(EMPTY_TOKEN)
                if has_nulls:
                    default_vals.append(NULL_TOKEN)

                user_cat_input = right.multiselect(
                    f"Values for {column}",
                    options,
                    default=default_vals,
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
            # Handle special tokens for null/empty values
            NULL_TOKEN = "<NULL>"
            EMPTY_TOKEN = "<EMPTY>"
            selected = set(filter_value)
            # Split selection into actual values and tokens
            include_null = NULL_TOKEN in selected
            include_empty = EMPTY_TOKEN in selected
            actual_values = [v for v in filter_value if v not in (NULL_TOKEN, EMPTY_TOKEN)]

            mask = pd.Series(False, index=filtered_df.index)
            if actual_values:
                mask = mask | filtered_df[column].isin(actual_values)
            if include_null:
                mask = mask | filtered_df[column].isna()
            if include_empty:
                mask = mask | (filtered_df[column].astype(str) == "")
            filtered_df = filtered_df[mask]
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
