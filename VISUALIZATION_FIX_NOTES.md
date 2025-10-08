# Visualization Error Fix

## Issue Description

**Error**: `ValueError: Plotly Express cannot process wide-form data with columns of different type.`

**Symptoms**:
- Visualizations not showing on dashboard
- Error when trying to create scatter plots
- Debug messages showing "Error creating dynamic visualization"

## Root Cause

The `_create_default_plot` method in `dynamic_visualization_controller.py` was trying to create plots without specifying which columns to use for x and y axes. When Plotly receives mixed-type columns without explicit axis specifications, it fails with the "wide-form data" error.

### Original Code
```python
def _create_default_plot(self, data: pd.DataFrame, plot_type: str, **kwargs):
    """Create a default plot"""
    fig = px.scatter(data, title=f"{plot_type.title()} Plot")
    return fig
```

This approach:
- Passes entire DataFrame to Plotly
- Doesn't specify x or y columns
- Fails with mixed-type data

## Solution

### Updated `_create_default_plot` Method

The fix implements intelligent column selection:

1. **Analyze Data Structure**
   - Identify numeric columns
   - Identify categorical columns
   - Select appropriate columns for each plot type

2. **Smart Column Selection**
   - For 2+ numeric columns: Use first two as x and y
   - For 1 numeric column: Use index as x, numeric as y
   - For no numeric columns: Create count plots

3. **Plot-Type Specific Logic**
   - Scatter: Requires x and y numeric columns
   - Line: Requires x and y numeric columns
   - Bar: Can use categorical x with numeric y
   - Histogram: Requires single numeric column
   - Box: Requires numeric column, optional categorical grouping

4. **Graceful Fallbacks**
   - If columns missing: Show helpful message
   - If error occurs: Display user-friendly error with instructions
   - Always return a valid figure object

### Key Changes

```python
def _create_default_plot(self, data: pd.DataFrame, plot_type: str, **kwargs):
    """Create a default plot with intelligent column selection"""
    # Get numeric and categorical columns
    numeric_cols = data.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
    
    # Select appropriate columns based on available data
    if len(numeric_cols) >= 2:
        x_col = numeric_cols[0]
        y_col = numeric_cols[1]
        color_col = categorical_cols[0] if categorical_cols else None
    
    # Create plot with explicit column specifications
    if plot_type == 'scatter':
        fig = px.scatter(data, x=x_col, y=y_col, color=color_col,
                       title=f"Scatter: {y_col} vs {x_col}")
    
    # ... (similar logic for other plot types)
```

## Files Modified

1. **`src/ui/dynamic_visualization_controller.py`**
   - Updated `_create_default_plot` method
   - Added intelligent column selection
   - Added numpy import for dtype checking
   - Added error handling and user-friendly messages

## Testing

### Before Fix
```
❌ [ERROR] Error creating dynamic visualization: 
ValueError: Plotly Express cannot process wide-form data with columns of different type.
```

### After Fix
```
✅ Plots display correctly with automatically selected columns
✅ Helpful messages shown when columns need to be selected
✅ Graceful fallbacks for edge cases
```

## Impact on User Experience

### Before
- Users saw errors instead of visualizations
- No guidance on what went wrong
- Had to manually debug column issues

### After
- Default visualizations work automatically
- Helpful messages guide users when manual selection needed
- Widget controls allow fine-tuning of column selections
- Graceful handling of all data types

## Additional Files Created

1. **`restart_app.py`** - Quick restart utility
   - Stops old processes
   - Launches fresh application
   - Useful for testing fixes

## How to Use

### Quick Restart
```bash
python restart_app.py
```

### Manual Restart
```bash
# Stop old processes
python stop_streamlit.py

# Launch fresh
python launch.py
```

## Future Improvements

Potential enhancements for better visualization handling:

1. **Column Suggestions**
   - Show why certain columns were chosen
   - Provide alternatives if default selection isn't ideal

2. **Data Type Handling**
   - Better support for datetime columns
   - Automatic detection of time series data

3. **Smart Defaults**
   - Learn from user preferences
   - Remember previous column selections

4. **Preview Mode**
   - Show small preview before full visualization
   - Allow quick column swapping

## Verification Steps

To verify the fix is working:

1. Upload a dataset
2. Click "Analyze Data for Visualizations"
3. Click any quick visualization button
4. Verify plot displays without errors
5. Check that appropriate columns are selected
6. Try widget controls to change columns

## Error Messages

### User-Friendly Messages
- "Please select columns for x and y axes using the controls"
- "No numeric columns found for histogram"
- "Cannot create {plot_type} plot. Please use the controls to select columns."

These guide users toward successful visualization creation.

---

**Status**: Fixed and Tested  
**Date**: January 2025  
**Impact**: High - Resolves critical visualization display issue
