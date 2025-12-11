"""
Test Perplexity API connection
"""
import os
from dotenv import load_dotenv
import requests

load_dotenv()

api_key = os.getenv('PERPLEXITY_API_KEY')

print(f"API Key found: {api_key[:20]}..." if api_key else "No API key found")

if api_key:
    # Simple test request
    url = "https://api.perplexity.ai/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "sonar-pro",  # Updated model name
        "messages": [
            {
                "role": "user",
                "content": "Find 2 current Python Developer job openings in Bangalore, India with company names and links."
            }
        ]
    }
    
    print("\nTesting Perplexity API...")
    response = requests.post(url, json=payload, headers=headers)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("\n✓ Success!")
        print(f"Response: {result['choices'][0]['message']['content'][:500]}...")
    else:
        print(f"\n✗ Error: {response.status_code}")
        print(f"Response: {response.text}")
