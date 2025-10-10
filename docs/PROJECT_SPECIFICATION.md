# SKAI-DASH Project Specification & Reference

## Project Overview
**AI-Powered Data Visualization Tool with Agentic Capabilities**
- Local-first application using Ollama + Mistral-Instruct
- Streamlit-based web interface with sidebar chatbot
- Dynamic code generation for interactive data exploration
- Modular architecture for independent development and testing

## Core Requirements

### Technical Stack
- **Frontend**: Streamlit (light theme)
- **AI Model**: Mistral-Instruct via Ollama API (`http://10.1.10.158:11434/api/generate`)
- **Data Formats**: CSV, Excel (extensible to JSON, Parquet)
- **Visualization**: Plotly (primary), Seaborn (future)
- **Deployment**: Local machine only
- **Performance**: Fast response times, short AI answers

### AI Model Integration
```powershell
$jsonPayload = @{
    model = "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M"
    prompt = "Why is the sky blue?"
    stream = $false
}
Invoke-RestMethod -Uri "http://10.1.10.158:11434/api/generate" -Method POST -ContentType "application/json" -Body ($jsonPayload | ConvertTo-Json)
```

### AI Model Role
- **Data Analysis**: Understand data structure, patterns, insights
- **User Intent**: Interpret visualization requests
- **Code Generation**: Create Streamlit code snippets
- **Decision Support**: Suggest exploration paths and filtering options
- **NOT responsible for**: Plot method selection (comes from JSON library)

## Project Structure

```
skai-dash/
├── src/
│   ├── agents/                   # AI Agent Modules
│   │   ├── __init__.py
│   │   ├── data_analyzer.py      # Data analysis and insights
│   │   ├── viz_suggester.py      # Visualization recommendations
│   │   └── code_generator.py     # Dynamic Streamlit code generation
│   ├── core/                     # Core Functionality
│   │   ├── __init__.py
│   │   ├── ollama_client.py      # Ollama API integration
│   │   ├── data_processor.py     # CSV/Excel processing & validation
│   │   └── session_manager.py    # Context persistence
│   ├── ui/                       # User Interface
│   │   ├── __init__.py
│   │   ├── main_app.py           # Main Streamlit application
│   │   ├── chatbot_sidebar.py    # Chatbot interface
│   │   └── visualization_engine.py # Dynamic plot rendering
│   └── utils/                    # Utilities & Configuration
│       ├── __init__.py
│       ├── plot_library.json     # Comprehensive Plotly methods library
│       ├── synthetic_data.py     # Synthetic data generator
│       └── config.py             # Configuration management
├── data/
│   ├── synthetic/                # Synthetic datasets for development
│   └── user_uploads/             # User uploaded files (temporary)
├── templates/                    # Code generation templates
│   ├── streamlit_templates/
│   └── plot_templates/
├── requirements.txt
├── config.yaml
├── .env.example
├── PROJECT_SPECIFICATION.md      # This reference document
└── README.md
```

## Development Phases

### Phase 1: Foundation Setup
- [x] Project structure and configuration
- [ ] Comprehensive Plotly library JSON
- [ ] Synthetic data generation
- [ ] Basic Ollama client integration

### Phase 2: Core Data Pipeline
- [ ] CSV/Excel file processing
- [ ] Data validation and analysis
- [ ] Session management for context

### Phase 3: AI Agent System
- [ ] Data analyzer agent
- [ ] Visualization suggester agent
- [ ] Code generator agent

### Phase 4: User Interface
- [ ] Main Streamlit application
- [ ] Chatbot sidebar
- [ ] Visualization engine

### Phase 5: Integration & Testing
- [ ] End-to-end functionality
- [ ] Performance optimization
- [ ] User experience refinement

## Key Design Decisions

### Code Transparency
- **Hybrid Approach**: Collapsible "Advanced" section showing generated code
- **Default**: Code section collapsed for clean interface
- **Benefit**: Users can make small tweaks when needed

### Plot Library Architecture
- **Centralized JSON**: All Plotly methods, options, styling in `plot_library.json`
- **AI Role**: Uses library for plot method selection, focuses on data analysis
- **Developer Control**: Easy to enhance plot library in one place

### Modularity Principles
- Each component can be developed and tested independently
- Clear interfaces between modules
- Easy to enhance features without breaking existing functionality

## User Workflow

1. **File Upload**: User uploads CSV/Excel via chatbot sidebar
2. **Data Analysis**: AI analyzes data and provides insights
3. **Exploration Choice**: User chooses data exploration or custom visualization
4. **AI Suggestions**: AI suggests visualization options based on data content
5. **Plot Selection**: User selects plot type from available options
6. **Dynamic Generation**: AI generates Streamlit code with filtering/widgets
7. **Interactive Dashboard**: User interacts with generated dashboard
8. **Iterative Refinement**: User can request modifications via chatbot

## Prompt Engineering Strategy

### Data Analysis Prompt
```
Analyze this dataset: [data_info]
Provide: 1) Data overview (shape, types, missing values)
2) Key insights (3-5 bullet points)
3) Suggested exploration paths
Keep response under 200 words.
```

### Visualization Suggestions Prompt
```
Based on this data: [data_summary]
Suggest 3 visualization options with brief reasoning.
Format: 1) [plot_type] - [reason]
```

### Code Generation Prompt
```
Generate Streamlit code for [plot_type] using [library].
Data: [data_info], Filters: [filter_options]
Include: import statements, data loading, plot creation, widget integration.
```

## Configuration

### Environment Variables
- `OLLAMA_BASE_URL`: http://10.1.10.158:11434
- `OLLAMA_MODEL`: hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M
- `DATA_UPLOAD_PATH`: ./data/user_uploads/
- `SYNTHETIC_DATA_PATH`: ./data/synthetic/

### Key Settings
- **Theme**: Light theme (Streamlit default)
- **Response Time**: Optimized for fast, short responses
- **File Formats**: CSV, Excel (extensible)
- **Context Persistence**: Session-based with summary preloading

## Testing Strategy

### Synthetic Data Scenarios
- **Numerical Data**: Sales, metrics, financial data
- **Categorical Data**: Survey responses, demographics
- **Time Series**: Stock prices, temperature, web traffic
- **Mixed Data**: Customer data with both numerical and categorical
- **Large Datasets**: Performance testing with 10k+ rows

### Validation Points
- File upload and processing
- AI model communication
- Code generation accuracy
- Visualization rendering
- User interaction flow
- Session persistence

## Future Enhancements (Post-MVP)

### Advanced Analytics
- Statistical testing capabilities
- Machine learning suggestions
- Correlation analysis
- Time series decomposition

### Additional Features
- Export functionality (plots, code, dashboards)
- User authentication
- Cloud deployment option
- Additional data formats (JSON, Parquet, SQL)
- Real-time data connections

## Success Metrics

### Performance
- File upload processing: < 5 seconds
- AI response time: < 10 seconds
- Visualization rendering: < 3 seconds
- Code generation: < 15 seconds

### User Experience
- Intuitive chatbot interactions
- Clear visualization options
- Smooth data exploration flow
- Minimal coding burden on users

---

**Last Updated**: [Current Date]
**Version**: 1.0
**Status**: Planning Phase

