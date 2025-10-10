# AI Recommendation Flow - Detailed Explanation

## 🤖 **How AI Recommendation Works**

---

## 📊 **Current Implementation**

### **Step 1: Data Summary Creation**

**When**: User uploads a file

**What happens**:
```python
def _create_data_summary(df, domain):
    summary = {
        "columns": {},
        "shape": [100, 5],  # rows, columns
        "domain": "optical_measurements"
    }
    
    # For each column, extract minimal info
    for col in df.columns:
        if numeric:
            summary["columns"][col] = {
                "type": "float64",
                "range": [400.0, 700.0],
                "mean": 550.0,
                "null_count": 0
            }
        elif categorical:
            summary["columns"][col] = {
                "type": "object",
                "unique_values": ["A", "B", "C"],  # if <= 10 unique
                # OR
                "unique_count": 25,  # if > 10 unique
                "null_count": 0
            }
```

**Example Input Data**:
```
wavelength: float64 [400-700], mean=550
power: float64 [0.5-10.2], mean=5.3
device_type: object, unique_values=['A', 'B', 'C']
temperature: float64 [20-50], mean=35
```

**Result**: Minimal summary (~50-100 tokens)

---

### **Step 2: AI Prompt Construction**

**Current Prompt Template**:
```
Data: 100 rows, 4 columns
Domain: optical_measurements
Columns: wavelength: float64 [400.00 to 700.00], power: float64 [0.50 to 10.20], device_type: categorical (3 values), temperature: float64 [20.00 to 50.00]

Available plots: scatter, line, bar, histogram, box, violin, heatmap, pie, area, density_heatmap, scatter_3d, surface, parallel_coordinates, parallel_categories, sunburst

Recommend top 3 plot types. For each, specify:
1. plot_type (from available plots)
2. x_axis column
3. y_axis column  
4. color_by column (optional)
5. reasoning (one sentence)

Format as JSON array:
[{"plot_type": "scatter", "x_axis": "col1", "y_axis": "col2", "color_by": "col3", "reasoning": "Shows relationship..."}]
```

**Token Count**: ~100-150 tokens

**AI Settings**:
- Temperature: 0.3 (focused, deterministic)
- Max tokens: 400 (allows 3 recommendations + reasoning)
- Context: "You are a data visualization expert. Provide concise plot recommendations."

---

### **Step 3: AI Response**

**Expected AI Response**:
```json
[
  {
    "plot_type": "scatter",
    "x_axis": "wavelength",
    "y_axis": "power",
    "color_by": "temperature",
    "reasoning": "Shows power-wavelength relationship with thermal effects visible"
  },
  {
    "plot_type": "line",
    "x_axis": "wavelength",
    "y_axis": "power",
    "color_by": "device_type",
    "reasoning": "Reveals power trends across wavelength spectrum by device"
  },
  {
    "plot_type": "box",
    "x_axis": "device_type",
    "y_axis": "power",
    "color_by": null,
    "reasoning": "Compares power distribution across different device types"
  }
]
```

**Token Count**: ~150-250 tokens

**Total Round Trip**: ~250-400 tokens

---

### **Step 4: Response Post-Processing**

**Current Method**: `_parse_ai_response()`

**What it does**:
```python
def _parse_ai_response(response, data_summary):
    # 1. Extract JSON from AI response
    # AI might return: "Here are my recommendations: [...]"
    # We need to find the [...] part
    
    response = response.strip()
    start_idx = response.find('[')
    end_idx = response.rfind(']') + 1
    json_str = response[start_idx:end_idx]
    
    # 2. Parse JSON
    suggestions = json.loads(json_str)
    
    # 3. Convert to PlotRecommendation objects
    recommendations = []
    for i, sug in enumerate(suggestions):
        rec = PlotRecommendation(
            plot_type=sug.get('plot_type', 'scatter'),
            x_axis=sug.get('x_axis'),
            y_axis=sug.get('y_axis'),
            color_by=sug.get('color_by'),
            size_by=sug.get('size_by'),
            grouping=sug.get('grouping'),
            confidence=0.9 - (i * 0.15),  # 90%, 75%, 60%
            reasoning=sug.get('reasoning', 'AI suggested'),
            plot_options=sug.get('options', {})
        )
        recommendations.append(rec)
    
    return recommendations
```

**Handles**:
- ✅ AI response with extra text
- ✅ Malformed JSON (falls back to rules)
- ✅ Missing fields (uses defaults)
- ✅ Confidence scoring (first = highest)

---

### **Step 5: Fallback to Rules (if AI fails)**

