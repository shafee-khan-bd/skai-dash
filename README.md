# SKAI-DASH
**AI-Powered Data Visualization Tool with Agentic Capabilities**

A sophisticated data visualization platform that combines AI-driven insights with interactive dashboards, specifically designed for optical engineering and technical data analysis.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Virtual Environment (recommended: `C:\work\nubis_venv`)
- AI Model endpoint (Ollama or OpenAI-compatible)

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd skai-dash

# Activate virtual environment (Windows)
C:\work\nubis_venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Launch Application

#### Option 1: One-Click Launcher (Recommended)
```bash
# Windows - Double-click or run from command line
launch_skai_dash.bat

# Cross-platform Python launcher
python launch.py
```

#### Option 2: Direct Launch
```bash
# Run the Streamlit application directly
streamlit run src/ui/main_app.py

# Or use the simple launcher script
python run_app.py
```

#### Option 3: Setup Environment
```bash
# Set up virtual environment and dependencies automatically
python scripts/setup_environment.py
```

#### Option 4: Create Desktop Shortcut
```bash
# Create a desktop shortcut for one-click access
python scripts/create_shortcut.py
```

### Launcher Features

The launcher automatically:
- ✅ **Creates virtual environment** at `C:\work\nubis_venv` (Windows) or `~/nubis_venv` (Linux/Mac)
- ✅ **Installs all dependencies** from `requirements.txt`
- ✅ **Verifies installation** of all required packages
- ✅ **Frees up port 8501** by stopping old processes
- ✅ **Tests AI connection** before starting
- ✅ **Handles errors gracefully** with clear messages

### Launcher Options

#### Python Launcher
```bash
# Basic launch with automatic environment setup
python launch.py

# With debug mode
python launch.py --debug

# Custom port
python launch.py --port 8502

# Skip environment setup
python launch.py --skip-env-check

# Show help
python launch.py --help
```

#### Batch File Launcher (Windows)
```bash
# One-click launch
launch_skai_dash.bat

# The batch file automatically:
# - Creates virtual environment at C:\work\nubis_venv
# - Installs all dependencies
# - Tests AI connection
# - Starts the application
```

## 🤖 AI Model Configuration

SKAI-DASH supports multiple AI models with easy switching capabilities. The system is designed to work with both Ollama (local) and OpenAI-compatible APIs.

### Current Configuration

The application is configured with three AI models:

1. **Primary**: Original Ollama endpoint (local Mistral model)
2. **Temporary**: Cloud-based OpenAI-compatible endpoint
3. **Fallback**: Local Ollama fallback

### Switching AI Models

#### Method 1: Command Line Tool (Recommended)
```bash
# List all available models
python scripts/switch_ai_model.py list

# Show current active model
python scripts/switch_ai_model.py current

# Switch to primary (Ollama) model
python scripts/switch_ai_model.py switch primary

# Switch to temporary (cloud) model
python scripts/switch_ai_model.py switch temporary

# Switch to fallback model
python scripts/switch_ai_model.py switch fallback
```

#### Method 2: Manual Configuration
Edit `config.yaml` and change the active model:
```yaml
ai_models:
  active: "primary"  # Change this to: primary, temporary, or fallback
```

### AI Model Endpoints

#### Primary Model (Ollama)
- **URL**: `http://10.1.10.158:11434`
- **Model**: `hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M`
- **Type**: Ollama API
- **Best for**: Local development, data privacy

#### Temporary Model (Cloud)
- **URL**: `https://fishing-resistant-with-cheap.trycloudflare.com`
- **Model**: `local-mistral`
- **Type**: OpenAI-compatible API
- **Best for**: Remote access, backup when local model unavailable

#### Fallback Model (Local)
- **URL**: `http://localhost:11434`
- **Model**: `mistral:7b-instruct`
- **Type**: Ollama API
- **Best for**: Local development fallback

### Testing AI Connection
```bash
# Test current AI model connection
python scripts/test_connection.py

# Expected output for successful connection:
# Current model: temporary (openai_compatible)
# URL: https://fishing-resistant-with-cheap.trycloudflare.com
# Response: Hello! I can hear you clearly...
# SUCCESS: Connection is working!
```

