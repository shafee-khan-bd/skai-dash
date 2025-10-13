# 📚 SKAI-DASH Documentation

**Welcome to the SKAI-DASH documentation hub!**

This folder contains all technical documentation for the SKAI-DASH AI-powered data visualization tool.

---

## 🚀 **Quick Navigation**

### **For New Users**:
1. Start with [../README.md](../README.md) - Main documentation
2. Then read [../QUICK_START.md](../QUICK_START.md) - Getting started guide
3. Check [../QUICK_REFERENCE.md](../QUICK_REFERENCE.md) - Quick tips

### **For Developers**:
1. [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md) - Project overview and goals
2. [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Latest implementation details
3. [JSON_DRIVEN_IMPLEMENTATION_COMPLETE.md](JSON_DRIVEN_IMPLEMENTATION_COMPLETE.md) - JSON-driven architecture
4. [PLOT_LIBRARY_COMPLETE.md](PLOT_LIBRARY_COMPLETE.md) - All 18 plot types

### **For Testing**:
- [TESTING_GUIDE.md](TESTING_GUIDE.md) - Comprehensive testing procedures

### **For AI Integration**:
- [OLLAMA_API_GUIDE.md](OLLAMA_API_GUIDE.md) - Local AI model setup
- [AI_RECOMMENDATION_FLOW.md](AI_RECOMMENDATION_FLOW.md) - How AI recommendations work
- [CHATBOT_HOW_IT_WORKS.md](CHATBOT_HOW_IT_WORKS.md) - Chatbot functionality explained

### **For Features**:
- [SMART_FILTER_GUIDE.md](SMART_FILTER_GUIDE.md) - Apply Smart Filter user guide

### **For Architecture Understanding**:
- [JSON_DRIVEN_IMPLEMENTATION_COMPLETE.md](JSON_DRIVEN_IMPLEMENTATION_COMPLETE.md) - System architecture

---

## 📖 **Documentation Index**

### **Core Documentation**:
| File | Purpose | Audience |
|------|---------|----------|
| [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md) | Project goals, scope, and high-level design | All |
| [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) | Latest implementation status and features | Developers |
| [JSON_DRIVEN_IMPLEMENTATION_COMPLETE.md](JSON_DRIVEN_IMPLEMENTATION_COMPLETE.md) | Complete JSON-driven architecture details | Developers |

### **Plot System**:
| File | Purpose | Audience |
|------|---------|----------|
| [PLOT_LIBRARY_COMPLETE.md](PLOT_LIBRARY_COMPLETE.md) | All 18 plot types with metadata | Developers |
| `../src/utils/plot_library.json` | Plot configurations (source of truth) | Developers |

### **AI System**:
| File | Purpose | Audience |
|------|---------|----------|
| [OLLAMA_API_GUIDE.md](OLLAMA_API_GUIDE.md) | How to set up local AI models | DevOps/Users |
| [AI_RECOMMENDATION_FLOW.md](AI_RECOMMENDATION_FLOW.md) | AI recommendation process explained | Developers |
| [CHATBOT_HOW_IT_WORKS.md](CHATBOT_HOW_IT_WORKS.md) | Chatbot functionality explained | Users/Developers |
| `../colab_ai_model/` | Backup AI via Colab (Cloudflare tunnel) | DevOps |

### **Features**:
| File | Purpose | Audience |
|------|---------|----------|
| [SMART_FILTER_GUIDE.md](SMART_FILTER_GUIDE.md) | Apply Smart Filter user guide | Users |

### **Testing**:
| File | Purpose | Audience |
|------|---------|----------|
| [TESTING_GUIDE.md](TESTING_GUIDE.md) | Test procedures and checklists | QA/Developers |
| `../tests/` | Test files and data | Developers |


---

## 🗂️ **Project Structure**

```
skai-dash/
├── 📄 README.md                    # Main entry point
├── 📄 QUICK_START.md              # User guide
├── 📄 QUICK_REFERENCE.md          # Quick tips
├── 🚀 launch_skai_dash.bat       # Windows launcher
├── 🚀 launch.py                   # Python launcher
│
├── 📁 docs/                       # ← YOU ARE HERE
│   ├── README.md                  # This file
│   ├── PROJECT_SPECIFICATION.md
│   ├── IMPLEMENTATION_SUMMARY.md
│   └── ...more docs...
│
├── 📁 src/                        # Source code
│   ├── agents/                    # AI agents
│   ├── core/                      # Core functionality
│   ├── ui/                        # Streamlit UI
│   └── utils/                     # Utilities + plot_library.json
│
├── 📁 scripts/                    # Utility scripts
│   ├── create_shortcut.py
│   ├── setup_environment.py
│   ├── stop_streamlit.py
│   ├── switch_ai_model.py
│   └── test_connection.py
│
├── 📁 data/                       # Data storage
│   ├── synthetic/                 # Example datasets
│   └── user_uploads/              # User files
│
├── 📁 tests/                      # Test files
│   ├── optical_engineering_workflows.py
│   └── data/                      # Test datasets
│
├── 📁 templates/                  # Templates (future use)
│   ├── plot_templates/
│   └── streamlit_templates/
│
└── 📁 colab_ai_model/            # Backup AI via Colab
    └── colab_mistral_llama_setup.ipynb
```

---

## 🎯 **Common Tasks**

### **I want to...**

**...understand the project**
→ Read [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md)

**...see what's new**
→ Read [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

**...add a new plot type**
→ See [PLOT_LIBRARY_COMPLETE.md](PLOT_LIBRARY_COMPLETE.md) then edit `../src/utils/plot_library.json`

**...test the application**
→ Follow [TESTING_GUIDE.md](TESTING_GUIDE.md)

**...set up AI model**
→ Follow [OLLAMA_API_GUIDE.md](OLLAMA_API_GUIDE.md)

**...use backup AI**
→ Run `../colab_ai_model/colab_mistral_llama_setup.ipynb` in Google Colab

**...understand AI recommendations**
→ Read [AI_RECOMMENDATION_FLOW.md](AI_RECOMMENDATION_FLOW.md)

**...understand the architecture**
→ Read [JSON_DRIVEN_IMPLEMENTATION_COMPLETE.md](JSON_DRIVEN_IMPLEMENTATION_COMPLETE.md)

**...use Apply Smart Filter**
→ Read [SMART_FILTER_GUIDE.md](SMART_FILTER_GUIDE.md)

---

## 🔑 **Key Concepts**

### **JSON-Driven Architecture**:
- All plot types defined in `../src/utils/plot_library.json`
- Add new plots by updating JSON only (no code changes)
- Dynamic rendering for any plot type
- Smart parameter selection from rules

### **AI Integration**:
- **Primary**: Local Ollama model
- **Backup**: Colab + Cloudflare tunnel
- AI suggests plots from JSON library
- Validation ensures AI suggestions work
- Fallback to rule-based if AI unavailable

### **Modular Design**:
- **agents/**: AI-powered components
- **core/**: Core functionality (AI client, code executor, etc.)
- **ui/**: Streamlit interface
- **utils/**: Utilities + plot library JSON

---

## 📝 **Contributing**

When adding documentation:
1. Place it in this `docs/` folder
2. Update this README.md index
3. Follow markdown formatting conventions
4. Include code examples where helpful

---

## 🆘 **Need Help?**

- **Quick answer**: Check [../QUICK_REFERENCE.md](../QUICK_REFERENCE.md)
- **Getting started**: See [../QUICK_START.md](../QUICK_START.md)
- **Testing issues**: See [TESTING_GUIDE.md](TESTING_GUIDE.md)
- **AI issues**: See [OLLAMA_API_GUIDE.md](OLLAMA_API_GUIDE.md)

---

**Last Updated**: October 10, 2025  
**Documentation Status**: ✅ Organized and Complete

