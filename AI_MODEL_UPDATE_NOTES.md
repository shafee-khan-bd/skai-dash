# AI Model Update Notes

## Date: January 2025

### Changes Made

#### 1. AI Model Endpoint Updated
- **Old IP**: `http://10.1.10.158:11434`
- **New IP**: `http://10.1.12.94:11434`
- **Model**: `hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M`
- **Type**: Ollama (original method)

#### 2. Active Model Switched
- **Changed from**: `temporary` (cloud endpoint)
- **Changed to**: `primary` (local Ollama)
- **Reason**: Conventional AI model is back up and running

#### 3. Configuration Updated
- **File**: `config.yaml`
- **Section**: `ai_models.primary.url`
- **New Value**: `http://10.1.12.94:11434`
- **Active Model**: `primary`

#### 4. Enhanced Launcher Unicode Fixes
- **File**: `launch_enhanced.py`
- **Issue**: Unicode characters causing encoding errors on Windows
- **Fix**: Replaced all Unicode symbols with text equivalents
  - ✓ → SUCCESS:
  - ✗ → ERROR:
  - ⚠ → WARNING:

### Verification

#### Connection Test
```bash
$ python test_connection.py
Testing AI Connection...
Current model: primary (ollama)
URL: http://10.1.12.94:11434
Testing connection...
Response: Hello! I'm here and ready to help...
SUCCESS: Connection is working!
```

#### Model Information
```bash
$ python switch_ai_model.py current
Current active model: primary
Type: ollama
URL: http://10.1.12.94:11434
Model: hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M
Timeout: 120 seconds
```

### How to Switch Models in Future

#### Switch to Primary (Local Ollama)
```bash
python switch_ai_model.py switch primary
```

#### Switch to Temporary (Cloud)
```bash
python switch_ai_model.py switch temporary
```

#### Switch to Fallback (Local)
```bash
python switch_ai_model.py switch fallback
```

### Available AI Models

1. **Primary** (Currently Active)
   - Type: Ollama
   - URL: `http://10.1.12.94:11434`
   - Model: Mistral-7B-Instruct
   - Timeout: 120 seconds
   - Best for: Local development, data privacy

2. **Temporary** (Cloud Backup)
   - Type: OpenAI-compatible
   - URL: `https://fishing-resistant-with-cheap.trycloudflare.com`
   - Model: local-mistral
   - Timeout: 60 seconds
   - Best for: Remote access, backup when primary unavailable

3. **Fallback** (Local Backup)
   - Type: Ollama
   - URL: `http://localhost:11434`
   - Model: mistral:7b-instruct
   - Timeout: 30 seconds
   - Best for: Local development fallback

### Launching the Application

#### Using Enhanced Launcher (Recommended)
```bash
# Windows
launch_skai_dash_enhanced.bat

# Cross-platform
python launch_enhanced.py
```

#### Direct Launch
```bash
streamlit run src/ui/main_app.py
```

### Troubleshooting

#### If AI Connection Fails
1. Check if Ollama server is running at `10.1.12.94:11434`
2. Verify network connectivity to the server
3. Switch to backup model: `python switch_ai_model.py switch temporary`
4. Check firewall settings

#### If Launcher Has Unicode Errors
- Use the enhanced launcher: `python launch_enhanced.py`
- All Unicode symbols have been replaced with text equivalents

### Notes
- The application will automatically use the active model specified in `config.yaml`
- No code changes are needed to switch between models
- The system handles connection failures gracefully with automatic fallback
- All launchers have been updated to work without Unicode encoding issues

---

**Last Updated**: January 2025
**Status**: Active and Working
