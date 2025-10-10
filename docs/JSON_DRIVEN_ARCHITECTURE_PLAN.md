# JSON-Driven Architecture Plan
## Making SKAI-DASH Fully Dynamic and Extensible

---

## 🎯 **Goal**

Create a **completely JSON-driven system** where:
- All plot types come from `plot_library.json`
- AI recommends from the full JSON library
- Categories are defined in JSON
- Default parameters auto-selected by rules + AI
- Developers only need to update JSON to add new plots

---

## 📋 **Current State vs Target State**

### **Current** ❌
```python
# Hardcoded in main_app.py
if plot_type == "scatter":
    fig = px.scatter(...)
elif plot_type == "line":
    fig = px.line(...)
# ... only 5-6 plot types
```

**Problems**:
- Only 5-6 plots implemented (out of 18 in JSON)
- Categories hardcoded in Python
- Adding new plot requires code changes
- AI doesn't know about all available plots

### **Target** ✅
```python
# Fully dynamic from JSON
plot_config = plot_library.get_plot_config(plot_type)
params = smart_param_selector.get_defaults(df, plot_config, ai_suggestion)
fig = dynamic_plot_renderer.create(plot_type, df, params)
```

**Benefits**:
- All 18+ plots available automatically
- Categories from JSON
- Adding new plot = just update JSON
- AI aware of all plot types

---

## 🏗️ **Architecture Design**

### **Component 1: Enhanced plot_library.json**

**Add to JSON**:
```json
{
  "plotly": {
    "metadata": {
      "categories": {
        "Basic": {
          "plots": ["scatter", "line", "bar", "histogram", "box"],
          "description": "Common everyday plots",
          "icon": "📊"
        },
        "Distribution": {
          "plots": ["histogram", "box", "violin", "density_heatmap"],
          "description": "Analyze data distributions",
          "icon": "📈"
        },
        "3D & Advanced": {
          "plots": ["scatter_3d", "line_3d", "surface"],
          "description": "Three-dimensional visualizations",
          "icon": "🎲"
        },
        "Hierarchical": {
          "plots": ["sunburst", "treemap"],
          "description": "Tree and hierarchy plots",
          "icon": "🌳"
        },
        "Specialized": {
          "plots": ["heatmap", "pie", "area", "funnel", "waterfall"],
          "description": "Domain-specific plots",
          "icon": "🎨"
        }
      }
    },
    "express": {
      "scatter": {
        // existing config +
        "python_function": "plotly.express.scatter",
        "parameter_mapping": {
          "x": "required",
          "y": "required",
          "color": "optional",
          "size": "optional"
        },
        "default_selection_rules": {
          "x": "first_numeric_or_categorical",
          "y": "second_numeric",
          "color": "first_categorical_if_available",
          "size": "none"
        }
      }
      // ... all other plots
    }
  }
}
```

**Files to modify**:
- `src/utils/plot_library.json` - Add metadata, categories, parameter_mapping, default_selection_rules

---

### **Component 2: Smart Parameter Selector** (NEW)

**Purpose**: Automatically select default parameters for any plot type

**File**: `src/utils/smart_parameter_selector.py` (NEW)

**Logic Flow**:
```python
class SmartParameterSelector:
    def get_defaults(self, df, plot_config, ai_suggestion=None):
        # Step 1: Get column lists
        numeric = get_numeric_columns(df)
        categorical = get_categorical_columns(df)
        datetime = get_datetime_columns(df)
        
        # Step 2: Apply JSON rules
        defaults = apply_json_rules(plot_config["default_selection_rules"], 
                                   numeric, categorical, datetime)
        
        # Step 3: Override with AI suggestion if available
        if ai_suggestion:
            defaults.update(ai_suggestion)
        
        # Step 4: Validate against requirements
        validated = validate_params(defaults, plot_config["data_requirements"])
        
        return validated
```

**Fallback Hierarchy**:
1. **AI Suggestion** (if available) - highest priority
2. **JSON Rules** (always available) - medium priority  
3. **First available columns** (fallback) - lowest priority

**Example**:
```python
# For scatter plot with this data:
df.columns = ['wavelength', 'power', 'device_type', 'temp']

# JSON rules say:
rules = {
    "x": "first_numeric",           # → wavelength
    "y": "second_numeric",          # → power
    "color": "first_categorical"    # → device_type
}

# AI enhances:
ai_says = {
    "x": "wavelength",  # confirms
    "y": "power",       # confirms
    "color": "temp"     # suggests numeric coloring instead
}

# Result: AI wins, uses temp for color
```

