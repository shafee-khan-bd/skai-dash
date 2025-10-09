# SKAI-DASH Streamlining Plan

## 🎯 **Vision: Efficient, AI-Assisted Data Visualization**

### **High-Level Layout**
```
┌─────────────────────────────────────────────────────────────────┐
│  SIDEBAR: File Upload + Chatbot + Widget Controls               │
├──────────────────────────┬──────────────────────────────────────┤
│  LEFT COLUMN (2x)        │  RIGHT COLUMN (1x)                   │
│  ┌────────────────────┐  │  ┌────────────────────────────────┐ │
│  │ Tab 1: AI Plot     │  │  │  Data Preview Table             │ │
│  │ (Recommended)      │  │  │  with Dynamic Filters           │ │
│  ├────────────────────┤  │  │                                  │ │
│  │ Tab 2: Plot        │  │  │  [Apply Filter] → Updates Plot  │ │
│  │ Library (Manual)   │  │  │                                  │ │
│  └────────────────────┘  │  └────────────────────────────────┘ │
└──────────────────────────┴──────────────────────────────────────┘
```

---

## 📋 **Implementation Plan - Logical Order**

### **Phase 1: Layout Restructuring** (Minimal Changes)
**Goal**: Swap columns and add tabs  
**Complexity**: Low  
**AI Impact**: None

#### Task 1.1: Reverse Column Order
- **Current**: `[2, 1]` → Left (Plot), Right (Info)
- **New**: `[2, 1]` → Left (Plot), Right (Data Preview)
- **Changes**: Swap content in `col1` and `col2`
- **Files**: `src/ui/main_app.py`
- **Estimate**: 15 minutes

#### Task 1.2: Add Tabs to Left Column
- **New**: Add `st.tabs(["🤖 AI Recommended", "📚 Plot Library"])`
- **Tab 1**: Show AI-recommended plot with all options filled
- **Tab 2**: Show manual plot selection from library
- **Files**: `src/ui/main_app.py`
- **Estimate**: 30 minutes

#### Task 1.3: Integrate Dynamic Data Filter
- **Reference**: `st-filter-dataframe` repo
- **Location**: Right column (data preview)
- **Features**: 
  - Auto-detect column types
  - Text search for strings
  - Range sliders for numbers
  - Date pickers for timestamps
  - Multi-select for categories
- **Files**: New `src/utils/dataframe_filter.py`
- **Estimate**: 2 hours

---

### **Phase 2: AI Integration Points** (Targeted Changes)
**Goal**: Streamline AI usage to specific, high-value interactions  
**Complexity**: Medium  
**AI Impact**: High efficiency gain

#### Task 2.1: AI Recommendation Engine
**When**: Immediately after file upload  
**What AI Does**:
```python
# Input to AI (minimal tokens ~50)
data_summary = {
    "columns": {
        "wavelength": {"type": "float64", "range": [400, 700], "null_count": 0},
        "power": {"type": "float64", "range": [0.5, 10.2], "null_count": 3},
        "device_type": {"type": "object", "unique_values": ["A", "B", "C"]}
    },
    "shape": [100, 5],
    "detected_domain": "optical_measurements"
}

# Output from AI (~100 tokens)
recommendation = {
    "plot_type": "scatter",
    "x_axis": "wavelength",
    "y_axis": "power",
    "color_by": "device_type",
    "reasoning": "Shows power distribution across wavelength spectrum by device"
}
```

**Implementation**:
- New method: `get_ai_plot_recommendation(df_summary)`
- Uses: Existing `plot_library.json` as reference
- Caches: Recommendations for same data structure
- **Files**: `src/agents/plot_recommender.py` (NEW)
- **Estimate**: 3 hours

#### Task 2.2: Filter Update Detection
**When**: User applies filters to data  
**What Happens**:
```python
if data_filtered != data_original:
    show_button("🔄 Update AI Recommendation")
    # Re-send df summary to AI
    # AI may suggest different plot type based on filtered data
```

**Smart Caching**:
- Hash filtered data structure
- Only call AI if structure significantly changed
- Show cached recommendation if similar filter applied before

**Files**: `src/ui/main_app.py`, `src/agents/plot_recommender.py`
**Estimate**: 1.5 hours

