#!/usr/bin/env python3
"""
AI Model Switcher
Easy script to switch between different AI models in the configuration
"""

import yaml
import sys
from pathlib import Path

def load_config():
    """Load current configuration"""
    config_file = Path("config.yaml")
    if config_file.exists():
        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    else:
        print("ERROR: config.yaml not found!")
        return None

def save_config(config):
    """Save configuration to file"""
    config_file = Path("config.yaml")
    with open(config_file, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, default_flow_style=False, indent=2)

def list_available_models(config):
    """List all available AI models"""
    if "ai_models" not in config:
        print("ERROR: No AI models configuration found!")
        return []
    
    models = []
    for key, value in config["ai_models"].items():
        if key != "active" and key != "default_options":
            models.append(key)
    return models

def switch_model(config, model_name):
    """Switch to a specific AI model"""
    if "ai_models" not in config:
        print("ERROR: No AI models configuration found!")
        return False
    
    available_models = list_available_models(config)
    if model_name not in available_models:
        print(f"ERROR: Model '{model_name}' not found!")
        print(f"Available models: {', '.join(available_models)}")
        return False
    
    # Switch to the new model
    config["ai_models"]["active"] = model_name
    
    # Save configuration
    save_config(config)
    print(f"SUCCESS: Switched to '{model_name}' model")
    
    # Show model info
    model_config = config["ai_models"][model_name]
    print(f"Model Type: {model_config.get('type', 'unknown')}")
    print(f"URL: {model_config.get('url', 'unknown')}")
    print(f"Model: {model_config.get('model', 'unknown')}")
    
    return True

def show_current_model(config):
    """Show current active model information"""
    if "ai_models" not in config:
        print("ERROR: No AI models configuration found!")
        return
    
    active_model = config["ai_models"].get("active", "unknown")
    print(f"Current active model: {active_model}")
    
    if active_model in config["ai_models"]:
        model_config = config["ai_models"][active_model]
        print(f"Type: {model_config.get('type', 'unknown')}")
        print(f"URL: {model_config.get('url', 'unknown')}")
        print(f"Model: {model_config.get('model', 'unknown')}")
        print(f"Timeout: {model_config.get('timeout', 'unknown')} seconds")
    else:
        print("ERROR: Active model configuration not found!")

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("AI Model Switcher")
        print("=" * 30)
        print("Usage:")
        print("  python switch_ai_model.py list                    - List available models")
        print("  python switch_ai_model.py current                 - Show current model")
        print("  python switch_ai_model.py switch <model_name>     - Switch to model")
        print()
        
        # Load config and show current status
        config = load_config()
        if config:
            show_current_model(config)
            print()
            available_models = list_available_models(config)
            print(f"Available models: {', '.join(available_models)}")
        return
    
    command = sys.argv[1].lower()
    
    # Load configuration
    config = load_config()
    if not config:
        return
    
    if command == "list":
        available_models = list_available_models(config)
        print("Available AI models:")
        for i, model in enumerate(available_models, 1):
            model_config = config["ai_models"][model]
            status = " (ACTIVE)" if model == config["ai_models"].get("active") else ""
            print(f"  {i}. {model}{status}")
            print(f"     Type: {model_config.get('type', 'unknown')}")
            print(f"     URL: {model_config.get('url', 'unknown')}")
            print(f"     Model: {model_config.get('model', 'unknown')}")
            print()
    
    elif command == "current":
        show_current_model(config)
    
    elif command == "switch":
        if len(sys.argv) < 3:
            print("ERROR: Please specify a model name to switch to")
            print("Available models:", ', '.join(list_available_models(config)))
            return
        
        model_name = sys.argv[2]
        switch_model(config, model_name)
    
    else:
        print(f"ERROR: Unknown command '{command}'")
        print("Available commands: list, current, switch")

if __name__ == "__main__":
    main()