## 📊 Features

### Core Capabilities (v2.0 - Streamlined Edition)
- **✨ Apply Smart Filter**: One-click intelligent filtering with auto-selected params (NEW!)
- **AI Plot Recommendations**: Smart plot suggestions with pre-filled parameters (~100 tokens)
- **Dynamic Data Filtering**: Interactive filters with auto-type detection
- **Dual Selection Modes**: AI-recommended or manual plot library selection
- **Complete Plot Controls**: X-axis, Y-axis, Color, Size, Faceting - all controllable
- **Filter-Aware AI**: Updates recommendations when data is filtered
- **Opt-In Deep Insights**: Advanced AI analysis only when requested (default: OFF)
- **Production Ready**: No debug messages, clean and professional UI

### Data Support
- **File Formats**: CSV, Excel (XLSX, XLS)
- **Data Types**: Numerical, categorical, time series, mixed data
- **Domain Specialization**: Optical engineering, electrical circuits, spectrum analysis

### Visualization Libraries
- **Primary**: Plotly (interactive charts)
- **Future**: Seaborn (static charts)
- **Chart Types**: Scatter, line, bar, histogram, box plot, violin, heatmap, 3D plots

## 🎯 Usage Guide

### Quick Start Workflow

#### 1. Upload Data
- Click "📁 Upload Data" in sidebar
- Select CSV or Excel file
- AI automatically analyzes structure (2-3 seconds)

#### 2. View AI Recommendations
- **Tab 1 (🤖 AI Recommended)** opens automatically
- See top 3 plot suggestions with confidence scores
- Select preferred plot type via radio buttons
- Plot displays instantly with AI-selected parameters

#### 3. Customize Plot
**Sidebar Controls** (automatically appear):
- **X-Axis**: Choose any column
- **Y-Axis**: Choose numeric columns
- **Color By**: Add categorical/numeric coloring
- **Size By**: Add sizing for scatter plots
- **Advanced**: Faceting for subplots

**Plot updates in real-time** as you change controls!

#### 4. Filter Data (Optional)
**Right Column**:
- Check "🔍 Add filters"
- Select columns to filter
- Use interactive sliders, dropdowns, text search
- Data table updates automatically
- Click "🔄 Update AI Recommendation" to re-analyze

#### 5. Apply Smart Filter (NEW! ✨)
**Tab 2 → Select Plot Type → Click "✨ Apply Smart Filter"**:
- **One-click intelligent filtering**
- AI detects confounders (time, device, batch, etc.)
- Auto-applies 0-3 smart filters based on data complexity
- Auto-selects best X, Y, Color parameters
- Filters visible in Data Preview - fully adjustable
- **100% reliable** (rule-based filtering)
- **Token efficient** (~100 tokens total)

**After Applying**:
- See filters in Data Preview panel
- Adjust or remove filters anytime
- Click "Create Plot" to update
- All controls work normally

#### 6. Manual Selection (Optional)
- Switch to **Tab 2 (📚 Plot Library)**
- Choose plot type manually
- Configure all parameters yourself
- Full control over visualization

#### 7. Deep Analysis (Optional)
**Sidebar → 🧠 AI Deep Insights**:
- Expand and enable checkbox
- AI provides comprehensive analysis (~500-1000 tokens)
- Statistical patterns, correlations, recommendations
- Default: OFF to save AI resources

## 🔧 Configuration

### Application Settings
Edit `config.yaml` to customize:

```yaml
# AI Model Settings
ai_models:
  active: "temporary"  # primary, temporary, fallback
  default_options:
    temperature: 0.7
    max_tokens: 500

# Application Settings
app:
  title: "SKAI-DASH"
  theme: "light"
  debug: false

# Data Processing
data:
  max_file_size_mb: 100
  supported_formats: ["csv", "xlsx", "xls"]

# Visualization
visualization:
  default_library: "plotly"
  plot_height: 500
  show_code: false
```

### Environment Variables
Create `.env` file for sensitive settings:
```env
OLLAMA_BASE_URL=http://10.1.10.158:11434
DATA_UPLOAD_PATH=./data/user_uploads/
SYNTHETIC_DATA_PATH=./data/synthetic/
```