---

### **Component 3: Dynamic Plot Renderer** (NEW)

**Purpose**: Create ANY plot type dynamically from JSON config

**File**: `src/utils/dynamic_plot_renderer.py` (NEW)

**Core Method**:
```python
class DynamicPlotRenderer:
    def create_plot(self, plot_type: str, df: pd.DataFrame, params: Dict):
        # Get plot configuration from JSON
        plot_config = self.plot_library.get_plot_config(plot_type)
        
        # Get Python function
        func_path = plot_config["python_function"]  # "plotly.express.scatter"
        plot_function = self._import_function(func_path)
        
        # Map parameters
        plot_params = self._map_parameters(params, plot_config["parameter_mapping"])
        
        # Create plot
        try:
            fig = plot_function(df, **plot_params)
            return fig
        except Exception as e:
            return self._create_error_figure(str(e))
    
    def _import_function(self, func_path: str):
        # Dynamic import: "plotly.express.scatter" → px.scatter
        module_path, func_name = func_path.rsplit('.', 1)
        module = importlib.import_module(module_path)
        return getattr(module, func_name)
```

**Benefits**:
- Works for ALL plot types in JSON
- Adding new plot = just add to JSON
- No code changes needed
- Automatic parameter validation

---

### **Component 4: Enhanced AI Recommender**

**File**: `src/agents/plot_recommender.py` (MODIFY)

**Changes**:
```python
def _create_recommendation_prompt(self, data_summary, user_context):
    # Load ALL plot types from JSON (not hardcoded)
    all_plots = self.plot_library.get_all_plot_metadata()
    
    # Create concise description for AI
    plot_descriptions = {
        name: config["description"] 
        for name, config in all_plots.items()
    }
    
    prompt = f"""Data: {data_summary}

Available plots ({len(plot_descriptions)}):
{self._format_plot_list(plot_descriptions)}

Recommend top 3 plots with:
- plot_type (from available list)
- x_axis, y_axis, color_by (column names)
- reasoning

JSON format:
[{{"plot_type": "...", "x_axis": "...", ...}}]"""
```

**Result**: AI knows about ALL 18+ plots, not just 5

---

### **Component 5: Dynamic Category Browser**

**File**: `src/ui/manual_plot_selector.py` (NEW - separate component)

**UI Flow**:
```python
def render_manual_selector(df):
    # Get categories from JSON (not hardcoded)
    categories = plot_library.get_categories()
    
    # Category tabs or dropdown
    for category_name, category_info in categories.items():
        with st.expander(f"{category_info['icon']} {category_name}"):
            st.caption(category_info['description'])
            
            # Show plots in this category
            cols = st.columns(4)
            for i, plot_type in enumerate(category_info['plots']):
                with cols[i % 4]:
                    plot_config = plot_library.get_plot_config(plot_type)
                    
                    if st.button(
                        plot_type.title(),
                        help=plot_config['description']
                    ):
                        # Use dynamic renderer
                        defaults = param_selector.get_defaults(df, plot_config)
                        show_plot_config_ui(plot_type, defaults)
```

**Benefits**:
- Categories from JSON, not Python
- All plots in JSON automatically available
- Change categories = update JSON only

---

## 📊 **Implementation Plan**

### **Phase 1: JSON Enhancement** (1 hour)
**Task**: Enhance `plot_library.json`

**Add**:
1. `metadata.categories` - Plot categorization
2. `python_function` - For each plot type
3. `parameter_mapping` - Required/optional params
4. `default_selection_rules` - Auto-param selection rules

**Example**:
```json
{
  "plotly": {
    "metadata": {
      "categories": {...}
    },
    "express": {
      "scatter": {
        "python_function": "plotly.express.scatter",
        "parameter_mapping": {
          "x": {"required": true, "types": ["numeric", "categorical"]},
          "y": {"required": true, "types": ["numeric"]},
          "color": {"required": false, "types": ["any"]},
          "size": {"required": false, "types": ["numeric"]}
        },
        "default_selection_rules": {
          "x": "first_numeric_or_first_column",
          "y": "second_numeric_or_first_numeric",
          "color": "first_categorical",
          "size": "none"
        },
        // existing fields...
      }
    }
  }
}
```

---

### **Phase 2: Smart Parameter Selector** (2 hours)
**Task**: Create `src/utils/smart_parameter_selector.py`

**Features**:
- Read default_selection_rules from JSON
- Apply rules to dataframe
- Get AI enhancement if available
- Validate parameters
- Return complete param dict

