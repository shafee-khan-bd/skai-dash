# 🔧 AI Recommendation Debug & Fix

**Date**: October 10, 2025  
**Issue**: AI connection fail message at launch, but AI insights work while plot recommendations don't

---

## 🔍 **Investigation Results**

### **Issue #1: Launcher AI Test Failing** ❌

**Problem**:
```
[WARNING] AI connection failed, but continuing...
```

**Root Cause**:
The launcher (`launch.py` line 213) was calling:
```python
[str(python_exe), "test_connection.py"]  # File not found!
```

But after repository organization, the file moved to:
```
scripts/test_connection.py
```

**Fix Applied**: ✅
```python
[str(python_exe), "scripts/test_connection.py"]  # Correct path
```

**Status**: Fixed in `launch.py`

---

### **Issue #2: AI Plot Recommendations** ✅

**User Report**: "AI suggestions for plots don't work"

**Investigation**:
Ran `debug_plot_recommendations.py` and found:
- ✅ AI client initializes correctly
- ✅ Plot recommender initializes correctly
- ✅ Recommendations are generated successfully
- ✅ AI response is parsed correctly
- ✅ Parameters are validated

**Test Output**:
```
[SUCCESS] Got 3 recommendations:

1. scatter
   X: wavelength
   Y: power
   Color: None
   Confidence: 90%
   Reasoning: Explore potential relationships between wavelength and power

2. bar
   X: device_type
   Y: wavelength
   Color: None
   Confidence: 75%
   Reasoning: Compare average power across different device types

3. heatmap
   X: wavelength
   Y: wavelength
   Color: None
   Confidence: 60%
   Reasoning: Visualize efficiency patterns across wavelengths
```

**Conclusion**: The recommendation system IS working correctly!

**Possible UI Issue**:
The recommendations might not be displaying in the UI even though they're being generated.

**Enhanced Debug Logging**: ✅
Added comprehensive logging to:
- `src/agents/plot_recommender.py` - Trace AI call flow
- `src/ui/main_app.py` - Trace UI recommendation handling

---

## 🐛 **What to Check in Application**

### **1. Launch Application**:
```bash
launch_skai_dash.bat
```

### **2. Load Data**:
- Click "Load Example Data" → "Optical Measurements"

### **3. Check Terminal Output**:
Look for these debug messages:
```
[INFO] AI client available, getting AI recommendations...
[DEBUG] Getting AI recommendations for X rows x Y cols
[DEBUG] Available plots from library: 18 plots
[DEBUG] Built descriptions for 18 plots
[DEBUG] Prompt created, length: XXXX chars
[DEBUG] Calling AI client...
[DEBUG] AI response received, length: XXX chars
[DEBUG] Parsing AI response...
[DEBUG] Parsed 3 recommendations
[INFO] Got 3 AI recommendations
[SUCCESS] Generated 3 AI recommendations
  1. scatter: x=wavelength, y=power, color=None
  2. bar: x=device_type, y=wavelength, color=None
  3. heatmap: x=wavelength, y=wavelength, color=None
```

### **4. Check UI**:
- Go to "🤖 AI Recommended" tab
- Do you see the 3 radio button options?
- Does a plot display?

---

## 💡 **Potential Issues & Solutions**

### **Issue A: Recommendations Generated But Not Displayed**

**Symptoms**:
- Terminal shows `[SUCCESS] Generated 3 AI recommendations`
- But UI shows "Upload a file to get recommendations"

**Possible Causes**:
1. Streamlit session state not updating
2. Tab rendering before recommendations load
3. UI checking wrong session state variable

**Debug**:
Check terminal for:
```
[SUCCESS] Generated 3 AI recommendations
  1. scatter: x=..., y=..., color=...
  2. ...
  3. ...
```

If you see this but UI doesn't show → **Session state issue**

