# 🛠️ SKAI-DASH Utility Scripts

This folder contains utility scripts for managing and maintaining SKAI-DASH.

---

## 📋 **Available Scripts**

### **🔗 create_shortcut.py**
Creates a desktop shortcut for launching SKAI-DASH.

**Usage**:
```bash
python scripts/create_shortcut.py
```

**What it does**:
- Creates a Windows desktop shortcut
- Points to `launch_skai_dash.bat`
- Allows one-click application launch

---

### **🔧 setup_environment.py**
Sets up the Python virtual environment and installs dependencies.

**Usage**:
```bash
python scripts/setup_environment.py
```

**What it does**:
- Creates virtual environment at `C:\work\nubis_venv`
- Installs all requirements from `requirements.txt`
- Prepares environment for first run

**Note**: This is automatically run by `launch.py` if needed.

---

### **🛑 stop_streamlit.py**
Stops all running Streamlit processes and frees up ports.

**Usage**:
```bash
python scripts/stop_streamlit.py
```

**Options**:
```bash
python scripts/stop_streamlit.py --port 8501  # Free specific port
```

**What it does**:
- Kills all Streamlit processes
- Frees up port 8501 (or specified port)
- Useful if app doesn't shut down cleanly

---

### **🔄 switch_ai_model.py**
Switches between configured AI models.

**Usage**:
```bash
python scripts/switch_ai_model.py
```

**What it does**:
- Lists available AI models from `config.yaml`
- Allows switching between primary/temporary/fallback
- Updates active model in configuration

**AI Models**:
- **Primary**: Local Ollama (default)
- **Temporary**: Colab + Cloudflare (backup)
- **Fallback**: Alternative endpoint

---

### **🧪 test_connection.py**
Tests connection to the currently active AI model.

**Usage**:
```bash
python scripts/test_connection.py
```

**What it does**:
- Reads active model from `config.yaml`
- Sends test prompt
- Verifies response
- Reports connection status

**Use when**:
- Setting up new AI model
- Troubleshooting AI issues
- Verifying configuration

---

### **🔄 restart_app.py**
Restarts the SKAI-DASH application.

**Usage**:
```bash
python scripts/restart_app.py
```

**What it does**:
- Stops running Streamlit processes
- Cleans up port 8501
- Relaunches application

---

## 🚀 **Quick Commands**

```bash
# First-time setup
python scripts/setup_environment.py

# Create desktop shortcut
python scripts/create_shortcut.py

# Test AI connection
python scripts/test_connection.py

# Switch AI model
python scripts/switch_ai_model.py

# Stop application
python scripts/stop_streamlit.py

# Restart application
python scripts/restart_app.py
```

---

## 📖 **Related Documentation**

- **AI Setup**: See [../docs/OLLAMA_API_GUIDE.md](../docs/OLLAMA_API_GUIDE.md)
- **Colab Backup**: See [../colab_ai_model/](../colab_ai_model/)
- **Configuration**: Edit `../config.yaml`

---

## 🆘 **Troubleshooting**

### **Script not found**
Make sure you're running from the project root:
```bash
cd c:\Users\shafee.khan_nubis-co\skai-dash
python scripts/script_name.py
```

### **Permission denied**
Run as administrator or check file permissions.

### **Import errors**
Activate virtual environment first:
```bash
C:\work\nubis_venv\Scripts\activate
python scripts/script_name.py
```

---

**Last Updated**: October 10, 2025

