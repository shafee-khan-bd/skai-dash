"""
Ollama API Client
Handles communication with local Ollama instance running Mistral model
"""

import requests
import json
import time
import logging
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
import yaml


class OllamaClient:
    """Client for interacting with AI models - supports both Ollama and OpenAI-compatible APIs"""
    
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
            # Legacy format
            self.ai_models = {"primary": self.config.get("ollama", {}).get("endpoints", {}).get("primary", {})}
            self.active_model = "primary"
            self.default_options = self.config.get("ollama", {}).get("default_options", {})
        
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
                # Return default configuration
                return self._get_default_config()
        except Exception as e:
            self.logger.warning(f"Could not load config from {config_path}: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            "ollama": {
                "endpoints": {
                    "primary": {
                        "url": "http://10.1.10.158:11434",
                        "model": "hf.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF:Q4_K_M",
                        "timeout": 30,
                        "max_retries": 3
                    },
                    "fallback": {
                        "url": "http://localhost:11434",
                        "model": "mistral:7b-instruct",
                        "timeout": 30,
                        "max_retries": 2
                    }
                },
                "default_options": {
                    "temperature": 0.7,
                    "max_tokens": 500,
                    "stream": False
                }
            }
        }
    
    def _get_current_endpoint_config(self) -> Dict[str, Any]:
        """Get current endpoint configuration"""
        return self.endpoints.get(self.current_endpoint, self.endpoints.get("primary", {}))
    
    def _switch_endpoint(self, endpoint_name: str) -> bool:
        """Switch to a different endpoint"""
        if endpoint_name in self.endpoints:
            self.current_endpoint = endpoint_name
            self.logger.info(f"Switched to endpoint: {endpoint_name}")
            return True
        return False
    
    def generate_response(self, prompt: str, context: Optional[str] = None, 
                         options: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate response from Ollama model
        
        Args:
            prompt: Input prompt for the model
            context: Optional context to include
            options: Additional model options
            
        Returns:
            Model response as string
        """
        endpoint_config = self._get_current_endpoint_config()
        url = f"{endpoint_config['url']}/api/generate"
        
        # Prepare the request payload
        payload = {
            "model": endpoint_config["model"],
            "prompt": self._prepare_prompt(prompt, context),
            "stream": False
        }
        
        # Add default options
        payload.update(self.default_options)
        
        # Add custom options
        if options:
            payload.setdefault("options", {}).update(options)
        
        try:
            response = self._make_request_with_retry(url, payload, endpoint_config)
            return response.get("response", "No response received")
        except Exception as e:
            self.logger.error(f"Failed to generate response: {e}")
            # Try fallback endpoint if available
            if self.current_endpoint != "fallback" and "fallback" in self.endpoints:
                self.logger.info("Attempting fallback endpoint...")
                self._switch_endpoint("fallback")
                return self.generate_response(prompt, context, options)
            raise
    
    def _prepare_prompt(self, prompt: str, context: Optional[str] = None) -> str:
        """Prepare the final prompt with context if provided"""
        if context:
            return f"Context: {context}\n\nInstruction: {prompt}"
        return prompt
    
    def analyze_data(self, data_summary: str, additional_context: Optional[str] = None) -> str:
        """
        Generate data analysis insights
        
        Args:
            data_summary: Summary of the dataset
            additional_context: Additional context about the data
            
        Returns:
            Analysis insights as string
        """
        prompt = f"""
Analyze this dataset and provide insights:
{data_summary}

Provide:
1) Data overview (shape, types, missing values)
2) Key insights (3-5 bullet points)
3) Suggested exploration paths

Keep response under 200 words.
"""
        
        if additional_context:
            prompt += f"\n\nAdditional context: {additional_context}"
        
        return self.generate_response(prompt)
    
    def suggest_visualizations(self, data_info: str, user_preference: Optional[str] = None) -> str:
        """
        Generate visualization suggestions
        
        Args:
            data_info: Information about the dataset
            user_preference: User's visualization preference
            
        Returns:
            Visualization suggestions as string
        """
        prompt = f"""
Based on this data: {data_info}

Suggest 3 visualization options with brief reasoning.
Format: 1) [plot_type] - [reason]