**When AI unavailable/fails**:
```python
def _get_rule_based_recommendations(df, domain):
    numeric = df.select_dtypes(include=['number']).columns
    categorical = df.select_dtypes(include=['object']).columns
    
    recommendations = []
    
    # Rule 1: 2+ numeric → scatter
    if len(numeric) >= 2:
        rec = PlotRecommendation(
            plot_type="scatter",
            x_axis=numeric[0],
            y_axis=numeric[1],
            color_by=categorical[0] if categorical else None,
            confidence=0.9,
            reasoning=f"Shows relationship between {numeric[0]} and {numeric[1]}"
        )
        recommendations.append(rec)
    
    # Rule 2: 2+ numeric → line
    # Rule 3: 1+ numeric + categorical → box
    # etc.
    
    return recommendations[:3]
```

**Token Count**: 0 (no AI used)

---

## 🎯 **Proposed Enhancement (JSON-Driven)**

### **What Will Change**

#### **1. Prompt Will Include ALL Plots from JSON**

**Current** (hardcoded):
```python
available_plots = ["scatter", "line", "bar", ...]  # Only 5 listed
```

**Proposed** (from JSON):
```python
# Load from plot_library.json
all_plots = plot_library.get_all_plot_metadata()

# Include descriptions in prompt
plot_list = "\n".join([
    f"- {name}: {config['description']}"
    for name, config in all_plots.items()
])

prompt = f"""...
Available plots (18 types):
{plot_list}

Recommend top 3...
"""
```

**Benefit**: AI can suggest heatmap, 3D plots, hierarchical plots, etc.

---

#### **2. Enhanced Prompt with Plot Capabilities**

**Proposed Prompt**:
```
Data: 100 rows, 4 columns
Domain: optical_measurements
Columns: wavelength: float64 [400-700], power: float64 [0.5-10.2], device_type: categorical (3), temperature: float64 [20-50]

Available plots (18 types):
- scatter: Scatter plot for comparing two numeric variables (best for: correlations, relationships)
- line: Line chart for showing trends (best for: time_series, trends)
- heatmap: Heatmap for correlation matrices (best for: correlations, patterns)
- scatter_3d: 3D scatter for three variables (best for: 3d_relationships, spatial_data)
- box: Box plot for distributions (best for: distributions, quartiles, outliers)
- ... (all 18 plots with descriptions)

Recommend top 3 plot types. For each:
1. plot_type (MUST be from available list above)
2. x_axis (column name)
3. y_axis (column name, if required)
4. color_by (column name, optional)
5. size_by (column name, optional - for scatter only)
6. reasoning (one sentence why this plot fits the data)

IMPORTANT: Choose plot_type from the available list. Consider:
- Data domain: {domain}
- Number of numeric columns: {len(numeric_cols)}
- Number of categorical columns: {len(categorical_cols)}
- Data patterns: {detected_patterns}

Format as valid JSON array:
[
  {{
    "plot_type": "scatter",
    "x_axis": "wavelength",
    "y_axis": "power",
    "color_by": "temperature",
    "size_by": null,
    "reasoning": "Shows power-wavelength relationship with thermal effects"
  }}
]
```

**Token Estimate**: ~200-250 tokens (more comprehensive)

---

#### **3. Post-Processing with Validation**