**Pseudo-code**:
```python
def select_defaults(df, plot_type, ai_client=None):
    # Get plot config from JSON
    config = plot_library.get_plot_config(plot_type)
    
    # Apply JSON rules
    defaults = {}
    for param, rule in config["default_selection_rules"].items():
        defaults[param] = apply_rule(rule, df)
    
    # AI enhancement
    if ai_client and should_use_ai(df):
        ai_suggestion = ai_client.suggest_parameters(df, plot_type, defaults)
        defaults.update(ai_suggestion)
    
    return defaults
```

---

### **Phase 3: Dynamic Plot Renderer** (2 hours)
**Task**: Create `src/utils/dynamic_plot_renderer.py`

**Features**:
- Dynamic import of plot functions
- Parameter mapping from JSON
- Error handling with graceful fallback
- Works for ALL plot types

**Core Logic**:
```python
def create_plot(plot_type, df, params):
    # Get config
    config = plot_library.get_plot_config(plot_type)
    
    # Dynamic import
    func = import_plot_function(config["python_function"])
    
    # Map params
    plot_params = map_params(params, config["parameter_mapping"])
    
    # Create
    return func(df, **plot_params)
```

---

### **Phase 4: Update AI Recommender** (1 hour)
**Task**: Modify `src/agents/plot_recommender.py`

**Changes**:
- Load ALL plots from JSON (not hardcoded list)
- Include plot descriptions in AI prompt
- AI chooses from full library

---

### **Phase 5: Update UI Components** (2 hours)
**Task**: Modify `src/ui/main_app.py`

**Changes**:
- Remove hardcoded if/elif chains
- Use `DynamicPlotRenderer` for all plots
- Use `SmartParameterSelector` for defaults
- Load categories from JSON for Tab 2

---

## 🎨 **UI Design**

### **Tab 1: AI Recommended** (No change to user)
```
AI Recommendations:
○ Heatmap - Shows correlation matrix (95%)    ← AI can now suggest ANY plot
○ Scatter - Shows relationship (88%)
○ Box - Shows distribution (75%)

[Plot displays with smart defaults]

🎨 Plot Controls (expander)
  X: [AI default]
  Y: [AI default]
  Color: [AI default]
  ... (all params from JSON for this plot type)
```

### **Tab 2: Manual Selection** (Enhanced)
```
📊 Basic  |  📈 Distribution  |  🎲 3D & Advanced  |  🌳 Hierarchical  |  🎨 Specialized
(From JSON categories)

Selected: Distribution
━━━━━━━━━━━━━━━━━━━
Analyze data distributions

[Histogram] [Box] [Violin] [Density Heatmap]
(All from JSON, not hardcoded)

Click Histogram →
  X: [numeric column] ← Smart default
  Color: [categorical] ← Smart default
  Bins: [auto]
  
  [Create Plot]
```

---

## 📁 **File Structure**

### **New Files** (3)
```
src/utils/
├── smart_parameter_selector.py    ✨ NEW - Auto-select defaults
├── dynamic_plot_renderer.py       ✨ NEW - Render any plot from JSON
└── plot_categories.py              ✨ NEW - Category management

```

### **Modified Files** (3)
```
src/utils/
└── plot_library.json               🔄 ENHANCED - Add metadata, rules

src/agents/
└── plot_recommender.py             🔄 MODIFIED - Use full JSON library

src/ui/
└── main_app.py                     🔄 MODIFIED - Use dynamic renderer
```

---

## 🔧 **Detailed Implementation**

### **Step 1: Enhance plot_library.json**

