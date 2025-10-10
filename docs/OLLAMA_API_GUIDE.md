# 🤖 AI Model Setup Guide

**Complete guide for setting up local and cloud AI models for SKAI-DASH**

---

## 📋 **Table of Contents**

1. [Method 1: Local Ollama Server (Primary)](#method-1-local-ollama-server-primary)
2. [Method 2: Cloud AI via Colab (Backup)](#method-2-cloud-ai-via-colab-backup)
3. [Testing Your Connection](#testing-your-connection)
4. [API Reference](#api-reference)
5. [Troubleshooting](#troubleshooting)

---

## 🖥️ **Method 1: Local Ollama Server (Primary)**

**Best for**: Data privacy, fast local inference, no internet dependency

### **Prerequisites**:
- Ollama installed on host PC
- Network connectivity between host and client PCs
- ~4.4 GB free disk space for model

---

### **Step 1: Server Setup - Launching Ollama for Remote Access** 🚀

The key to remote access is ensuring the Ollama server binds to the network IP, not just localhost.

#### **1.1 Quit Ollama GUI App**
If the Ollama desktop application is running:
- Find its icon in the system tray
- Right-click and select **Quit** or **Exit**

#### **1.2 Launch from PowerShell**
Open PowerShell **as Administrator** on the host PC:

```powershell
# Set Ollama to listen on all network interfaces
$env:OLLAMA_HOST = "0.0.0.0"

# Start Ollama server
ollama serve
```

**Important**: Keep this PowerShell window open to keep the server running!

**Expected Output**:
```
time=2025-10-10T14:30:00.000Z level=INFO msg="Listening on 0.0.0.0:11434"
```

---

### **Step 2: Model Download and Installation** 💾

Use the `ollama run` command to automatically download and register the model.

#### **2.1 Download Mistral 7B Model**

In a **separate PowerShell window** (or the same one after stopping the server), run:

```bash
ollama run hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M
```

**What happens**:
1. Ollama downloads the model (~4.4 GB)
2. Model is registered in Ollama
3. Interactive session starts

**Expected Output**:
```
pulling manifest
pulling 2af3b81862c6... 100% ▕████████████████▏ 4.4 GB
pulling 8c17c2ebb0ea... 100% ▕████████████████▏ 7.0 KB
pulling 7c23fb36d801... 100% ▕████████████████▏ 4.8 KB
pulling 2e0493f67d0c... 100% ▕████████████████▏   59 B
pulling fa304d675061... 100% ▕████████████████▏   91 B
pulling 42ba7f8a01dd... 100% ▕████████████████▏  557 B
verifying sha256 digest
writing manifest
success

>>> 
```

#### **2.2 Test the Model**
Type a test question in the interactive session:

```
>>> What is your name?
```

You should see a response from the model.

#### **2.3 Exit Interactive Session**
Press `Ctrl+D` or type `/bye` to exit.

The model is now registered and ready for API calls!

---

### **Step 3: Query from Client PC** 💻

Now you can query the model from any PC on your network.

#### **3.1 PowerShell Single-Line Command**

**Host IP**: `10.1.10.158`  
**Model Name**: `hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M`

Copy and paste this **entire single line** into PowerShell on your client PC:

```powershell
$jsonPayload=@{model="hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M";prompt="What is your name?";stream=$false}; $response=Invoke-RestMethod -Uri "http://10.1.10.158:11434/api/generate" -Method POST -ContentType "application/json" -Body ($jsonPayload|ConvertTo-Json); $response
```

**Expected Output**:
```
model              : hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M
created_at         : 2025-10-10T14:35:00.000Z
response           : I am an AI model, specifically a Mistral 7B Instruct model...
done               : True
done_reason        : stop
total_duration     : 30401656000
prompt_eval_count  : 14
eval_count         : 129
eval_duration      : 29403528100
```

**The AI's response is in the `response` field!**

#### **3.2 Alternative: Multi-Line PowerShell**

For readability, you can use this multi-line version:

```powershell
# Define the JSON payload
$jsonPayload = @{
    model = "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M"
    prompt = "What is your name?"
    stream = $false
}

# Send the request
$response = Invoke-RestMethod `
    -Uri "http://10.1.10.158:11434/api/generate" `
    -Method POST `
    -ContentType "application/json" `
    -Body ($jsonPayload | ConvertTo-Json)

# Display the response
Write-Output "AI Response:"
Write-Output $response.response
```

#### **3.3 Python Test Script**

```python
import requests

def test_ollama():
    url = "http://10.1.10.158:11434/api/generate"
    payload = {
        "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
        "prompt": "What is your name?",
        "stream": False
    }
    
    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    
    print("AI Response:", data.get("response"))
    return data

# Run test
result = test_ollama()
```

---

### **Step 4: Configure SKAI-DASH**

Update `config.yaml` to use your local Ollama server:

```yaml
ai_models:
  primary:
    type: "ollama"
    url: "http://10.1.10.158:11434"
    model: "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M"
    timeout: 120
    max_retries: 3
```

---

## ☁️ **Method 2: Cloud AI via Colab (Backup)**

**Best for**: When local Ollama is unavailable, remote access, no local GPU

### **What is This?**
This method runs the AI model in Google Colab (free GPU) and exposes it via a Cloudflare tunnel, making it accessible from anywhere.

### **Step 1: Open Colab Notebook**

Navigate to:
```
colab_ai_model/colab_mistral_llama_setup.ipynb
```

Upload this notebook to Google Colab.

---

### **Step 2: Run Colab Cells in Order**

#### **Cell 1: Install Dependencies**
```python
# Installs llama-cpp-python and dependencies
# Runtime: ~5 minutes
```

#### **Cell 2: Download Model**
```python
# Downloads Mistral 7B Q4_K_M model
# Runtime: ~30 seconds (4.1 GB)
```

#### **Cell 3: Install Server Package**
```python
# Installs llama-cpp-python[server]
# Runtime: ~10 seconds
```

#### **Cell 4: Start AI Server**
```python
# Starts OpenAI-compatible server on port 8000
# Keeps running in background
```

#### **Cell 5: Create Public Tunnel**
```python
# Creates Cloudflare tunnel
# Exposes local server to internet
# Runtime: ~7 seconds
```

**Expected Output**:
```
PUBLIC_URL: https://fishing-resistant-with-cheap.trycloudflare.com
SUBDOMAIN: fishing-resistant-with-cheap
```

**Copy the PUBLIC_URL** - you'll need this!

---

### **Step 3: Test Connection**

#### **Cell 6: Test from Colab**
```bash
# Automatically tests the connection
# Expected: JSON response with AI message
```

---

### **Step 4: Use from Client PC**

#### **PowerShell**:
```powershell
# Replace with your actual PUBLIC_URL
$url = "https://fishing-resistant-with-cheap.trycloudflare.com"

$jsonPayload = @{
    model = "local-mistral"
    messages = @(
        @{role="system"; content="You are a helpful coding assistant."},
        @{role="user"; content="What is your name?"}
    )
    temperature = 0.7
    stream = $false
}

$response = Invoke-RestMethod `
    -Uri "$url/v1/chat/completions" `
    -Method POST `
    -ContentType "application/json" `
    -Headers @{Authorization="Bearer no-key"} `
    -Body ($jsonPayload | ConvertTo-Json -Depth 10)

Write-Output $response.choices[0].message.content
```

#### **Python**:
```python
from openai import OpenAI

# Replace with your actual PUBLIC_URL
client = OpenAI(
    base_url="https://fishing-resistant-with-cheap.trycloudflare.com/v1",
    api_key="no-key"
)

resp = client.chat.completions.create(
    model="local-mistral",
    messages=[
        {"role": "system", "content": "You are a helpful coding assistant."},
        {"role": "user", "content": "What is your name?"}
    ],
    temperature=0.7
)

print(resp.choices[0].message.content)
```

---

### **Step 5: Configure SKAI-DASH for Colab**

Update `config.yaml`:

```yaml
ai_models:
  temporary:
    type: "openai_compatible"
    url: "https://fishing-resistant-with-cheap.trycloudflare.com"
    model: "local-mistral"
    api_key: "no-key"
    timeout: 120
    max_retries: 3
    api_path: "/v1/chat/completions"
  
  active: "temporary"  # Switch to Colab
```

Or use the script:
```bash
python scripts/switch_ai_model.py switch temporary
```

---

### **Important Notes for Colab Method**:

#### **⚠️ Limitations**:
- **Session Duration**: Colab sessions timeout after inactivity
- **URL Changes**: Each session gets a new Cloudflare URL
- **Performance**: Depends on Colab GPU allocation
- **Rate Limits**: Google Colab has usage limits

#### **✅ Advantages**:
- **Free GPU**: No cost for Colab usage (with limits)
- **Remote Access**: Works from anywhere with internet
- **No Local Setup**: No need for local GPU or model
- **Backup Option**: Perfect when local Ollama is down

#### **🔄 Restarting**:
If Colab session times out:
1. Re-run Cell 4 (Start Server)
2. Re-run Cell 5 (Create Tunnel)
3. Get new PUBLIC_URL
4. Update `config.yaml` or re-run switch script

---

## 🧪 **Testing Your Connection**

### **Method 1: Test Script**
```bash
python scripts/test_connection.py
```

**Expected Output**:
```
Current model: primary (ollama)
URL: http://10.1.10.158:11434
Testing connection...
Response: [AI response text]
SUCCESS: Connection is working!
```

### **Method 2: PowerShell Quick Test**
```powershell
# For Ollama
$jsonPayload=@{model="hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M";prompt="Say 'ready'";stream=$false}; (Invoke-RestMethod -Uri "http://10.1.10.158:11434/api/generate" -Method POST -ContentType "application/json" -Body ($jsonPayload|ConvertTo-Json)).response
```

### **Method 3: From SKAI-DASH App**
1. Launch application
2. Upload any data file
3. Check if AI recommendations appear
4. If AI works → Connection successful!

---

## 📖 **API Reference**

### **Ollama API Format**

**Endpoint**: `/api/generate`

**Request**:
```json
{
  "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
  "prompt": "Your instruction here",
  "stream": false,
  "options": {
    "temperature": 0.7,
    "max_tokens": 500
  }
}
```

**Response**:
```json
{
  "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
  "created_at": "2025-10-10T14:30:00Z",
  "response": "AI generated text here",
  "done": true,
  "done_reason": "stop",
  "total_duration": 30401656000,
  "prompt_eval_count": 14,
  "eval_count": 129
}
```

### **Colab API Format (OpenAI-Compatible)**

**Endpoint**: `/v1/chat/completions`

**Request**:
```json
{
  "model": "local-mistral",
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Your question here"}
  ],
  "temperature": 0.7,
  "stream": false
}
```

**Response**:
```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "created": 1759525201,
  "model": "local-mistral",
  "choices": [
    {
      "index": 0,
      "message": {
        "content": "AI response here",
        "role": "assistant"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 17,
    "completion_tokens": 48,
    "total_tokens": 65
  }
}
```

---

## 🔧 **Troubleshooting**

### **Ollama Issues**

#### **❌ Connection Refused**
**Problem**: Cannot connect to `http://10.1.10.158:11434`

**Solutions**:
1. Check Ollama server is running:
   ```powershell
   # On host PC
   Get-Process ollama
   ```

2. Verify `OLLAMA_HOST` is set:
   ```powershell
   $env:OLLAMA_HOST = "0.0.0.0"
   ollama serve
   ```

3. Check firewall allows port 11434

4. Ping host PC from client:
   ```powershell
   Test-NetConnection -ComputerName 10.1.10.158 -Port 11434
   ```

#### **❌ Model Not Found**
**Problem**: Error says model not found

**Solutions**:
1. List available models:
   ```bash
   ollama list
   ```

2. Re-download model:
   ```bash
   ollama pull hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M
   ```

3. Check exact model name (case-sensitive!)

#### **❌ Slow Responses**
**Problem**: Requests take too long

**Solutions**:
1. Increase timeout in `config.yaml`:
   ```yaml
   timeout: 120  # seconds
   ```

2. Check GPU availability:
   ```bash
   nvidia-smi  # On host PC
   ```

3. Use smaller prompts

---

### **Colab Issues**

#### **❌ Session Timed Out**
**Problem**: Colab stopped running

**Solutions**:
1. Re-run Cell 4 (Start Server)
2. Re-run Cell 5 (Create Tunnel)
3. Get new PUBLIC_URL
4. Update configuration

#### **❌ Tunnel Not Created**
**Problem**: No PUBLIC_URL in Cell 5 output

**Solutions**:
1. Re-run Cell 5
2. Check Colab has internet access
3. Wait 10-15 seconds for tunnel creation

#### **❌ API Not Responding**
**Problem**: Requests to Cloudflare URL fail

**Solutions**:
1. Check Cell 6 test passes
2. Verify URL is correct (no typos)
3. Check corporate firewall isn't blocking Cloudflare
4. Try from different network

---

### **SKAI-DASH Issues**

#### **❌ AI Recommendations Not Appearing**
**Problem**: App loads but no AI suggestions

**Solutions**:
1. Test connection:
   ```bash
   python scripts/test_connection.py
   ```

2. Check active model:
   ```bash
   python scripts/switch_ai_model.py current
   ```

3. Switch to working model:
   ```bash
   python scripts/switch_ai_model.py switch temporary
   ```

4. Check `config.yaml` has correct URL

---

## 🎯 **Quick Reference**

### **Ollama Commands**
```bash
# List models
ollama list

# Download model
ollama pull hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M

# Run model interactively
ollama run hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M

# Start server for remote access
$env:OLLAMA_HOST = "0.0.0.0"; ollama serve

# Remove model
ollama rm hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M
```

### **SKAI-DASH Commands**
```bash
# Test connection
python scripts/test_connection.py

# Switch to Ollama
python scripts/switch_ai_model.py switch primary

# Switch to Colab
python scripts/switch_ai_model.py switch temporary

# Check current model
python scripts/switch_ai_model.py current
```

---

## 📊 **Comparison**

| Feature | Local Ollama | Colab + Tunnel |
|---------|-------------|----------------|
| **Speed** | ⚡ Very Fast | 🐢 Medium |
| **Privacy** | 🔒 Complete | ⚠️ Limited |
| **Reliability** | ✅ High | ⚠️ Session-based |
| **Setup** | 🔧 Once | 🔄 Per Session |
| **Cost** | 💰 Hardware | 🆓 Free (limits) |
| **Internet** | ❌ Not Required | ✅ Required |
| **Remote Access** | 🏠 Local Network | 🌍 Worldwide |

**Recommendation**: Use **Local Ollama** as primary, **Colab** as backup.

---

## 🆘 **Getting Help**

### **Still Having Issues?**

1. **Check Logs**:
   - Ollama: Look at PowerShell window running `ollama serve`
   - Colab: Check Colab cell outputs
   - SKAI-DASH: Check terminal window

2. **Test Each Layer**:
   - Test Ollama server directly
   - Test from PowerShell
   - Test from Python
   - Test from SKAI-DASH

3. **Common Solutions**:
   - Restart Ollama server
   - Restart Colab session
   - Restart SKAI-DASH application
   - Check network connectivity

---

**Last Updated**: October 10, 2025  
**Version**: 2.0  
**Status**: Production Ready ✅