#### Task 2.3: Multiple Plot Suggestions with Checkbox
**When**: AI returns multiple viable plot types  
**What Shows**:
```python
# AI returns
suggestions = [
    {"type": "scatter", "confidence": 0.9},
    {"type": "line", "confidence": 0.7},
    {"type": "heatmap", "confidence": 0.6}
]

# UI shows
st.checkbox("Show alternative plot suggestions")
if show_alternatives:
    for suggestion in suggestions[1:]:
        st.button(f"Try {suggestion['type']} (confidence: {suggestion['confidence']})")
```

**Files**: `src/ui/main_app.py`
**Estimate**: 1 hour

---

### **Phase 3: Widget System Enhancement** (Existing System)
**Goal**: Comprehensive plot controls on sidebar  
**Complexity**: Low (mostly done)  
**AI Impact**: None

#### Task 3.1: Complete Widget Coverage
**All Plot Parameters**:
- X-axis selection (dropdown)
- Y-axis selection (dropdown)
- Color by (dropdown with "None" option)
- Size by (dropdown with "None" option)
- Hue/Grouping (dropdown with "None" option)
- Facet/Subplot (dropdown with "None" option)

**Implementation**:
- Enhance existing `WidgetGenerator`
- Add "None" / "Not Specified" option to all dropdowns
- Auto-disable irrelevant options (e.g., no size for line plot)

**Files**: `src/utils/widget_generator.py`
**Estimate**: 2 hours

#### Task 3.2: Smart Default Values
**Logic**:
- Pre-fill widgets with AI recommendation
- Allow user to override any parameter
- Maintain user preferences across sessions

**Files**: `src/ui/main_app.py`, `src/core/session_manager.py`
**Estimate**: 1 hour

---

### **Phase 4: AI Insights (Opt-Out by Default)** (New)
**Goal**: Provide deep insights only when requested  
**Complexity**: Low  
**AI Impact**: Heavy when enabled

#### Task 4.1: Insights Toggle
**Location**: Sidebar expander (collapsed by default)  
**UI**:
```python
with st.sidebar.expander("🧠 AI Insights (Optional)", expanded=False):
    if st.checkbox("Enable AI Insights", value=False):
        with st.spinner("Analyzing data deeply..."):
            insights = get_deep_insights(df)
        st.markdown(insights)
```

**What AI Provides** (when enabled):
- Statistical anomalies
- Correlation insights
- Domain-specific observations
- Suggested follow-up analyses

**Token Usage**: ~500-1000 tokens (only when explicitly requested)

**Files**: `src/agents/data_analyzer.py`
**Estimate**: 2 hours

---

## 🔥 **AI Usage Matrix**

### **Heavy AI Usage Points** (Opt-outable)

| Feature | AI Tokens | Frequency | User Control | Priority |
|---------|-----------|-----------|--------------|----------|
| **Plot Recommendation** | ~100 | Per upload | Auto, cached | HIGH ✅ |
| **Filter Update Rec** | ~100 | Per filter | Button click | MEDIUM ✅ |
| **Deep Insights** | ~500-1000 | On demand | Checkbox (default OFF) | LOW ✅ |
| **Custom Code Gen** | ~300 | Rare | User request | LOW ✅ |
| **Natural Language** | ~50 | Per chat msg | User initiated | MEDIUM ✅ |

### **No AI Usage** (Rule-Based)

| Feature | Method |
|---------|--------|
| Data type detection | Pandas dtype |
| Column analysis | Statistical functions |
| Plot library selection | JSON lookup |
| Widget generation | Template-based |
| Data filtering | Pandas operations |
| Plot rendering | Plotly |

---

## 🏗️ **File Structure Changes**

### **New Files** (3 files)
```
src/
├── utils/
│   └── dataframe_filter.py         # NEW - Dynamic filter component
├── agents/
│   └── plot_recommender.py         # NEW - AI plot recommendation
└── ui/
    └── plot_library_selector.py    # NEW - Manual plot selection UI
```

### **Modified Files** (5 files)
```
src/ui/
├── main_app.py                     # Layout changes, tabs
├── chatbot_sidebar.py              # Widget integration
└── dynamic_visualization_controller.py  # Tab 1 integration

src/utils/
└── widget_generator.py             # Complete parameter coverage

src/agents/
└── data_analyzer.py                # Opt-out insights
```

---

## 📊 **Detailed Task Breakdown**

### **Task Priority Matrix**