**Add this structure**:
```json
{
  "plotly": {
    "metadata": {
      "version": "1.0",
      "categories": {
        "Basic": {
          "description": "Common everyday plots",
          "icon": "📊",
          "plots": ["scatter", "line", "bar", "histogram", "box"],
          "priority": 1
        },
        "Distribution": {
          "description": "Analyze data distributions",
          "icon": "📈", 
          "plots": ["histogram", "box", "violin", "density_heatmap"],
          "priority": 2
        },
        "3D & Advanced": {
          "description": "Three-dimensional visualizations",
          "icon": "🎲",
          "plots": ["scatter_3d", "line_3d", "surface"],
          "priority": 3
        },
        "Hierarchical": {
          "description": "Tree and hierarchy visualizations",
          "icon": "🌳",
          "plots": ["sunburst", "treemap", "parallel_coordinates"],
          "priority": 4
        },
        "Specialized": {
          "description": "Domain-specific visualizations",
          "icon": "🎨",
          "plots": ["heatmap", "pie", "area", "funnel", "waterfall"],
          "priority": 5
        }
      }
    },
    "express": {
      "scatter": {
        "description": "...",
        "python_function": "plotly.express.scatter",
        "parameter_mapping": {
          "x": {"required": true, "types": ["numeric", "categorical"]},
          "y": {"required": true, "types": ["numeric"]},
          "color": {"required": false, "types": ["any"]},
          "size": {"required": false, "types": ["numeric"]}
        },
        "default_selection_rules": {
          "x": {"priority": ["first_numeric", "first_categorical", "first_column"]},
          "y": {"priority": ["second_numeric", "first_numeric"]},
          "color": {"priority": ["first_categorical", "none"]},
          "size": {"priority": ["none"]}
        },
        "data_requirements": {...},
        "common_options": {...}
      }
      // Repeat for ALL 18 plots
    }
  }
}
```

**Time**: 1 hour (systematic JSON editing)

---

### **Step 2: Create SmartParameterSelector**

**File**: `src/utils/smart_parameter_selector.py`

```python
class SmartParameterSelector:
    """Intelligent parameter selection with AI enhancement"""
    
    def __init__(self, plot_library_manager, ai_client=None):
        self.plot_library = plot_library_manager
        self.ai_client = ai_client
    
    def get_defaults(self, df, plot_type, ai_suggestion=None):
        """Get default parameters for plot type"""
        # Get plot config from JSON
        config = self.plot_library.get_plot_config(plot_type)
        rules = config.get("default_selection_rules", {})
        
        # Analyze dataframe
        col_analysis = self._analyze_columns(df)
        
        # Apply JSON rules
        defaults = {}
        for param, rule in rules.items():
            defaults[param] = self._apply_rule(rule, col_analysis)
        
        # AI enhancement (if available and beneficial)
        if self.ai_client and ai_suggestion:
            defaults = self._merge_ai_suggestion(defaults, ai_suggestion)
        
        # Validate
        return self._validate_params(defaults, config["parameter_mapping"])
    
    def _analyze_columns(self, df):
        """Categorize columns by type"""
        return {
            "numeric": df.select_dtypes(include=['number']).columns.tolist(),
            "categorical": df.select_dtypes(include=['object', 'category']).columns.tolist(),
            "datetime": df.select_dtypes(include=['datetime']).columns.tolist(),
            "all": df.columns.tolist()
        }
    
    def _apply_rule(self, rule, col_analysis):
        """Apply a selection rule"""
        # rule = {"priority": ["first_numeric", "first_categorical"]}
        for priority in rule.get("priority", []):
            if priority == "first_numeric":
                if col_analysis["numeric"]:
                    return col_analysis["numeric"][0]
            elif priority == "second_numeric":
                if len(col_analysis["numeric"]) >= 2:
                    return col_analysis["numeric"][1]
            elif priority == "first_categorical":
                if col_analysis["categorical"]:
                    return col_analysis["categorical"][0]
            elif priority == "none":
                return None
            # ... more rules
        
        return None
```

**Time**: 2 hours

---

### **Step 3: Create DynamicPlotRenderer**

**File**: `src/utils/dynamic_plot_renderer.py`

```python
class DynamicPlotRenderer:
    """Render any plot type dynamically from JSON configuration"""
    
    def __init__(self, plot_library_manager):
        self.plot_library = plot_library_manager
        self._import_cache = {}
    
    def create_plot(self, plot_type, df, params):
        """Create plot dynamically"""
        # Get configuration
        config = self.plot_library.get_plot_config(plot_type)
        
        # Get plot function
        plot_func = self._get_plot_function(config["python_function"])
        
        # Build parameters
        plot_params = self._build_params(params, config["parameter_mapping"])
        
        # Create plot
        try:
            fig = plot_func(df, **plot_params)
            return fig, None  # fig, error
        except Exception as e:
            error_fig = self._create_error_figure(plot_type, str(e))
            return error_fig, str(e)
    
    def _get_plot_function(self, func_path):
        """Dynamically import plot function"""
        if func_path in self._import_cache:
            return self._import_cache[func_path]
        
        # Import: "plotly.express.scatter" → px.scatter
        module_path, func_name = func_path.rsplit('.', 1)
        module = importlib.import_module(module_path)
        func = getattr(module, func_name)
        
        self._import_cache[func_path] = func
        return func
    
    def _build_params(self, params, param_mapping):
        """Build and validate parameters"""
        plot_params = {}
        
        for param_name, value in params.items():
            if value is not None and value != "None":
                # Validate against mapping
                if param_name in param_mapping:
                    mapping = param_mapping[param_name]
                    # Type validation could go here
                    plot_params[param_name] = value
        
        return plot_params
    
    def get_required_params(self, plot_type):
        """Get required parameters for a plot type"""
        config = self.plot_library.get_plot_config(plot_type)
        return [
            name for name, mapping in config["parameter_mapping"].items()
            if mapping.get("required", False)
        ]
```

