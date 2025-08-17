#!/usr/bin/env python3
"""
Test script for the Ollama middleware API
"""
import requests
import json

# API endpoint
BASE_URL = "http://localhost:8000/api"

def test_models_endpoint():
    """Test getting available models"""
    print("Testing models endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/models/")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            models = response.json()
            print(f"Models response: {json.dumps(models, indent=2)}")
        else:
            print(f"Error response: {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")

def test_chat_completions():
    """Test chat completions endpoint"""
    print("\nTesting chat completions endpoint...")
    
    payload = {
        "model": "llama3.2",
        "messages": [
            {"role": "user", "content": "Hello, how are you?"}
        ],
        "temperature": 0.7,
        "max_tokens": 100
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)}")
        else:
            print(f"Error response: {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")

def test_streaming_completions():
    """Test streaming chat completions"""
    print("\nTesting streaming chat completions...")
    
    payload = {
        "model": "llama3.2",
        "messages": [
            {"role": "user", "content": "Count from 1 to 5"}
        ],
        "temperature": 0.7,
        "max_tokens": 50,
        "stream": True
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"},
            stream=True
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Streaming response:")
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    print(chunk.decode('utf-8'), end='')
        else:
            print(f"Error response: {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    print("Testing Ollama Middleware API")
    print("=" * 40)
    
    test_models_endpoint()
    test_chat_completions()
    test_streaming_completions()
    
    print("\n" + "=" * 40)
    print("Testing complete!")