## 🏗️ Architecture

### Project Structure
```
skai-dash/
├── 📄 README.md                    # This file - main documentation
├── 📄 QUICK_START.md              # Getting started guide
├── 📄 QUICK_REFERENCE.md          # Quick tips and commands
├── 🚀 launch_skai_dash.bat       # Windows launcher
├── 🚀 launch.py                   # Python launcher
├── ⚙️ config.yaml                 # Configuration file
├── 📋 requirements.txt            # Python dependencies
│
├── 📁 docs/                       # 📚 All documentation
│   ├── README.md                  # Documentation index
│   ├── PROJECT_SPECIFICATION.md  # Project overview
│   ├── IMPLEMENTATION_SUMMARY.md # Latest features
│   ├── PLOT_LIBRARY_COMPLETE.md  # All 18 plot types
│   ├── TESTING_GUIDE.md          # Test procedures
│   ├── OLLAMA_API_GUIDE.md       # AI setup guide
│   ├── AI_RECOMMENDATION_FLOW.md # AI system details
│   └── ...more technical docs...
│
├── 📁 src/                        # 💻 Source code
│   ├── agents/                    # AI agents
│   ├── core/                      # Core functionality
│   ├── ui/                        # Streamlit interface
│   └── utils/                     # Utilities + plot_library.json
│
├── 📁 scripts/                    # 🛠️ Utility scripts
│   ├── README.md                  # Scripts documentation
│   ├── create_shortcut.py        # Desktop shortcut creator
│   ├── setup_environment.py      # Environment setup
│   ├── stop_streamlit.py         # Stop running instances
│   ├── switch_ai_model.py        # Switch AI models
│   ├── test_connection.py        # Test AI connection
│   └── restart_app.py            # Restart application
│
├── 📁 data/                       # 📊 Data storage
│   ├── synthetic/                 # Example datasets
│   └── user_uploads/              # User uploaded files
│
├── 📁 tests/                      # 🧪 Test files
│   ├── README.md                  # Testing documentation
│   ├── optical_engineering_workflows.py
│   └── data/                      # Test datasets
│
├── 📁 templates/                  # 📋 Templates (future)
│   ├── plot_templates/
│   └── streamlit_templates/
│
└── 📁 colab_ai_model/            # ☁️ Backup AI via Colab
    └── colab_mistral_llama_setup.ipynb
```

### Key Components
- **AI Client**: Universal client supporting multiple AI endpoints
- **Data Analyzer**: Library-first approach with minimal AI dependency  
- **Plot Renderer**: Dynamic rendering for all 18 plot types from JSON
- **Event Bus**: Decoupled component communication
- **Smart Parameter Selector**: Intelligent column selection from rules

### JSON-Driven Architecture
- **Plot Library**: All plot types defined in `src/utils/plot_library.json`
- **No Hardcoding**: Add new plots by updating JSON only
- **Dynamic Rendering**: Works for any plot type automatically
- **Smart Defaults**: Rule-based parameter selection

## 📚 Documentation

### Quick Links
- **📖 [Full Documentation Index](docs/README.md)** - Complete documentation hub
- **🚀 [Quick Start Guide](QUICK_START.md)** - Get started in 5 minutes
- **📋 [Quick Reference](QUICK_REFERENCE.md)** - Commands and tips
- **🧪 [Testing Guide](docs/TESTING_GUIDE.md)** - Test procedures
- **🤖 [AI Setup Guide](docs/OLLAMA_API_GUIDE.md)** - Configure AI models
- **📊 [Plot Library](docs/PLOT_LIBRARY_COMPLETE.md)** - All 18 plot types

### For Developers
- **[Project Specification](docs/PROJECT_SPECIFICATION.md)** - Project goals and design
- **[Implementation Summary](docs/IMPLEMENTATION_SUMMARY.md)** - Latest features
- **[JSON Architecture](docs/JSON_DRIVEN_IMPLEMENTATION_COMPLETE.md)** - System architecture
- **[AI System](docs/AI_RECOMMENDATION_FLOW.md)** - AI recommendation flow