**Proposed Enhanced Parsing**:
```python
def _parse_ai_response(response, data_summary):
    try:
        # Extract JSON (same as current)
        response = response.strip()
        start_idx = response.find('[')
        end_idx = response.rfind(']') + 1
        json_str = response[start_idx:end_idx]
        suggestions = json.loads(json_str)
        
        recommendations = []
        for i, sug in enumerate(suggestions):
            # VALIDATION 1: Check plot_type exists in JSON library
            plot_type = sug.get('plot_type', 'scatter')
            if not self.plot_library.is_valid_plot_type(plot_type):
                print(f"[WARNING] AI suggested invalid plot: {plot_type}, using fallback")
                plot_type = "scatter"  # fallback
            
            # VALIDATION 2: Check columns exist in dataframe
            x_axis = sug.get('x_axis')
            y_axis = sug.get('y_axis')
            columns = list(data_summary["columns"].keys())
            
            if x_axis and x_axis not in columns:
                print(f"[WARNING] AI suggested non-existent column: {x_axis}")
                x_axis = columns[0] if columns else None
            
            if y_axis and y_axis not in columns:
                print(f"[WARNING] AI suggested non-existent column: {y_axis}")
                y_axis = columns[1] if len(columns) > 1 else columns[0]
            
            # VALIDATION 3: Check parameter compatibility
            # e.g., y_axis must be numeric for most plots
            plot_config = self.plot_library.get_plot_config(plot_type)
            y_requirement = plot_config["data_requirements"].get("y")
            if y_requirement == "numeric":
                numeric_cols = [c for c, info in data_summary["columns"].items() 
                               if "range" in info]
                if y_axis and y_axis not in numeric_cols:
                    y_axis = numeric_cols[0] if numeric_cols else None
            
            # Create validated recommendation
            rec = PlotRecommendation(
                plot_type=plot_type,
                x_axis=x_axis,
                y_axis=y_axis,
                color_by=sug.get('color_by'),
                size_by=sug.get('size_by'),
                confidence=0.95 - (i * 0.10),  # 95%, 85%, 75%
                reasoning=sug.get('reasoning', 'AI recommended'),
                plot_options=sug.get('options', {})
            )
            recommendations.append(rec)
        
        return recommendations
        
    except json.JSONDecodeError as e:
        print(f"[WARNING] Could not parse AI JSON: {e}")
        # Try to extract plot_type mentions from text
        return self._extract_from_text_response(response, data_summary)
    
    except Exception as e:
        print(f"[WARNING] Parsing failed: {e}, using rule-based fallback")
        return self._get_rule_based_recommendations_from_summary(data_summary, 3)

def _extract_from_text_response(response, data_summary):
    """Fallback: Extract recommendations from free-text AI response"""
    # If AI returns text instead of JSON:
    # "I recommend: 1. scatter plot, 2. line plot, 3. box plot"
    
    recommendations = []
    all_plot_types = self.plot_library.get_available_plots()
    
    # Find plot type mentions in response
    for plot_type in all_plot_types:
        if plot_type.lower() in response.lower():
            # Create recommendation with rule-based defaults
            rec = self._create_recommendation_from_plot_type(plot_type, data_summary)
            recommendations.append(rec)
            if len(recommendations) >= 3:
                break
    
    return recommendations if recommendations else self._get_rule_based_recommendations(...)
```

---

## 🔄 **Complete AI Flow Example**

### **Scenario**: Upload optical measurement data

#### **Input to AI** (~200 tokens):
```
Data: 100 rows, 5 columns
Domain: optical_measurements
Columns: wavelength: float64 [400.00 to 700.00], power: float64 [0.50 to 10.20], efficiency: float64 [0.60 to 0.95], device_type: categorical (3 values), temperature: float64 [20.00 to 50.00]

Available plots (18 types):
- scatter: Scatter plot for comparing two numeric variables (best for: correlations, relationships)
- line: Line chart for trends over continuous variables (best for: time_series, trends)
- heatmap: Heatmap for correlation or intensity matrices (best for: correlations, patterns)
- scatter_3d: 3D scatter for three numeric variables (best for: 3d_relationships, spatial_data)
- box: Box plot for distributions and outliers (best for: distributions, quartiles, outliers)
- histogram: Histogram for distribution of single variable (best for: distributions, frequency)
- violin: Violin plot for distribution shape (best for: distributions, density)
- area: Area chart for cumulative data (best for: cumulative_data, time_series)
- pie: Pie chart for proportions (best for: proportions, percentages)
- density_heatmap: 2D density plot (best for: density, clustering)
- surface: 3D surface plot (best for: 3d_surfaces, mathematical_functions)
- sunburst: Hierarchical sunburst chart (best for: hierarchical_data, tree_structures)
- treemap: Hierarchical treemap (best for: hierarchical_data, proportional_data)
- funnel: Funnel chart for process stages (best for: process_stages, conversion_rates)
- waterfall: Waterfall for cumulative effects (best for: cumulative_effects, financial_analysis)
- parallel_coordinates: Parallel coordinates for multivariate data (best for: multivariate_data, clustering)
- parallel_categories: Parallel categories for categorical multivariate (best for: categorical_multivariate, flow_data)
- line_3d: 3D line chart (best for: 3d_trends, spatial_paths)

Recommend top 3 plot types. For each, specify:
1. plot_type (MUST be from available list above)
2. x_axis column name
3. y_axis column name  
4. color_by column name (optional)
5. size_by column name (optional)
6. reasoning (one sentence)

Format as JSON array:
[{"plot_type": "scatter", "x_axis": "wavelength", "y_axis": "power", "color_by": "temperature", "reasoning": "..."}]
```

---

