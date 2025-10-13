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
python setup_environment.py
```

#### Option 4: Create Desktop Shortcut
```bash
# Create a desktop shortcut for one-click access
python create_desktop_shortcut.py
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
python switch_ai_model.py list

# Show current active model
python switch_ai_model.py current

# Switch to primary (Ollama) model
python switch_ai_model.py switch primary

# Switch to temporary (cloud) model
python switch_ai_model.py switch temporary

# Switch to fallback model
python switch_ai_model.py switch fallback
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
python test_connection.py

# Expected output for successful connection:
# Current model: temporary (openai_compatible)
# URL: https://fishing-resistant-with-cheap.trycloudflare.com
# Response: Hello! I can hear you clearly...
# SUCCESS: Connection is working!
```

## 📊 Features

### Core Capabilities
- **AI-Powered Data Analysis**: Intelligent insights from your datasets
- **Interactive Visualizations**: Dynamic Plotly charts with real-time filtering
- **Adaptive Widgets**: AI-generated controls based on your data
- **Natural Language Interface**: Chat with your data using the sidebar chatbot
- **Dynamic Code Generation**: Automatically creates Streamlit dashboards

### Data Support
- **File Formats**: CSV, Excel (XLSX, XLS)
- **Data Types**: Numerical, categorical, time series, mixed data
- **Domain Specialization**: Optical engineering, electrical circuits, spectrum analysis

### Visualization Libraries
- **Primary**: Plotly (interactive charts)
- **Future**: Seaborn (static charts)
- **Chart Types**: Scatter, line, bar, histogram, box plot, violin, heatmap, 3D plots

## 🎯 Usage Guide

### 1. Upload Data
- Use the chatbot sidebar to upload CSV or Excel files
- The system automatically analyzes your data structure
- Get instant insights about your dataset

### 2. Request Visualizations
- Ask the chatbot: "Create a scatter plot" or "Show me box plots"
- The AI suggests appropriate visualizations based on your data
- Click on suggested visualization types for instant creation

### 3. Customize Controls
- Request specific widgets: "Add dropdowns for x and y axis"
- The adaptive widget system generates appropriate controls
- Real-time filtering and data manipulation

### 4. Generate Dashboards
- Ask for complete dashboards: "Create a dashboard for this data"
- The system generates full Streamlit code
- Export and customize the generated code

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

### Modular Design
```
src/
├── agents/           # AI agents for analysis and code generation
├── core/            # Core functionality (AI client, session management)
├── ui/              # User interface components
├── utils/           # Utilities (plot library, data processing)
└── testing/         # Test scenarios and synthetic data
```

### Key Components
- **AI Client**: Universal client supporting multiple AI endpoints
- **Data Analyzer**: Library-first approach with minimal AI dependency
- **Code Generator**: Dynamic Streamlit dashboard generation
- **Event Bus**: Decoupled component communication
- **Adaptive Widgets**: AI-powered dynamic UI controls

## 🧪 Testing

### Run Test Suite
```bash
# Test AI connection
python test_connection.py

# Test specific components
python -m pytest src/testing/

# Test optical engineering workflows
python src/testing/optical_engineering_workflows.py
```

### Synthetic Data
The system includes synthetic datasets for testing:
- Spectrum analyzer data
- Oscilloscope measurements
- Optical measurements
- Electrical circuit data
- Laser characterization
- Fiber optic test results

## 🚨 Troubleshooting

### Common Issues

#### AI Model Connection Failed
```bash
# Check current model
python switch_ai_model.py current

# Test connection
python test_connection.py

# Switch to different model
python switch_ai_model.py switch temporary
```

#### Application Won't Start
1. Check virtual environment activation
2. Verify all dependencies installed: `pip install -r requirements.txt`
3. Check Python version: `python --version` (requires 3.8+)

#### Port 8501 Already in Use
The launcher automatically frees up port 8501 before starting. If you still have issues:

```bash
# Manual cleanup utility
python stop_streamlit.py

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
- **Command**: `python switch_ai_model.py switch primary`
- **Requirements**: Ollama server running on `http://10.1.10.158:11434`

#### Switch to Temporary (Cloud)
- **When**: Primary model unavailable, remote access needed
- **Command**: `python switch_ai_model.py switch temporary`
- **Requirements**: Internet connection, cloud endpoint accessible

#### Switch to Fallback (Local)
- **When**: Both primary and temporary models unavailable
- **Command**: `python switch_ai_model.py switch fallback`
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
python switch_ai_model.py switch custom_model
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
- Current AI model: `python switch_ai_model.py current`
- Python version: `python --version`
- Error messages and logs
- Steps to reproduce the issue

---

**Last Updated**: January 2025  
**Version**: 1.0  
**Status**: Production Ready