Consider the data characteristics and choose appropriate plot types.
"""
        
        if user_preference:
            prompt += f"\n\nUser preference: {user_preference}"
        
        return self.generate_response(prompt)
    
    def generate_code(self, plot_request: str, data_info: str, 
                     plot_type: str = None) -> str:
        """
        Generate Streamlit code for visualizations
        
        Args:
            plot_request: User's plot request
            data_info: Information about the dataset
            plot_type: Specific plot type to generate
            
        Returns:
            Generated Streamlit code as string
        """
        prompt = f"""
Generate Streamlit code for creating a visualization.

Plot request: {plot_request}
Data info: {data_info}
"""
        
        if plot_type:
            prompt += f"\nPlot type: {plot_type}"
        
        prompt += """

Generate complete Streamlit code including:
- Import statements
- Data loading (assume df is already loaded)
- Plot creation with Plotly
- Basic styling and layout
- Widget integration for filtering (if applicable)

Return only the Python code, no explanations.
"""
        
        return self.generate_response(prompt)
    
    def _make_request_with_retry(self, url: str, payload: Dict[str, Any], 
                                endpoint_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make HTTP request to Ollama API with retry logic
        
        Args:
            url: API endpoint URL
            payload: Request payload
            endpoint_config: Endpoint configuration
            
        Returns:
            Response data as dictionary
        """
        max_retries = endpoint_config.get("max_retries", 3)
        timeout = endpoint_config.get("timeout", 30)
        
        for attempt in range(max_retries):
            try:
                self.logger.debug(f"Making request to {url} (attempt {attempt + 1})")
                
                response = self.session.post(
                    url, 
                    json=payload, 
                    timeout=timeout
                )
                response.raise_for_status()
                
                data = response.json()
                
                if data.get("done", False):
                    return data
                else:
                    raise Exception("Incomplete response received")
                    
            except requests.exceptions.Timeout:
                self.logger.warning(f"Request timeout (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                raise
                
            except requests.exceptions.ConnectionError:
                self.logger.warning(f"Connection error (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise
                
            except requests.exceptions.HTTPError as e:
                self.logger.error(f"HTTP error: {e}")
                if e.response.status_code == 404:
                    raise Exception("Model not found")
                elif e.response.status_code == 500:
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)
                        continue
                raise
                
            except Exception as e:
                self.logger.error(f"Unexpected error: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise
        
        raise Exception(f"Failed after {max_retries} attempts")
    
    def test_connection(self, endpoint_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Test connection to Ollama endpoint
        
        Args:
            endpoint_name: Specific endpoint to test (optional)
            
        Returns:
            Test results as dictionary
        """
        if endpoint_name:
            original_endpoint = self.current_endpoint
            if not self._switch_endpoint(endpoint_name):
                return {"success": False, "error": f"Endpoint '{endpoint_name}' not found"}
        
        try:
            test_prompt = "Hello, this is a connection test. Please respond with 'Connection successful.'"
            response = self.generate_response(test_prompt)
            
            result = {
                "success": True,
                "endpoint": self.current_endpoint,
                "response": response,
                "timestamp": time.time()
            }
            
            if endpoint_name:
                self._switch_endpoint(original_endpoint)
            
            return result
            
        except Exception as e:
            result = {
                "success": False,
                "endpoint": self.current_endpoint,
                "error": str(e),
                "timestamp": time.time()
            }
            
            if endpoint_name:
                self._switch_endpoint(original_endpoint)
            
            return result
    
    def get_available_endpoints(self) -> List[str]:
        """Get list of available endpoints"""
        return list(self.endpoints.keys())
    
    def update_endpoint_config(self, endpoint_name: str, config: Dict[str, Any]) -> bool:
        """
        Update endpoint configuration
        
        Args:
            endpoint_name: Name of the endpoint
            config: New configuration
            
        Returns:
            True if successful, False otherwise
        """
        if endpoint_name in self.endpoints:
            self.endpoints[endpoint_name].update(config)
            self.logger.info(f"Updated endpoint '{endpoint_name}' configuration")
            return True
        return False
    
    def add_endpoint(self, endpoint_name: str, config: Dict[str, Any]) -> bool:
        """
        Add a new endpoint
        
        Args:
            endpoint_name: Name of the new endpoint
            config: Endpoint configuration
            
        Returns:
            True if successful, False otherwise
        """
        required_fields = ["url", "model"]
        if all(field in config for field in required_fields):
            self.endpoints[endpoint_name] = config
            self.logger.info(f"Added new endpoint '{endpoint_name}'")
            return True
        return False
