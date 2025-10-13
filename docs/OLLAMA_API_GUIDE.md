# Ollama API Integration Guide

This guide provides comprehensive information for integrating with Ollama API endpoints in the SKAI-DASH application.

## Table of Contents
- [API Endpoint and Request Format](#api-endpoint-and-request-format)
- [Request Structure](#request-structure)
- [Response Structure](#response-structure)
- [Error Handling](#error-handling)
- [Configuration Examples](#configuration-examples)
- [Testing Commands](#testing-commands)

## API Endpoint and Request Format

### Base Configuration
- **API URL**: `http://10.1.10.158:11434/api/generate`
- **Method**: `POST`
- **Content-Type**: `application/json`
- **Model**: `hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M`

### Alternative Endpoints
The application supports multiple endpoint configurations:

```yaml
# Primary endpoint
primary:
  url: "http://10.1.10.158:11434"
  model: "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M"

# Alternative endpoint (if primary fails)
fallback:
  url: "http://localhost:11434"
  model: "mistral:7b-instruct"

# Custom endpoint (user-defined)
custom:
  url: "http://your-server:11434"
  model: "your-model-name"
```

## Request Structure

### Basic Request Format
```json
{
  "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
  "prompt": "Your instruction here",
  "stream": false
}
```

### Advanced Request Options
```json
{
  "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
  "prompt": "Your instruction here",
  "stream": false,
  "options": {
    "temperature": 0.7,
    "top_p": 0.9,
    "max_tokens": 500,
    "repeat_penalty": 1.1
  },
  "context": "Previous conversation context"
}
```

### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `model` | string | Yes | Exact name of the model to use |
| `prompt` | string | Yes | Text instruction for the model |
| `stream` | boolean | Yes | Use `false` for single response block |
| `options` | object | No | Model-specific parameters |
| `context` | array | No | Conversation context array |
| `format` | string | No | Response format (json, etc.) |

### Model Options

| Option | Type | Range | Default | Description |
|--------|------|-------|---------|-------------|
| `temperature` | float | 0.0 - 2.0 | 0.7 | Controls randomness |
| `top_p` | float | 0.0 - 1.0 | 0.9 | Nucleus sampling |
| `max_tokens` | integer | 1 - 4096 | 2048 | Maximum response length |
| `repeat_penalty` | float | 0.0 - 2.0 | 1.1 | Penalty for repetition |
| `stop` | array | - | [] | Stop sequences |

## Response Structure

### Successful Response
```json
{
  "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
  "created_at": "2025-09-19T14:28:37.8444796Z",
  "response": "The AI generated response text here...",
  "done": true,
  "done_reason": "stop",
  "total_duration": 30401656000,
  "load_duration": 1000000000,
  "prompt_eval_count": 14,
  "prompt_eval_duration": 1000000000,
  "eval_count": 129,
  "eval_duration": 29403528100,
  "context": [1, 2, 3, 4, 5]
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `model` | string | Confirms the model that was used |
| `created_at` | string | ISO timestamp of response creation |
| `response` | string | **Main output - AI generated text** |
| `done` | boolean | Indicates if generation is complete |
| `done_reason` | string | Why generation stopped (stop, length, etc.) |
| `total_duration` | integer | Total processing time (nanoseconds) |
| `load_duration` | integer | Model loading time (nanoseconds) |
| `prompt_eval_count` | integer | Number of tokens in prompt |
| `prompt_eval_duration` | integer | Prompt evaluation time |
| `eval_count` | integer | Number of tokens generated |
| `eval_duration` | integer | Generation time |
| `context` | array | Context for follow-up requests |

### Done Reasons

| Reason | Description |
|--------|-------------|
| `stop` | Normal completion (stop token reached) |
| `length` | Hit maximum token limit |
| `eos_token` | End of sequence token reached |
| `stop_token` | Custom stop token reached |

## Error Handling

### Common Error Responses

#### 400 Bad Request
```json
{
  "error": "invalid request format"
}
```

#### 404 Model Not Found
```json
{
  "error": "model not found"
}
```

#### 500 Internal Server Error
```json
{
  "error": "internal server error"
}
```

### Error Handling Strategy
1. **Retry Logic**: Implement exponential backoff for transient errors
2. **Fallback Endpoints**: Try alternative endpoints if primary fails
3. **Timeout Handling**: Set appropriate timeouts for requests
4. **Rate Limiting**: Implement client-side rate limiting if needed

## Configuration Examples

### Python Configuration
```python
# config.yaml
ollama:
  endpoints:
    primary:
      url: "http://10.1.10.158:11434"
      model: "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M"
      timeout: 30
      max_retries: 3
    fallback:
      url: "http://localhost:11434"
      model: "mistral:7b-instruct"
      timeout: 30
      max_retries: 2
  
  default_options:
    temperature: 0.7
    max_tokens: 500
    stream: false
```

### Environment Variables
```bash
# .env file
OLLAMA_PRIMARY_URL=http://10.1.10.158:11434
OLLAMA_PRIMARY_MODEL=hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M
OLLAMA_FALLBACK_URL=http://localhost:11434
OLLAMA_FALLBACK_MODEL=mistral:7b-instruct
OLLAMA_TIMEOUT=30
OLLAMA_MAX_RETRIES=3
```

## Testing Commands

### PowerShell Test
```powershell
# Test basic connectivity
$jsonPayload = @{
    model = "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M"
    prompt = "Why is the sky blue?"
    stream = $false
}

$response = Invoke-RestMethod -Uri "http://10.1.10.158:11434/api/generate" -Method POST -ContentType "application/json" -Body ($jsonPayload | ConvertTo-Json)
Write-Output $response.response
```

### Python Test
```python
import requests
import json

def test_ollama_connection():
    url = "http://10.1.10.158:11434/api/generate"
    payload = {
        "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
        "prompt": "Why is the sky blue?",
        "stream": False
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "No response received")
    except requests.exceptions.RequestException as e:
        return f"Error: {e}"

# Test the connection
result = test_ollama_connection()
print(result)
```

### cURL Test
```bash
curl -X POST http://10.1.10.158:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
    "prompt": "Why is the sky blue?",
    "stream": false
  }'
```

## Best Practices

### Prompt Engineering
1. **Be Specific**: Provide clear, detailed instructions
2. **Use Context**: Include relevant data information in prompts
3. **Set Boundaries**: Specify output format and length limits
4. **Provide Examples**: Include examples when possible

### Performance Optimization
1. **Batch Requests**: Group related requests when possible
2. **Cache Responses**: Cache common responses to reduce API calls
3. **Monitor Usage**: Track token usage and response times
4. **Optimize Prompts**: Keep prompts concise but informative

### Security Considerations
1. **Validate Input**: Sanitize user inputs before sending to API
2. **Rate Limiting**: Implement client-side rate limiting
3. **Error Logging**: Log errors without exposing sensitive data
4. **Network Security**: Use HTTPS when possible

## Troubleshooting

### Common Issues

#### Connection Refused
- Check if Ollama server is running
- Verify the correct IP address and port
- Ensure firewall allows the connection

#### Model Not Found
- Verify the exact model name
- Check if model is installed on the server
- Try alternative model names

#### Timeout Errors
- Increase timeout values
- Check network connectivity
- Consider using smaller prompts

#### Invalid Response Format
- Verify JSON structure in request
- Check Content-Type header
- Validate model parameters

### Debug Mode
Enable debug mode in configuration to see detailed request/response information:

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

**Last Updated**: September 19, 2025  
**Version**: 1.0  
**Status**: Active

