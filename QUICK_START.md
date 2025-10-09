# SKAI-DASH Quick Start Guide
## Version 2.0 - Streamlined Edition

## 🚀 Launch the Application

### Option 1: Python Launcher (Recommended)
```bash
python launch.py
```

**Auto-Features**: 
- Frees up port 8501 automatically
- Sets up virtual environment
- Installs dependencies
- Tests AI connection

### Option 2: Windows Batch File
```bash
launch_skai_dash.bat
```
Or just double-click `launch_skai_dash.bat` in File Explorer.

---

## 📖 **New User Workflow** (v2.0)

### Step 1: Upload Your Data
1. Look at **sidebar** → "📁 Upload Data"
2. Choose CSV or Excel file
3. Wait 2-3 seconds for AI analysis

### Step 2: View AI Recommendations  
1. **Left column** shows two tabs
2. **Tab 1 (🤖 AI Recommended)** is active
3. See **top 3 plot suggestions**:
   ```
   ○ Scatter - Shows relationship... (90%)
   ○ Line - Shows trend... (75%)
   ○ Box - Shows distribution... (70%)
   ```
4. **Select one** → Plot displays instantly!

### Step 3: Customize (Optional)
**Sidebar controls appear automatically**:
- X-Axis: [Dropdown with AI default]
- Y-Axis: [Dropdown with AI default]
- Color By: [Dropdown] or None
- Size By: [Dropdown] or None
- Advanced Options: Faceting

**Change any control** → Plot updates immediately!

### Step 4: Filter Data (Optional)
**Right column** shows your data:
1. Check "🔍 Add filters"
2. Select columns to filter
3. Use sliders, search boxes, dropdowns
4. Data table updates in real-time
5. Click "🔄 Update AI Recommendation" button

### Step 5: Manual Mode (Optional)
- Switch to **Tab 2 (📚 Plot Library)**
- Choose plot type manually
- Configure everything yourself
- No AI assistance

### Step 6: Deep Insights (Optional)
**Want more analysis?**
1. Sidebar → "🧠 AI Deep Insights"
2. Expand and check "Enable"
3. Get detailed AI analysis
4. Statistical patterns, correlations, recommendations

**Default**: OFF to save AI resources

## 🛑 Stop Running Application

### Automatic Cleanup
The launcher now automatically frees up port 8501 before starting. Just run:
```bash
python launch.py
```

### Manual Cleanup (If Needed)
If you need to stop processes without launching:
```bash
python stop_streamlit.py
```

This will:
- Find and kill processes on port 8501
- Find and kill all Streamlit processes
- Free up the port for a fresh start

## 🔄 Switch AI Models

### Check Current Model
```bash
python switch_ai_model.py current
```

### Switch to Different Model
```bash
# Switch to primary (local Ollama)
python switch_ai_model.py switch primary

# Switch to temporary (cloud)
python switch_ai_model.py switch temporary

# Switch to fallback (local backup)
python switch_ai_model.py switch fallback
```

### List Available Models
```bash
python switch_ai_model.py list
```

## 🧪 Test Connections

### Test AI Connection
```bash
python test_connection.py
```

### Test Environment Setup
```bash
python setup_environment.py
```

## 📝 Common Commands

### Launch with Options
```bash
# Launch with debug mode
python launch.py --debug

# Launch on different port
python launch.py --port 8502

# Skip environment checks
python launch.py --skip-env-check

# Show help
python launch.py --help
```

## 🔧 Troubleshooting

### Problem: Port Already in Use
**Solution:**
The launcher automatically handles this! Just run:
```bash
python launch.py
```

If issues persist:
```bash
python stop_streamlit.py
python launch.py --port 8502
```

### Problem: AI Connection Failed
**Solution:**
```bash
# Check current model
python switch_ai_model.py current

# Test connection
python test_connection.py

# Switch to backup model if needed
python switch_ai_model.py switch temporary
```

### Problem: Missing Dependencies
**Solution:**
```bash
# Run environment setup
python setup_environment.py

# Or manually install
pip install -r requirements.txt
```

### Problem: Virtual Environment Not Found
**Solution:**
```bash
# Let launcher create it automatically
python launch.py

# Or create manually
python setup_environment.py
```

## 📂 Important Files

| File | Purpose |
|------|---------|
| `launch.py` | Main application launcher |
| `launch_skai_dash.bat` | Windows batch launcher |
| `stop_streamlit.py` | Stop running Streamlit processes |
| `switch_ai_model.py` | Switch between AI models |
| `test_connection.py` | Test AI model connection |
| `setup_environment.py` | Set up virtual environment |
| `config.yaml` | Application configuration |

## 🌐 Access the Application

Once launched, the application will automatically open in your default web browser at:
```
http://localhost:8501
```

If it doesn't open automatically, navigate to this URL manually.

## 💡 Tips

1. **First Time Setup**: Just run `python launch.py` - it will automatically set up everything
2. **Quick Launch**: Use `launch_skai_dash.bat` for one-click startup on Windows
3. **Port Busy**: Run `python stop_streamlit.py` before launching
4. **Different Port**: Use `python launch.py --port 8502` if 8501 is always busy
5. **Debug Mode**: Add `--debug` flag to see detailed logs

## 🆘 Getting Help

### Show Launcher Help
```bash
python launch.py --help
```

### Show Model Switcher Help
```bash
python switch_ai_model.py
```

### Check Application Status
- Open `http://localhost:8501` in your browser
- Check the terminal for status messages
- Look for error messages in the console

## 📚 Documentation

- **Full README**: `README.md`
- **AI Model Setup**: `AI_MODEL_UPDATE_NOTES.md`
- **Launcher Details**: `LAUNCHER_UPDATE_NOTES.md`
- **Project Specification**: `PROJECT_SPECIFICATION.md`

---

**Need Help?** Check the troubleshooting section or refer to the full README.md