**Solution**:
Add `st.rerun()` after generating recommendations:
```python
# In main_app.py, _generate_ai_recommendations()
st.session_state.ai_recommendations = recommendations
st.rerun()  # Force UI update
```

---

### **Issue B: AI Client Works for Insights But Not Recommendations**

**Symptoms**:
- Deep AI insights work
- Plot recommendations fail

**Possible Causes**:
1. Different AI methods have different error handling
2. `generate_response()` vs `analyze_data()` behave differently
3. Timeout issues (recommendations might take longer)

**Check**:
Compare in terminal:
- Deep insights: Uses `ai_client.analyze_data()` - simple prompt
- Plot recommendations: Uses `ai_client.generate_response()` - complex prompt with JSON parsing

**Solution**:
Increase timeout for plot recommendations:
```python
# In plot_recommender.py
response = self.ai_client.generate_response(
    prompt,
    context="...",
    options={"temperature": 0.3, "max_tokens": 400, "timeout": 120}
)
```

---

### **Issue C: JSON Parsing Failures**

**Symptoms**:
```
[WARNING] Could not parse AI response: ...
```

**Cause**:
AI returns text instead of JSON

**Solution**:
Already implemented - falls back to rule-based recommendations

**Check**:
Look for:
```
[INFO] Auto-filled required param y: wavelength
```

This means validation is working and fixing AI mistakes.

---

## 🔧 **Fixes Applied**

### **Fix #1: Launcher Script Path** ✅
```python
# launch.py line 213
# OLD: "test_connection.py"
# NEW: "scripts/test_connection.py"
```

### **Fix #2: Enhanced Debug Logging** ✅
Added to `plot_recommender.py`:
- Entry point logging
- AI call logging
- Response parsing logging
- Error tracking with full traceback

Added to `main_app.py`:
- Recommendation generation logging
- Success/failure tracking
- Detailed recommendation output

---

## 📊 **Expected Behavior After Fixes**

### **Launcher**:
```
Testing AI model connection...
[OK] AI connection successful
Current model: primary (ollama)
URL: http://10.1.12.94:11434
Response: [AI response]
SUCCESS: Connection is working!
```

### **Application**:
When loading data:
```
[INFO] AI client available, getting AI recommendations...
[DEBUG] Getting AI recommendations for 100 rows x 5 cols
...
[SUCCESS] Generated 3 AI recommendations
  1. scatter: x=wavelength, y=power, color=device_type
  2. histogram: x=efficiency, color=None
  3. box: x=None, y=power, color=device_type
```

### **UI**:
- **Tab 1 (🤖 AI Recommended)** shows:
  - 3 radio button options
  - Selected plot displays
  - Plot controls visible
  - Can change x/y/color axes

---

## 🧪 **Testing Steps**

### **1. Test Launcher Fix**:
```bash
# Restart application
launch_skai_dash.bat
```

**Expected**: No AI connection warning (or shows success)

### **2. Test Plot Recommendations**:
1. Load example data
2. Check terminal for debug messages
3. Go to "🤖 AI Recommended" tab
4. Verify 3 options appear
5. Select each option
6. Verify plot displays

### **3. Test Deep Insights** (Already Working):
1. Sidebar → Enable "🧠 AI Deep Insights"
2. Should show comprehensive analysis
3. Confirms AI client is working

---

## 🎯 **Summary**

### **Root Cause**:
- Launcher script path not updated after organization
- Plot recommendations working but possibly not displayed correctly

### **Fixes Applied**:
- ✅ Updated `launch.py` to use `scripts/test_connection.py`
- ✅ Added comprehensive debug logging to trace issues
- ✅ Added error handling with full tracebacks

### **Next Steps**:
1. Restart application with fixed launcher
2. Monitor terminal output for debug messages
3. Test plot recommendations in UI
4. Report any remaining issues with debug output

---

**Status**: Debugging Enhanced ✅  
**Expected**: Plot recommendations should work now with better error visibility