### For System Admin
- **[Scripts Documentation](scripts/README.md)** - All utility scripts
- **[Colab AI Backup](colab_ai_model/)** - Emergency AI via Cloudflare tunnel

## 🧪 Testing

### Run Test Suite
```bash
# Test AI connection
python scripts/test_connection.py

# Test optical engineering workflows
python tests/optical_engineering_workflows.py
```

### Test Data
See [tests/README.md](tests/README.md) for details on available test datasets:
- Spectrum analyzer data
- Oscilloscope measurements
- Optical measurements
- Laser characterization
- Fiber optic test results
- Optical network data

## 🚨 Troubleshooting

### Common Issues

#### AI Model Connection Failed
```bash
# Check current model
python scripts/switch_ai_model.py current

# Test connection
python scripts/test_connection.py

# Switch to different model
python scripts/switch_ai_model.py switch temporary
```

#### Application Won't Start
1. Check virtual environment activation
2. Verify all dependencies installed: `pip install -r requirements.txt`
3. Check Python version: `python --version` (requires 3.8+)

#### Port 8501 Already in Use
The launcher automatically frees up port 8501 before starting. If you still have issues:

```bash
# Manual cleanup utility
python scripts/stop_streamlit.py

# Or use a different port
python launch.py --port 8502
```

#### Data Upload Issues
1. Check file format (CSV, XLSX, XLS only)
2. Verify file size (< 100MB)
3. Check file path permissions

#### Visualization Not Showing
1. Check browser console for JavaScript errors
2. Verify Plotly installation: `pip show plotly`
3. Try refreshing the page

### Debug Mode
Enable debug mode in `config.yaml`:
```yaml
app:
  debug: true
```

This shows detailed debug information in the application.

## 🔄 Switching Between Models

### When to Switch

#### Switch to Primary (Ollama)
- **When**: Local development, data privacy requirements
- **Command**: `python scripts/switch_ai_model.py switch primary`
- **Requirements**: Ollama server running on `http://10.1.10.158:11434`

#### Switch to Temporary (Cloud)
- **When**: Primary model unavailable, remote access needed
- **Command**: `python scripts/switch_ai_model.py switch temporary`
- **Requirements**: Internet connection, cloud endpoint accessible

#### Switch to Fallback (Local)
- **When**: Both primary and temporary models unavailable
- **Command**: `python scripts/switch_ai_model.py switch fallback`
- **Requirements**: Local Ollama server on `http://localhost:11434`

### Model Comparison

| Model | Type | Speed | Privacy | Reliability |
|-------|------|-------|---------|-------------|
| Primary | Ollama | Fast | High | Depends on server |
| Temporary | Cloud | Medium | Medium | Depends on internet |
| Fallback | Ollama | Fast | High | Depends on local setup |

## 📚 Advanced Usage

### Custom AI Endpoints
Add new AI models to `config.yaml`:
```yaml
ai_models:
  custom_model:
    type: "openai_compatible"
    url: "https://your-endpoint.com"
    model: "your-model-name"
    api_key: "your-api-key"
    timeout: 60
    max_retries: 3
    api_path: "/v1/chat/completions"
```

Then switch to it:
```bash
python scripts/switch_ai_model.py switch custom_model
```

### Export Functionality
- **Dashboard Code**: Export generated Streamlit code
- **Data**: Download processed datasets
- **Visualizations**: Save plots as PNG/SVG/HTML

### Performance Optimization
- **Caching**: Analysis results cached for faster responses
- **Lazy Loading**: Large datasets loaded on demand
- **Parallel Processing**: Multiple operations run simultaneously

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Document functions and classes
- Write tests for new features

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Getting Help
1. Check this README for common solutions
2. Review the troubleshooting section
3. Check the debug panel in the application
4. Create an issue with detailed information

### Reporting Issues
When reporting issues, include:
- Current AI model: `python scripts/switch_ai_model.py current`
- Python version: `python --version`
- Error messages and logs
- Steps to reproduce the issue

---

**Last Updated**: October 2025  
**Version**: 2.0 (JSON-Driven Architecture)  
**Status**: Production Ready ✅