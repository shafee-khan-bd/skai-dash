"""
Universal AI Client
Supports both Ollama and OpenAI-compatible APIs with easy switching
"""

import requests
import json
import time
import logging
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
import yaml


class AIClient:
    """Universal client for AI models - supports Ollama, OpenAI-compatible, and other APIs"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.logger = logging.getLogger(__name__)
        self.config = self._load_config(config_path)
        
        # Support both old and new config formats
        if "ai_models" in self.config:
            # New format
            self.ai_models = self.config.get("ai_models", {})
            self.active_model = self.ai_models.get("active", "primary")
            self.default_options = self.ai_models.get("default_options", {})
        else:
            # Legacy format - convert to new format
            self.ai_models = {
                "primary": {
                    "type": "ollama",
                    **self.config.get("ollama", {}).get("endpoints", {}).get("primary", {})
                }
            }
            self.active_model = "primary"
            self.default_options = self.config.get("ollama", {}).get("default_options", {})
        
        # Filter out non-model entries from ai_models
        self.ai_models = {k: v for k, v in self.ai_models.items() 
                         if k not in ["active", "default_options"] and isinstance(v, dict)}
        
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            config_file = Path(config_path)
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    return yaml.safe_load(f)
            else:
                return self._get_default_config()
        except Exception as e:
            self.logger.warning(f"Could not load config from {config_path}: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            "ai_models": {
                "active": "primary",
                "primary": {
                    "type": "ollama",
                    "url": "http://10.1.10.158:11434",
                    "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
                    "timeout": 30,
                    "max_retries": 3,
                    "api_path": "/api/generate"
                },
                "default_options": {
                    "temperature": 0.7,
                    "max_tokens": 500,
                    "stream": False
                }
            }
        }
    
    def _get_current_model_config(self) -> Dict[str, Any]:
        """Get configuration for the currently active model"""
        return self.ai_models.get(self.active_model, {})
    
    def _switch_model(self, model_name: str) -> bool:
        """Switch to a different AI model"""
        if model_name in self.ai_models:
            self.active_model = model_name
            self.logger.info(f"Switched to {model_name} model")
            return True
        else:
            self.logger.error(f"Model {model_name} not found in configuration")
            return False
    
    def generate_response(self, prompt: str, context: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> str:
        """Generate response from the AI model"""
        try:
            # Get current model configuration
            model_config = self._get_current_model_config()
            model_type = model_config.get("type", "ollama")
            
            # Merge with default options
            request_options = {**self.default_options, **(options or {})}
            
            # Prepare request payload based on API type
            if model_type == "openai_compatible":
                return self._generate_openai_response(model_config, prompt, context, request_options)
            else:
                return self._generate_ollama_response(model_config, prompt, context, request_options)
            
        except Exception as e:
            self.logger.error(f"Error generating response: {e}")
            # Try fallback endpoint if available
            if self.active_model != "fallback" and "fallback" in self.ai_models:
                self.logger.info("Trying fallback endpoint...")
                self._switch_model("fallback")
                return self.generate_response(prompt, context, options)
            else:
                raise e
    
    def _generate_openai_response(self, model_config: Dict[str, Any], prompt: str, context: Optional[str], options: Dict[str, Any]) -> str:
        """Generate response using OpenAI-compatible API"""
        # Prepare messages
        messages = []
        if context:
            messages.append({"role": "system", "content": context})
        messages.append({"role": "user", "content": prompt})
        
        # Prepare payload
        payload = {
            "model": model_config["model"],
            "messages": messages,
            "temperature": options.get("temperature", 0.7),
            "max_tokens": options.get("max_tokens", 500),
            "stream": options.get("stream", False)
        }
        
        # Prepare URL and headers
        url = f"{model_config['url']}{model_config.get('api_path', '/v1/chat/completions')}"
        headers = {"Content-Type": "application/json"}
        
        if "api_key" in model_config and model_config["api_key"]:
            headers["Authorization"] = f"Bearer {model_config['api_key']}"
        
        # Make request
        response = self._make_request_with_retry(
            url, payload, model_config.get("timeout", 60), 
            model_config.get("max_retries", 3), headers
        )
        
        if isinstance(response, dict) and "choices" in response:
            return response["choices"][0]["message"]["content"]
        else:
            return str(response)
    
    def _generate_ollama_response(self, model_config: Dict[str, Any], prompt: str, context: Optional[str], options: Dict[str, Any]) -> str:
        """Generate response using Ollama API"""
        # Prepare the prompt with context if provided
        full_prompt = self._prepare_prompt(prompt, context)
        
        # Prepare payload
        payload = {
            "model": model_config["model"],
            "prompt": full_prompt,
            "stream": options.get("stream", False),
            "options": {
                "temperature": options.get("temperature", 0.7),
                "num_predict": options.get("max_tokens", 500)
            }
        }
        
        # Prepare URL
        url = f"{model_config['url']}{model_config.get('api_path', '/api/generate')}"
        headers = {"Content-Type": "application/json"}
        
        # Make request
        response = self._make_request_with_retry(
            url, payload, model_config.get("timeout", 30), 
            model_config.get("max_retries", 3), headers
        )
        
        if isinstance(response, dict) and "response" in response:
            return response["response"]
        else:
            return str(response)
    
    def _prepare_prompt(self, prompt: str, context: Optional[str] = None) -> str:
        """Prepare the final prompt with context if provided"""
        if context:
            return f"Context: {context}\n\nInstruction: {prompt}"
        return prompt
    
    def _make_request_with_retry(self, url: str, payload: Dict[str, Any], timeout: int, max_retries: int, headers: Optional[Dict] = None) -> Any:
        """Make HTTP request with retry logic"""
        if headers is None:
            headers = {"Content-Type": "application/json"}
        
        for attempt in range(max_retries):
            try:
                self.logger.debug(f"Making request to {url} (attempt {attempt + 1}/{max_retries})")
                
                response = self.session.post(
                    url, 
                    json=payload, 
                    headers=headers,
                    timeout=timeout
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    self.logger.warning(f"HTTP {response.status_code}: {response.text}")
                    
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Request failed (attempt {attempt + 1}/{max_retries}): {e}")
                
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    self.logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise e
        
        raise Exception(f"Failed to get response after {max_retries} attempts")
    
    # Convenience methods for specific AI tasks
    def analyze_data(self, data_summary: str, additional_context: Optional[str] = None) -> str:
        """Generate data analysis insights"""
        prompt = f"""
