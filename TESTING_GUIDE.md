# 🧪 JSON-Driven Architecture - Testing Guide

**Purpose**: Guide for testing the newly implemented JSON-driven plotting system

---

## 🚀 **Quick Start**

### **1. Launch Application**
```bash
launch_skai_dash.bat
```

**Expected**: Application opens in browser at `http://localhost:8501`

---

## ✅ **Test Checklist**

### **Test 1: AI Recommendations - Basic Plots**

**Steps**:
1. Click "Load Example Data" → Select "Optical Measurements"
2. Wait for AI recommendations to appear in "🤖 AI Recommended" tab
3. Check that 3 plots are suggested
4. Verify plot types are relevant (should be scatter, box, line, etc.)

**Expected Result**:
- ✅ 3 recommendations displayed
- ✅ Plot types from JSON library (scatter, histogram, box, etc.)
- ✅ X/Y/Color axes are valid column names
- ✅ Reasoning makes sense
- ✅ Confidence scores shown

**What to Check**:
- Are the x and y axes appropriate for the data?
- Is the color_by column categorical?
- Does the plot actually display?

---

### **Test 2: Manual Plot Selection - Dynamic Categories**

**Steps**:
1. Go to "📚 Plot Library" tab
2. Open the "Plot Category" dropdown
3. Select each category and note available plots

**Expected Result**:
- ✅ Categories display with icons:
  - 📊 Basic
  - 📈 Distribution
  - 🎨 Specialized
  - 🎲 3D & Spatial
  - 🌳 Hierarchical
- ✅ Each category shows description
- ✅ Plot buttons appear for category

**What to Check**:
- Do categories load from JSON?
- Are plots organized correctly?
- Can you click on each plot button?

---

### **Test 3: Manual Plot Creation - Scatter**

**Steps**:
1. In "📚 Plot Library" tab, select "📊 Basic" category
2. Click "Scatter" button
3. Configure:
   - X-Axis: `wavelength`
   - Y-Axis: `power`
   - Color By: `device_type`
   - Size By: `efficiency`
4. Click "🎨 Create Plot"

**Expected Result**:
- ✅ Plot displays with:
  - X-axis showing wavelength values
  - Y-axis showing power values
  - Points colored by device_type
  - Point sizes vary by efficiency
- ✅ Success message: "✅ Scatter plot created!"

**What to Check**:
- Does the plot match the selected parameters?
- Are colors applied correctly?
- Do sizes vary appropriately?

---

### **Test 4: Manual Plot Creation - Histogram**

**Steps**:
1. Select "📈 Distribution" category
2. Click "Histogram" button
3. Configure:
   - X-Axis: `efficiency`
   - Color By: `device_type`
4. Click "🎨 Create Plot"

**Expected Result**:
- ✅ Histogram displays with:
  - Distribution of efficiency values
  - Different colors for each device_type
- ✅ Success message displayed

**What to Check**:
- Is the distribution shape visible?
- Are different device types distinguishable?

---

### **Test 5: Manual Plot Creation - Box Plot**

**Steps**:
1. Select "📈 Distribution" category
2. Click "Box" button
3. Configure:
   - X-Axis: `device_type`
   - Y-Axis: `power`
   - Color By: `device_type`
4. Click "🎨 Create Plot"

**Expected Result**:
- ✅ Box plot displays with:
  - Boxes for each device_type
  - Power distribution shown
  - Quartiles, median, outliers visible

**What to Check**:
- Are boxes grouped by device_type?
- Are outliers marked?
- Is the median line visible?

---

### **Test 6: AI Recommendation - With Filters**

**Steps**:
1. In the right column ("📊 Data Preview"), apply filters:
   - Filter `device_type` to only "A"
   - Filter `wavelength` range to 500-600
2. Go back to "🤖 AI Recommended" tab
3. Click "🔄 Update AI Recommendation" button

**Expected Result**:
- ✅ New recommendations appear
- ✅ Recommendations reflect filtered data
- ✅ Plot axes still valid

**What to Check**:
- Did AI suggestions change?
- Do plots work with filtered data?
- Are column names still valid?

---

### **Test 7: Plot Controls - Dynamic Update**

**Steps**:
1. With an AI-recommended plot displayed
2. Expand "🎨 Plot Controls"
3. Change X-Axis to different column
4. Change Color By to different column

**Expected Result**:
- ✅ Plot updates immediately
- ✅ New axes applied
- ✅ Colors change appropriately

**What to Check**:
- Does the plot update without clicking "Create"?
- Are all column options available?

---

### **Test 8: Upload Custom Data**

**Steps**:
1. Prepare a CSV file with:
   - 2-3 numeric columns
   - 1-2 categorical columns
2. Click "📤 Upload CSV/Excel File"
3. Upload your file
4. Wait for AI recommendations

**Expected Result**:
- ✅ Data loads successfully
- ✅ AI provides 3 recommendations
- ✅ Recommendations match your data structure
- ✅ Manual plot selection works

**What to Check**:
- Are column names recognized?
- Do suggested x/y axes make sense?
- Can you create manual plots?

---

### **Test 9: Error Handling - Invalid Plot**

**Steps**:
1. Go to "📚 Plot Library" → "🎲 3D & Spatial"
2. Try creating a 3D plot (scatter_3d)
3. If your data doesn't have 3 numeric columns, what happens?

**Expected Result**:
- ✅ Error message displayed (not a crash)
- ✅ Explanation of what went wrong
- ✅ Application still functional

**What to Check**:
- Is error message helpful?
- Can you continue using the app?