#### **AI Response** (~200 tokens):
```json
[
  {
    "plot_type": "scatter",
    "x_axis": "wavelength",
    "y_axis": "power",
    "color_by": "temperature",
    "size_by": null,
    "reasoning": "Reveals power-wavelength relationship with temperature gradient effects"
  },
  {
    "plot_type": "heatmap",
    "x_axis": "wavelength",
    "y_axis": "device_type",
    "color_by": "power",
    "size_by": null,
    "reasoning": "Shows power intensity patterns across wavelength-device combinations"
  },
  {
    "plot_type": "scatter_3d",
    "x_axis": "wavelength",
    "y_axis": "power",
    "z_axis": "efficiency",
    "color_by": "temperature",
    "reasoning": "Displays three-dimensional relationship between key optical parameters"
  }
]
```

---

#### **Post-Processing & Validation**:

```python
# Validate each suggestion
for sug in ai_suggestions:
    # Check 1: Is plot_type valid?
    if sug["plot_type"] not in available_plots:
        → Use fallback: "scatter"
    
    # Check 2: Do columns exist?
    if sug["x_axis"] not in df.columns:
        → Use fallback: first numeric column
    
    # Check 3: Does column match type requirement?
    if plot requires numeric y_axis but AI suggested categorical:
        → Use fallback: first numeric column
    
    # Check 4: Are required params present?
    if scatter_3d needs z_axis but AI didn't provide:
        → Add: z_axis = third numeric column
```

**Result**: Validated, guaranteed-to-work recommendations

---

#### **Fallback Flow**:

```
AI Response
    │
    ├─ Valid JSON? ──────────┐
    │                        ↓
    │                   Parse & Validate
    │                        │
    │                   All valid? ──────┐
    │                                    ↓
    │                               Use AI Recs
    │
    ├─ Invalid JSON? ────────┐
    │                        ↓
    │                   Text Extraction
    │                        │
    │                   Found plots? ────┐
    │                                    ↓
    │                               Basic Recs
    │
    └─ AI Error/Timeout? ────┐
                             ↓
                        Rule-Based Recs
                             │
                             ↓
                        (no AI used)
```

---

## 🎯 **Proposed Enhancements**

### **Enhancement 1: Richer AI Context**

**Add to prompt**:
```python
# Include plot capabilities from JSON
for plot_type in top_10_relevant_plots:
    config = plot_library.get_plot_config(plot_type)
    print(f"- {plot_type}:")
    print(f"  Best for: {config['best_for']}")
    print(f"  Requires: {config['data_requirements']}")
```

**Example**:
```
Available plots:
- scatter:
  Best for: correlations, relationships, trends, outliers
  Requires: x (numeric/categorical), y (numeric)
  Optional: color, size, facet
  
- heatmap:
  Best for: correlations, patterns, intensity, matrix_data
  Requires: x (categorical), y (categorical)
  Optional: z (numeric for values)
```

**Benefit**: AI makes more informed decisions

**Token Cost**: +50-100 tokens (still under 300 total)

---

### **Enhancement 2: Multi-Stage Validation**

```python
def validate_ai_recommendation(rec, df, plot_config):
    errors = []
    
    # Stage 1: Plot type exists
    if rec.plot_type not in available_plots:
        errors.append(f"Invalid plot type: {rec.plot_type}")
        rec.plot_type = "scatter"  # safe fallback
    
    # Stage 2: Required params present
    required_params = get_required_params(plot_config)
    for param in required_params:
        if not rec.get(param):
            errors.append(f"Missing required param: {param}")
            rec[param] = smart_fallback(param, df)
    
    # Stage 3: Column exists
    for param, col_name in rec.items():
        if col_name and col_name not in df.columns:
            errors.append(f"Column {col_name} not found")
            rec[param] = get_alternative_column(param, df)
    
    # Stage 4: Type compatibility
    if rec.y_axis and plot_requires_numeric_y(rec.plot_type):
        if not is_numeric(df[rec.y_axis]):
            errors.append(f"{rec.y_axis} not numeric")
            rec.y_axis = first_numeric_column(df)
    
    # Log warnings, return corrected rec
    if errors:
        print(f"[WARNING] AI recommendation corrected: {errors}")
    
    return rec
```

---

### **Enhancement 3: Smart Fallback Rules from JSON**

**If AI suggests**: `scatter_3d` but provides no `z_axis`

**JSON says**:
```json
"scatter_3d": {
  "default_selection_rules": {
    "x": {"priority": ["first_numeric"]},
    "y": {"priority": ["second_numeric"]},
    "z": {"priority": ["third_numeric", "first_numeric"]},
    "color": {"priority": ["first_categorical", "none"]}
  }
}
```

**System auto-fills**:
```python
ai_said = {"x": "wavelength", "y": "power", "z": null}

json_rules_fill = {"z": "efficiency"}  # third numeric

final = {"x": "wavelength", "y": "power", "z": "efficiency"}
```