Analyze this dataset and provide insights:
{data_summary}

Provide: 1) Data overview (shape, types, missing values)
2) Key insights (3-5 bullet points)
3) Suggested exploration paths
Keep response under 200 words.
"""
        
        context = "You are a data analysis expert. Provide concise, technical insights."
        if additional_context:
            context += f"\n\nAdditional context: {additional_context}"
        
        return self.generate_response(prompt, context, {"temperature": 0.3, "max_tokens": 300})
    
    def suggest_visualizations(self, data_info: str, user_preference: Optional[str] = None) -> str:
        """Generate visualization suggestions"""
        prompt = f"""
Based on this data: {data_info}
Suggest 3 visualization options with brief reasoning.
Format: 1) [plot_type] - [reason]
"""
        
        if user_preference:
            prompt += f"\nUser preference: {user_preference}"
        
        context = "You are a data visualization expert. Suggest appropriate chart types."
        return self.generate_response(prompt, context, {"temperature": 0.5, "max_tokens": 200})
    
    def generate_code(self, plot_request: str, data_info: str, plot_type: str = None) -> str:
        """Generate Streamlit code for visualizations"""
        prompt = f"""
Generate Streamlit code for {plot_request} using Plotly.
Data: {data_info}
Plot type: {plot_type or 'auto-detect'}

Include: import statements, data loading, plot creation, widget integration.
"""
        
        context = "You are a Streamlit expert. Generate clean, working code."
        return self.generate_response(prompt, context, {"temperature": 0.2, "max_tokens": 800})
    
    def test_connection(self) -> bool:
        """Test connection to the active AI model"""
        try:
            response = self.generate_response("Hello, respond with 'ready'", options={"max_tokens": 10})
            self.logger.info(f"Connection test successful: {response[:50]}...")
            return True
        except Exception as e:
            self.logger.error(f"Connection test failed: {e}")
            return False
    
    def get_available_models(self) -> List[str]:
        """Get list of available AI models"""
        return list(self.ai_models.keys())
    
    def switch_to_model(self, model_name: str) -> bool:
        """Switch to a specific AI model"""
        return self._switch_model(model_name)
    
    def get_current_model_info(self) -> Dict[str, Any]:
        """Get information about the currently active model"""
        model_config = self._get_current_model_config()
        return {
            "name": self.active_model,
            "type": model_config.get("type", "unknown"),
            "url": model_config.get("url", "unknown"),
            "model": model_config.get("model", "unknown")
        }


# Backward compatibility
OllamaClient = AIClient