---

### **Test 10: Performance - Large Dataset**

**Steps**:
1. Upload or generate dataset with 10,000+ rows
2. Request AI recommendations
3. Create scatter plot
4. Measure time to display

**Expected Result**:
- ✅ AI response within 5-10 seconds
- ✅ Plot renders within 2-3 seconds
- ✅ Interactions remain smooth

**What to Check**:
- Is there noticeable lag?
- Does the app become unresponsive?

---

## 🐛 **Known Limitations** (To Be Enhanced)

### **1. Incomplete JSON Enhancements**
**Status**: 6/18 plot types fully enhanced in JSON

**Fully Enhanced**:
- scatter, line, bar, histogram, box, violin

**Partially Enhanced** (need `parameter_mapping` and `default_selection_rules`):
- heatmap, pie, area, density_heatmap, scatter_3d, line_3d, surface, parallel_coordinates, parallel_categories, sunburst, treemap, funnel, waterfall

**Impact**: 
- Partially enhanced plots will work but may not have optimal parameter defaults
- AI can still suggest them
- Manual selection works

**Fix**: Update `plot_library.json` with complete metadata for remaining plots

---

### **2. Datetime Column Handling**
**Status**: Partially implemented

**What Works**:
- Datetime columns detected in `SmartParameterSelector`
- `first_datetime` priority rule exists

**What Needs Work**:
- Line plots should prefer datetime columns for x-axis
- Time-series specific suggestions

**Impact**:
- Time-series data may not get optimal suggestions

**Fix**: Enhance datetime detection and add time-series specific rules

---

### **3. Hierarchical Plots** (sunburst, treemap)
**Status**: Structure in place, needs testing

**Requirements**:
- Need `path` parameter (list of columns for hierarchy)
- Need proper data structure (parent-child relationships)

**Impact**:
- These plots may not work with flat data
- Need specific data format

**Fix**: Add validation and data structure checking

---

## 📊 **Success Metrics**

### **Immediate Success** (This Sprint):
- ✅ All basic plots (scatter, line, bar, histogram, box) work flawlessly
- ✅ AI recommendations are appropriate
- ✅ Manual plot selection is intuitive
- ✅ Categories load dynamically from JSON
- ✅ No hardcoded plot types in Python code

### **Next Sprint**:
- 🔄 All 18 plot types fully enhanced in JSON
- 🔄 Datetime handling improved
- 🔄 Hierarchical plots tested
- 🔄 Performance optimized for 100K+ rows

---

## 🛠️ **Debugging Tips**

### **Issue: AI Recommendations Not Showing**
**Check**:
1. Is AI client connected? (Check for warning at top)
2. Is data loaded? (Check right column for data preview)
3. Check terminal for errors

**Fix**:
- If AI offline: Use manual plot selection
- Check `config.yaml` for correct AI endpoint

---

### **Issue: Plot Not Displaying**
**Check**:
1. Are x/y axes selected?
2. Are column names valid?
3. Check terminal for error messages

**Fix**:
- Try different column combinations
- Check data types (numeric vs categorical)

---

### **Issue: Wrong Plot Type Suggested**
**Check**:
1. Review data characteristics
2. Look at AI's reasoning
3. Check `plot_library.json` `best_for` descriptions

**Fix**:
- Update `best_for` in JSON to improve AI understanding
- Use manual plot selection as alternative

---

## 📝 **Reporting Issues**

When reporting issues, please include:

1. **What you were doing**: Step-by-step actions
2. **What you expected**: Desired outcome
3. **What happened**: Actual result
4. **Terminal output**: Copy any error messages
5. **Data characteristics**:
   - Number of rows/columns
   - Column data types
   - Sample of data (first 5 rows)
6. **Screenshot**: If visual issue

---

## ✅ **Test Summary Template**

Use this template to report test results:

```markdown
## Test Results - [Your Name] - [Date]

### Environment:
- OS: Windows 10
- Python Version: 3.11
- Launch Method: launch_skai_dash.bat

### Tests Performed:
- [x] Test 1: AI Recommendations - PASS
- [x] Test 2: Manual Plot Selection - PASS
- [ ] Test 3: Manual Plot Creation (Scatter) - FAIL (reason: ...)
- [x] Test 4: Manual Plot Creation (Histogram) - PASS
...

### Issues Found:
1. **Issue #1**: AI suggested invalid column name
   - **Expected**: Valid column from dataset
   - **Actual**: Column "temp" suggested, but data has "temperature"
   - **Severity**: Minor (auto-corrected)

2. **Issue #2**: Scatter plot size parameter not working
   - **Expected**: Point sizes vary by selected column
   - **Actual**: All points same size
   - **Severity**: Major

### Overall Assessment:
- **AI Recommendations**: 8/10
- **Manual Plots**: 9/10
- **User Experience**: 9/10
- **Performance**: 7/10

### Comments:
- System works well for basic plots
- Categories are intuitive
- Would like to see more plot types tested
```

---

## 🎯 **Next Steps After Testing**

Based on test results:

1. **If All Tests Pass**:
   - Move to enhancing remaining 12 plot types in JSON
   - Test with real optical engineering workflows
   - Optimize performance

2. **If Issues Found**:
   - Prioritize fixes based on severity
   - Re-test after fixes
   - Document workarounds

3. **Future Enhancements**:
   - Add more plot customization options
   - Implement plot templates
   - Add export functionality

---

**Happy Testing!** 🎉

Report results and let's make SKAI-DASH even better!