**Benefit**: AI doesn't need to be perfect, JSON rules complete the gaps

---

## 💡 **AI Query Strategy**

### **Option A: Comprehensive (Current + Enhanced)**

**Query Content**:
```
- All 18 plot types with descriptions
- Data summary
- Column details
- Domain context
- Request top 3 with full params
```

**Tokens**: ~300-400
**Accuracy**: High
**Speed**: 3-5 seconds

---

### **Option B: Two-Stage (More Efficient)**

**Stage 1 - Plot Type Only** (~150 tokens):
```
Data summary...
Available: scatter, line, heatmap, box, ... (18 types)

Recommend top 3 plot TYPES only (just names, no params):
["scatter", "heatmap", "box"]
```

**AI Response**: `["scatter", "heatmap", "scatter_3d"]`

**Stage 2 - Parameters** (Rule-based, 0 AI tokens):
```python
for plot_type in ai_suggested_plots:
    params = smart_param_selector.get_defaults(df, plot_type)
    # Uses JSON rules, no AI needed
```

**Total Tokens**: ~150-200
**Speed**: 2-3 seconds
**Accuracy**: Medium-High (plot type from AI, params from rules)

---

### **Option C: Hybrid (Recommended)**

**Query**: Full comprehensive (Option A)
**Fallback**: If specific params missing, use JSON rules
**Caching**: Cache by data structure hash

**Example**:
```python
# AI Response:
{
    "plot_type": "heatmap",
    "x_axis": "wavelength",
    "y_axis": "device_type",
    # AI forgot z_axis for heatmap values
}

# System auto-completes from JSON rules:
{
    "plot_type": "heatmap",
    "x_axis": "wavelength",
    "y_axis": "device_type",
    "z_axis": "power"  ← Added from JSON default rule
}
```

**Tokens**: ~300-400 (but with perfect fallback)
**Accuracy**: Highest
**Robustness**: Best

---

## 🎯 **My Recommendation: Option C (Hybrid)**

### **AI Query**:
```
1. Comprehensive prompt with all 18 plots
2. Include plot descriptions and best-use-cases
3. Request full parameters (x, y, color, size)
4. Temperature: 0.3 (focused)
5. Max tokens: 500 (allows detailed response)
```

### **Post-Processing**:
```
1. Parse JSON response
2. Validate plot_type against JSON library
3. Validate columns against dataframe
4. Auto-complete missing params using JSON rules
5. Type-check parameters
6. Return validated recommendations
```

### **Fallback Hierarchy**:
```
1. AI suggestion (if valid)
2. JSON rule-based completion (for gaps)
3. Fully rule-based (if AI fails)
```

---

## ❓ **Questions for Your Approval**

### **1. AI Query Approach**
Which do you prefer?
- **Option A**: Comprehensive (~400 tokens, highest accuracy)
- **Option B**: Two-stage (~200 tokens, rule-based params)
- **Option C**: Hybrid (~400 tokens, JSON auto-completion) ⭐ **Recommended**

### **2. Validation Strictness**
How strict should validation be?
- **Strict**: Reject any AI suggestion that doesn't perfectly match JSON requirements
- **Lenient**: Try to interpret and auto-correct AI suggestions ⭐ **Recommended**
- **Minimal**: Trust AI, only catch obvious errors

### **3. Fallback Behavior**
When AI fails/unavailable:
- **Silent**: Use rule-based, don't notify user
- **Notify**: Show "Using rule-based recommendations" message ⭐ **Recommended**
- **Prompt**: Ask user if they want to retry with AI

### **4. Caching Strategy**
Cache AI recommendations by:
- **Data structure only**: Same columns → cached (fast, less accurate)
- **Data structure + values**: Exact same data → cached ⭐ **Recommended**
- **No caching**: Always call AI (slow, always fresh)

---

## 📝 **Summary**

**Current System**:
- AI Prompt: ~100-150 tokens
- AI Response: ~150-250 tokens
- Knows about: 5 hardcoded plots
- Validation: Basic
- Fallback: Rule-based (5 plots)

**Proposed System**:
- AI Prompt: ~300-400 tokens (Option C)
- AI Response: ~200-300 tokens
- Knows about: All 18+ plots from JSON
- Validation: Multi-stage with auto-correction
- Fallback: JSON rules → Full rule-based

**Net Increase**: ~200 tokens per recommendation
**Benefit**: 18+ plots, smarter defaults, more robust

---

**Please approve the approach, then I'll start implementation!**