```
HIGH PRIORITY (Core Functionality)
├─ 1.1 Reverse columns           [15 min] 🟢 Simple
├─ 1.2 Add tabs                   [30 min] 🟢 Simple
├─ 2.1 AI recommendation engine   [3 hrs]  🟡 Medium
└─ 3.1 Complete widget coverage   [2 hrs]  🟢 Simple

MEDIUM PRIORITY (User Experience)
├─ 1.3 Dynamic filter integration [2 hrs]  🟡 Medium
├─ 2.2 Filter update detection    [1.5 hrs]🟢 Simple
└─ 3.2 Smart defaults             [1 hr]   🟢 Simple

LOW PRIORITY (Optional Features)
├─ 2.3 Multiple suggestions       [1 hr]   🟢 Simple
└─ 4.1 Opt-out AI insights        [2 hrs]  🟢 Simple

TOTAL ESTIMATE: ~13 hours
```

---

## 🎯 **Execution Order**

### **Sprint 1: Core Layout** (Day 1)
1. ✅ Task 1.1: Reverse columns (15 min)
2. ✅ Task 1.2: Add tabs to left column (30 min)
3. ✅ Task 1.3: Integrate dynamic data filter (2 hrs)
4. ✅ TEST: Verify layout and basic filtering

**Deliverable**: New layout with tabs and data filtering

---

### **Sprint 2: AI Integration** (Day 2)
5. ✅ Task 2.1: Build AI recommendation engine (3 hrs)
6. ✅ Task 2.2: Add filter update detection (1.5 hrs)
7. ✅ Task 2.3: Multiple plot suggestions (1 hr)
8. ✅ TEST: Verify AI recommendations work

**Deliverable**: AI-powered plot recommendations

---

### **Sprint 3: Widget Enhancement** (Day 3)
9. ✅ Task 3.1: Complete widget parameter coverage (2 hrs)
10. ✅ Task 3.2: Smart defaults from AI (1 hr)
11. ✅ TEST: Verify all plot parameters controllable

**Deliverable**: Comprehensive plot controls

---

### **Sprint 4: Optional Features** (Day 4)
12. ✅ Task 4.1: Opt-out AI insights (2 hrs)
13. ✅ POLISH: Clean up debug messages
14. ✅ DOCUMENT: Update README and guides
15. ✅ FINAL TEST: End-to-end user workflow

**Deliverable**: Production-ready streamlined app

---

## 🔍 **Preserved Architecture**

### **What We Keep** ✅
- ✅ Event-driven architecture (event_bus)
- ✅ Library-first approach (plot_library.json)
- ✅ Existing widget system (enhance, not replace)
- ✅ AI client infrastructure
- ✅ Session management
- ✅ Data classification logic
- ✅ Chatbot sidebar (reposition widgets only)

### **What We Change** 🔄
- 🔄 Main column layout (swap left/right)
- 🔄 Add tabs to plot area
- 🔄 Move widgets to sidebar (already there, just enhance)
- 🔄 Add data filter component
- 🔄 Add AI recommendation layer

### **What We Add** ➕
- ➕ Plot recommender agent
- ➕ DataFrame filter component
- ➕ Plot library selector UI
- ➕ Opt-out AI insights

---

## 📝 **AI Usage Examples**

### **Example 1: File Upload → AI Recommendation**
```python
# User uploads optical_data.csv
# System sends to AI (100 tokens)
{
    "columns": ["wavelength", "power", "efficiency", "temperature"],
    "types": ["float", "float", "float", "float"],
    "domain": "optical_measurements"
}

# AI responds (50 tokens)
{
    "plot": "scatter",
    "x": "wavelength",
    "y": "power",
    "color": "temperature",
    "reason": "Shows power-wavelength relationship with thermal effects"
}

# Tab 1 shows pre-configured plot
# Widgets in sidebar already set to recommended values
```

### **Example 2: User Applies Filter**
```python
# User filters: temperature > 25°C
# Button appears: "🔄 Update AI Recommendation"

# If clicked, system sends (100 tokens)
{
    "filtered_data": {"rows": 45, "temp_range": [25, 40]},
    "previous_plot": "scatter"
}

# AI may suggest (30 tokens)
{
    "plot": "line",  # Changed from scatter
    "reason": "Filtered data shows clear trend, line plot better suited"
}
```

### **Example 3: Deep Insights (Opt-In)**
```python
# User enables "AI Insights"
# System sends full analysis request (200 tokens)

# AI provides comprehensive analysis (500-1000 tokens)
"""
Key Insights:
1. Strong inverse correlation between power and temperature (r=-0.87)
2. Anomaly detected at 650nm wavelength - efficiency drops
3. Device performance optimal at 20-25°C range
4. Recommend: Investigate cooling system for 650nm region
5. Similar patterns to laser diode characterization
"""
```

