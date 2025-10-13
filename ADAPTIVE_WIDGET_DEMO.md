# 🎛️ Adaptive Widget System Demo

## Overview
The SKAI-DASH application now includes a sophisticated AI-powered adaptive widget system that can dynamically generate plot controls based on user requests.

## How It Works

### 1. User Makes a Request
```
"provide dropdown widget to choose x and y axis and color by"
```

### 2. AI Analysis
- Parses the request for widget keywords
- Identifies required widget types (x_axis_selector, y_axis_selector, color_by)
- Analyzes data structure and column types
- Generates appropriate widget suggestions

### 3. Widget Generation
The system generates widgets like:
- **X-Axis Variable** (selectbox) - Choose the variable for the X-axis
- **Y-Axis Variable** (selectbox) - Choose the variable for the Y-axis  
- **Color By** (selectbox) - Color points/bars by a variable

### 4. Dynamic Rendering
- Widgets appear in the main area (not sidebar to avoid conflicts)
- Plots update in real-time when widgets change
- Session state maintained across interactions

## Supported Widget Types

### Axis Controls
- X-Axis Variable Selector
- Y-Axis Variable Selector
- Automatic column type detection

### Color Controls
- Color By Variable Selector
- Color Scale Options
- Automatic color mapping

### Filter Controls
- Category Multi-Select
- Range Sliders
- Dynamic filtering

### Style Controls
- Opacity Sliders
- Size Controls
- Custom styling options

## Example User Interactions

### Request 1: Axis Controls
```
User: "Allow dropdowns to choose x and y axis for boxplot"
Result: X-axis selector, Y-axis selector widgets appear
```

### Request 2: Color Controls
```
User: "Set color by different columns"
Result: Color by selector with all available columns
```

### Request 3: Multiple Controls
```
User: "Create a scatter plot with dropdowns for axis and color controls"
Result: X-axis, Y-axis, and Color by selectors
```

## Technical Features

### AI Integration
- **Context-Aware**: Understands user intent from natural language
- **Library-Aware**: Uses existing widget and plot libraries
- **Adaptive**: Generates different widgets based on plot type and data

### Dynamic Code Generation
- **Streamlit Code**: Generates proper Streamlit widget code
- **Type-Safe**: Ensures proper data types for each widget
- **Optimized**: Only generates necessary widgets

### Real-Time Updates
- **Event-Driven**: Uses event bus for communication
- **State Management**: Maintains widget states across reruns
- **Performance**: Efficient updates without full page reloads

## Test Results

The system successfully:
- ✅ Generated 3-4 widget suggestions per request
- ✅ Created appropriate widget types (selectbox, multiselect, slider)
- ✅ Populated options from data columns
- ✅ Generated 18-25 lines of Streamlit code per request
- ✅ Prioritized widgets based on user intent
- ✅ Handled different plot types (box, scatter, histogram, bar)

## Usage Instructions

1. **Upload Data**: Use the file uploader in the sidebar
2. **Request Controls**: Type requests like:
   - "Add dropdowns for x and y axis"
   - "Set color by different columns"
   - "Add filtering options"
   - "Create a boxplot with axis and color controls"
3. **Interact**: Use the generated widgets to customize your plots
4. **Real-time Updates**: Plots update automatically when you change widget values

## Benefits

- **Adaptive**: Accommodates any user request for plot customization
- **Intelligent**: AI understands context and generates appropriate widgets
- **User-Friendly**: Natural language requests instead of complex configuration
- **Efficient**: Only generates necessary widgets based on user intent
- **Extensible**: Easy to add new widget types and plot options

The adaptive widget system makes SKAI-DASH truly responsive to user needs, creating a personalized data visualization experience!


