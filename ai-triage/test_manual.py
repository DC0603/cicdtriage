#!/usr/bin/env python3
"""
Quick test script for manual triage testing
"""
import requests
import json
import os

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=10)
        print(f"Health check: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_triage():
    """Test triage endpoint with sample data"""
    sample_request = {
        "provider": "github",
        "repo": "test/repo",
        "branch": "main", 
        "commit": "abc123",
        "logs": "Build failed: npm test\nError: Cannot find module 'jest'\n    at require (test.js:1:15)",
        "metadata": {"run_id": 12345},
        "auto_apply": False
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/triage",
            json=sample_request,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        print(f"Triage test: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Root cause: {result.get('root_cause', 'N/A')}")
            print(f"Confidence: {result.get('confidence', 'N/A')}")
            print(f"Suggestions: {len(result.get('suggestions', []))}")
        else:
            print(f"Error response: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Triage test failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing CI/CD Auto-Triage Agent...")
    print("=" * 50)
    
    # Check if OpenAI API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  OPENAI_API_KEY not set in environment")
        print("   Set it in your .env file or container environment")
    
    print("\n1. Testing health endpoint...")
    health_ok = test_health()
    
    print("\n2. Testing manual triage...")
    triage_ok = test_triage()
    
    print("\n" + "=" * 50)
    print(f"Health: {'✓' if health_ok else '✗'}")
    print(f"Triage: {'✓' if triage_ok else '✗'}")
    
    if health_ok and triage_ok:
        print("🎉 All tests passed!")
    else:
        print("❌ Some tests failed - check the logs above")