---

## 🎨 **UI Mockup**

```
┌─────────────────────────────────────────────────────────────────┐
│ SIDEBAR                                                          │
├──────────────────────────────────────────────────────────────────┤
│ 📁 Upload Data                                                   │
│ [Choose File] optical_data.csv ✓                                │
│                                                                  │
│ 💬 Chatbot                                                       │
│ 🤖: Data uploaded! AI recommends scatter plot.                  │
│ You: [Show me correlation analysis]                             │
│                                                                  │
│ 🎨 Plot Controls                                                 │
│ ├─ X-Axis: [Wavelength ▼]                                       │
│ ├─ Y-Axis: [Power      ▼]                                       │
│ ├─ Color By: [Temperature ▼] or [None]                          │
│ ├─ Size By: [None      ▼]                                       │
│ └─ Grouping: [Device Type ▼] or [None]                          │
│                                                                  │
│ 🧠 AI Insights (Optional) [+]                                    │
│    ☐ Enable Deep Analysis                                       │
└──────────────────────────────────────────────────────────────────┘

┌────────────────────────────┬─────────────────────────────────────┐
│ LEFT: PLOTS (2x width)     │ RIGHT: DATA (1x width)              │
├────────────────────────────┼─────────────────────────────────────┤
│ [🤖 AI Recommended] [📚 Library] ← Tabs                         │
│                            │                                     │
│ ┌────────────────────────┐ │ 📊 Data Preview (filtered: 45/100)│
│ │                        │ │ ┌─────────────────────────────────┐│
│ │   Scatter Plot         │ │ │ Filters:                        ││
│ │   (AI Recommended)     │ │ │ 🔍 Search: [_______]            ││
│ │                        │ │ │ Temperature: [25 ▬▬▬●─ 40]     ││
│ │   Power vs Wavelength  │ │ │ Device: ☑A ☑B ☐C               ││
│ │   Colored by Temp      │ │ │ [Apply Filters] [Reset]        ││
│ │                        │ │ └─────────────────────────────────┘│
│ │                        │ │                                     │
│ │     ●  ●  ●            │ │ | wavelength | power | temp | ... ││
│ │   ●      ●  ●          │ │ |   450.2    |  8.5  | 28.3 | ... ││
│ │ ●  ●    ●   ●  ●       │ │ |   451.0    |  8.3  | 28.5 | ... ││
│ │   ●   ●       ●        │ │ |   452.1    |  8.1  | 29.0 | ... ││
│ └────────────────────────┘ │ |    ...     | ...   | ...  | ... ││
│                            │                                     │
│ 🔄 Update AI Recommendation│ [📥 Download CSV]                   │
│ (Data was filtered)        │                                     │
└────────────────────────────┴─────────────────────────────────────┘
```

---

## ✅ **Success Criteria**

### **Functionality**
- ✅ File upload triggers AI recommendation
- ✅ Tab 1 shows AI-recommended plot with pre-filled parameters
- ✅ Tab 2 shows manual plot library selection
- ✅ Data filter updates plot when applied
- ✅ All plot parameters controllable from sidebar
- ✅ AI insights opt-in working
- ✅ Performance: < 2 seconds for AI recommendation

### **User Experience**
- ✅ Clear visual hierarchy
- ✅ Intuitive tab navigation
- ✅ Responsive filter controls
- ✅ No overwhelming AI prompts
- ✅ Fast, snappy interactions

### **AI Efficiency**
- ✅ < 200 tokens per standard operation
- ✅ Heavy AI usage only when opted-in
- ✅ Smart caching prevents redundant calls
- ✅ Graceful degradation if AI unavailable

---

## 🚀 **Next Steps**

### **Ready to Start?**
1. Review this plan
2. Approve or adjust constraints
3. Begin with Sprint 1 (Core Layout)
4. Iterate based on feedback

### **Questions to Resolve**
1. Should we keep debug panel or remove it?
2. Preferred data filter UI style (minimal vs comprehensive)?
3. Maximum number of AI plot suggestions to show?
4. Should chatbot stay in sidebar or move to main area?

---

**Status**: Planning Complete ✅  
**Total Estimate**: ~13 hours (2-3 working days)  
**Risk Level**: Low (minimal structural changes)  
**Backward Compatibility**: High (preserves existing architecture)
