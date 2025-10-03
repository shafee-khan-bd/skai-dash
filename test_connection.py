#!/usr/bin/env python3
"""
Simple connection test for the AI client
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.ai_client import AIClient

def test_connection():
    """Test AI connection"""
    print("Testing AI Connection...")
    
    try:
        client = AIClient("config.yaml")
        
        # Show current model
        info = client.get_current_model_info()
        print(f"Current model: {info['name']} ({info['type']})")
        print(f"URL: {info['url']}")
        
        # Test simple connection
        print("Testing connection...")
        response = client.generate_response("Say 'Hello' if you can hear me.", options={"max_tokens": 20})
        print(f"Response: {response}")
        
        print("SUCCESS: Connection is working!")
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        print("Connection failed - check your AI model endpoint")
        return False

if __name__ == "__main__":
    test_connection()
