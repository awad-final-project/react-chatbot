"""
Script test API endpoints
Chạy sau khi server đã khởi động: uvicorn main:app --reload
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    print("\n🔍 Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def test_get_models():
    """Test get available models"""
    print("\n🔍 Testing get models...")
    response = requests.get(f"{BASE_URL}/api/models")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def test_rag_model():
    """Test RAG model chat"""
    print("\n🔍 Testing RAG model...")
    payload = {
        "text": "What is useState in React?",
        "model": "rag",
        "top_k": 3
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if "error" not in result:
        print(f"Model: {result.get('model')}")
        print(f"Response preview: {result.get('response', '')[:200]}...")
        print(f"Results count: {result.get('count', 0)}")
    else:
        print(f"Error: {result.get('error')}")
    
    return response.status_code == 200

def test_gemini_model():
    """Test Gemini model chat"""
    print("\n🔍 Testing Gemini model...")
    payload = {
        "text": "Explain React hooks with examples",
        "model": "gemini"
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if "error" not in result:
        print(f"Model: {result.get('model')}")
        print(f"Response preview: {result.get('response', '')[:200]}...")
        print(f"Source: {result.get('source')}")
    else:
        print(f"Error: {result.get('error')}")
    
    return response.status_code == 200

def test_trained_model():
    """Test Trained model chat"""
    print("\n🔍 Testing Trained model...")
    payload = {
        "text": "What is useEffect in React?",
        "model": "trained",
        "max_length": 150
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if "error" not in result:
        print(f"Model: {result.get('model')}")
        print(f"Response preview: {result.get('response', '')[:200]}...")
        print(f"Base model: {result.get('base_model')}")
    else:
        print(f"Error: {result.get('error')}")
    
    return response.status_code == 200

def test_model_info():
    """Test get model info"""
    print("\n🔍 Testing model info...")
    response = requests.get(f"{BASE_URL}/api/models/rag")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def main():
    print("=" * 50)
    print("🚀 Starting API Tests")
    print("=" * 50)
    
    results = {
        "Health Check": test_health(),
        "Get Models": test_get_models(),
        "RAG Model": test_rag_model(),
        "Gemini Model": test_gemini_model(),
        "Trained Model": test_trained_model(),
        "Model Info": test_model_info()
    }
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    total = len(results)
    passed = sum(results.values())
    print(f"\nTotal: {passed}/{total} tests passed")

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to server!")
        print("Please make sure the server is running:")
        print("  uvicorn main:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {e}")
