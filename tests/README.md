# 🧪 SKAI-DASH Tests

This folder contains test files and test data for SKAI-DASH.

---

## 📂 **Structure**

```
tests/
├── README.md (this file)
├── optical_engineering_workflows.py  # Domain-specific test scenarios
└── data/                              # Test datasets
    ├── fiber_optic_test.csv
    ├── laser_characterization.csv
    ├── optical_measurements.csv
    ├── optical_network.csv
    ├── oscilloscope.csv
    └── spectrum_analyzer.csv
```

---

## 🧪 **Test Files**

### **optical_engineering_workflows.py**
Domain-specific test scenarios for optical engineering data.

**What it tests**:
- Spectrum analyzer data analysis
- Oscilloscope data visualization
- Optical measurements processing
- Laser characterization workflows
- Fiber optic test results
- Optical network analysis

**Usage**:
```python
from tests.optical_engineering_workflows import run_scenario

# Run specific test scenario
run_scenario("spectrum_analyzer", data_file="tests/data/spectrum_analyzer.csv")
```

---

## 📊 **Test Data**

### **Available Datasets**:

1. **spectrum_analyzer.csv**
   - Frequency sweep data
   - Power measurements
   - Device characterization

2. **oscilloscope.csv**
   - Time-series waveforms
   - Voltage measurements
   - Signal analysis

3. **optical_measurements.csv**
   - Wavelength vs power
   - Temperature effects
   - Device performance

4. **laser_characterization.csv**
   - Laser output characteristics
   - Wavelength stability
   - Power vs current

5. **fiber_optic_test.csv**
   - Fiber loss measurements
   - Wavelength-dependent losses
   - Quality metrics

6. **optical_network.csv**
   - Network topology data
   - Node connections
   - Performance metrics

---

## 🎯 **Running Tests**

### **Quick Test**:
```bash
# Launch application
launch_skai_dash.bat

# In the UI:
1. Click "Load Example Data"
2. Select any optical dataset
3. Verify AI recommendations
4. Create plots manually
```

### **Comprehensive Testing**:
Follow the [../docs/TESTING_GUIDE.md](../docs/TESTING_GUIDE.md)

---

## ✅ **Test Checklist**

Use this for manual testing:

### **Basic Functionality**:
- [ ] Application launches successfully
- [ ] Data loads from CSV files
- [ ] AI provides 3 recommendations
- [ ] Manual plot selection works
- [ ] Plots display correctly

### **Plot Types** (test with optical_measurements.csv):
- [ ] Scatter plot
- [ ] Line plot
- [ ] Bar plot
- [ ] Histogram
- [ ] Box plot
- [ ] Violin plot

### **Data Filters**:
- [ ] Numeric filters work
- [ ] Categorical filters work
- [ ] Multiple filters combine correctly
- [ ] Filtered data updates plots

### **AI Recommendations**:
- [ ] Recommendations appear
- [ ] Plot types are appropriate
- [ ] Column mappings are valid
- [ ] Recommendations update with filters

---

## 🔬 **Test Scenarios**

### **Scenario 1: Spectrum Analyzer**
**Data**: `spectrum_analyzer.csv`  
**Expected**:
- AI suggests line plot (frequency vs power)
- Scatter plot for device comparison
- Box plot for power distribution

### **Scenario 2: Oscilloscope**
**Data**: `oscilloscope.csv`  
**Expected**:
- AI suggests line plot (time series)
- Histogram for voltage distribution
- Multiple traces with color grouping

### **Scenario 3: Optical Measurements**
**Data**: `optical_measurements.csv`  
**Expected**:
- Scatter plot (wavelength vs power)
- Color by temperature or device
- Box plot for efficiency comparison

---

## 📈 **Adding New Tests**

### **1. Create Test Data**:
```python
import pandas as pd
import numpy as np

# Generate test data
data = pd.DataFrame({
    'wavelength': np.linspace(400, 700, 100),
    'power': np.random.rand(100) * 10,
    'device': np.random.choice(['A', 'B', 'C'], 100)
})

# Save to tests/data/
data.to_csv('tests/data/my_test.csv', index=False)
```

### **2. Add Test Scenario**:
Edit `optical_engineering_workflows.py`:
```python
def test_my_scenario(df):
    """Test my new scenario"""
    # Verify data structure
    assert 'wavelength' in df.columns
    assert 'power' in df.columns
    
    # Run analysis
    # ...
```

### **3. Document in TESTING_GUIDE**:
Add to [../docs/TESTING_GUIDE.md](../docs/TESTING_GUIDE.md)

---

## 🐛 **Reporting Issues**

When reporting test failures, include:
1. **Test file**: Which dataset
2. **Expected**: What should happen
3. **Actual**: What actually happened
4. **Steps**: How to reproduce
5. **Screenshot**: If visual issue
6. **Terminal output**: Any error messages

---

## 🆘 **Troubleshooting**

### **Test data not found**:
```bash
# Verify files exist
ls tests/data/

# If missing, they're in data/synthetic/
cp data/synthetic/optical_measurements.csv tests/data/
```

### **Import errors**:
```bash
# Add project root to PYTHONPATH
set PYTHONPATH=c:\Users\shafee.khan_nubis-co\skai-dash
python tests/optical_engineering_workflows.py
```

---

## 📚 **Related Documentation**

- **Testing Guide**: [../docs/TESTING_GUIDE.md](../docs/TESTING_GUIDE.md)
- **Synthetic Data**: `../data/synthetic/`
- **Example Data in UI**: Load via "Load Example Data" button

---

**Last Updated**: October 10, 2025  
**Test Coverage**: Optical Engineering Domain

