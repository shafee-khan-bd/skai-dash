# Remaining Tasks for SKAI-DASH v2.0

## ❌ **Incomplete Features**

### 1. **Tab 2: Manual Plot Library Selector**
**Status**: Placeholder only  
**Current**: Shows info message "Coming in Sprint 2"  
**Needed**: Full plot library browser with manual selection  
**Priority**: HIGH (user-facing incomplete feature)

### 2. **Visualization Controller - Default Plot Issue**
**Status**: Still using old method causing Plotly errors  
**Error**: `Plotly Express cannot process wide-form data with columns of different type`  
**Location**: `src/ui/visualization_controller.py` line 265  
**Priority**: HIGH (causes errors in Tab 2)

---

## ✅ **Completed Tasks** (Review)

### Sprint 1: Core Layout
- ✅ Columns reversed
- ✅ Tabs added to left column  
- ✅ Dynamic data filtering integrated

### Sprint 2: AI Integration
- ✅ AI plot recommendation engine
- ✅ Filter update detection
- ✅ Top 3 suggestions with selection

### Sprint 3: Widget Enhancement
- ✅ Complete sidebar controls
- ✅ Smart defaults from AI

### Sprint 4: Polish
- ✅ Opt-in AI insights
- ✅ Debug cleanup (mostly)
- ✅ Documentation

---

## 🔧 **What Needs to Be Done**

### Task A: Complete Tab 2 - Manual Plot Selector
**Implement**:
1. Show all available plot types from `plot_library.json`
2. Grid layout with plot type cards
3. Click to select plot type
4. Show required parameters for selected plot
5. Sidebar controls auto-populate
6. Create plot button

**Files to Modify**:
- `src/ui/main_app.py` - `render_manual_plot_selector()` method

**Estimate**: 1-2 hours

---

### Task B: Fix Visualization Controller Default Plot
**Implement**:
- Apply same fix as `dynamic_visualization_controller.py`
- Intelligent column selection
- Proper error handling
- Graceful fallbacks

**Files to Modify**:
- `src/ui/visualization_controller.py` - `_create_default_plot()` method

**Estimate**: 30 minutes

---

### Task C: Remove Remaining Debug Messages
**Found**:
- `[DEBUG] [DEBUG]` - Double debug prefix (remnants)
- `[ERROR] [ERROR]` - Double error prefix
- Other debug messages

**Files to Clean**:
- `src/ui/visualization_controller.py`
- `src/ui/dynamic_visualization_controller.py`

**Estimate**: 15 minutes

---

## 📊 **Summary**

### Incomplete Features:
1. ❌ Tab 2: Manual Plot Selector (HIGH PRIORITY)
2. ❌ Fix visualization controller errors (HIGH PRIORITY)
3. ❌ Clean remaining debug messages (MEDIUM PRIORITY)

### Total Remaining Work:
**Estimate**: 2-3 hours

### Impact:
- **Critical**: Tab 2 shows placeholder instead of working feature
- **Error-prone**: Old visualization controller causes Plotly errors
- **Polish**: Some debug messages still present

---

## 🎯 **Recommended Order**

1. **Fix visualization controller** (30 min) - Stops errors
2. **Complete Tab 2** (2 hours) - Core feature completion
3. **Clean debug messages** (15 min) - Final polish

**Total**: ~2.75 hours to full completion

---

**Status**: 3 tasks remaining for true v2.0 completion