**Time**: 2 hours

---

### **Step 4: Update PlotLibraryManager**

**File**: `src/utils/plot_library_manager.py` (ENHANCE)

**Add methods**:
```python
def get_categories(self):
    """Get all plot categories from JSON"""
    return self.library.get("plotly", {}).get("metadata", {}).get("categories", {})

def get_plot_config(self, plot_type):
    """Get complete configuration for a plot type"""
    express_plots = self.library.get("plotly", {}).get("express", {})
    return express_plots.get(plot_type, {})

def get_all_plot_metadata(self):
    """Get metadata for all available plots"""
    return self.library.get("plotly", {}).get("express", {})
```

**Time**: 30 minutes

---

### **Step 5: Integration**

**File**: `src/ui/main_app.py` (SIMPLIFY)

**Replace hardcoded if/elif chains with**:
```python
def _render_recommended_plot(self, recommendation):
    df = get_current_dataframe()
    
    # Get smart defaults (AI-enhanced)
    defaults = self.param_selector.get_defaults(
        df, 
        recommendation.plot_type,
        ai_suggestion={
            "x": recommendation.x_axis,
            "y": recommendation.y_axis,
            "color": recommendation.color_by
        }
    )
    
    # Show controls UNDER plot
    params = self._render_plot_controls(recommendation.plot_type, defaults)
    
    # Create plot dynamically
    fig, error = self.plot_renderer.create_plot(
        recommendation.plot_type, 
        df, 
        params
    )
    
    # Display
    if error:
        st.error(f"Error: {error}")
    else:
        st.plotly_chart(fig, use_container_width=True)
```

**Time**: 2 hours

---

## ✅ **Benefits of This Approach**

### **For Users**:
- ✅ Access to ALL 18+ plot types
- ✅ Smart defaults for every plot
- ✅ Consistent UI across all plots
- ✅ AI suggestions from full library

### **For Developers**:
- ✅ Add new plot: Just update JSON
- ✅ Change categories: Just update JSON
- ✅ No Python code changes needed
- ✅ Easy to maintain and extend

### **For AI**:
- ✅ Knows about all available plots
- ✅ Can suggest specialized plots (heatmap, 3D, etc.)
- ✅ Better recommendations for complex data

---

## ⏱️ **Time Estimate**

| Phase | Task | Time |
|-------|------|------|
| 1 | Enhance JSON | 1 hour |
| 2 | Smart Parameter Selector | 2 hours |
| 3 | Dynamic Plot Renderer | 2 hours |
| 4 | Update Plot Library Manager | 0.5 hours |
| 5 | Integration & Testing | 2 hours |
| **TOTAL** | | **7.5 hours** |

---

## 🎯 **Approval Points**

### **Question 1: JSON Structure**
Do you approve the enhanced JSON structure with:
- metadata.categories
- python_function
- parameter_mapping
- default_selection_rules

### **Question 2: Three New Files**
Approve creating:
- `smart_parameter_selector.py`
- `dynamic_plot_renderer.py`
- Modifications to existing files

### **Question 3: AI Role**
AI will:
- Be aware of ALL 18+ plot types
- Suggest from full library
- Enhance defaults (optional, falls back to JSON rules)

### **Question 4: Developer Workflow**
To add new plot type, developer:
1. Add entry to `plot_library.json`
2. That's it! (no Python code changes)

---

## 🚀 **Execution Order**

If approved, I'll proceed in this order:
1. ✅ Enhance `plot_library.json` (foundation)
2. ✅ Create `SmartParameterSelector` (core logic)
3. ✅ Create `DynamicPlotRenderer` (rendering engine)
4. ✅ Update `PlotLibraryManager` (helper methods)
5. ✅ Update `AIPlotRecommender` (AI integration)
6. ✅ Update `main_app.py` (UI integration)
7. ✅ Test all 18 plot types
8. ✅ Documentation

---

**Ready to proceed? Please approve or suggest modifications.**
