#!/usr/bin/env python3
"""
Simple test script to verify the backend functionality
"""

import requests
import json
import time

# Backend URL
BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_upload():
    """Test file upload"""
    try:
        # Upload sample CSV
        with open("data/sample_churn.csv", "rb") as f:
            files = {"file": ("sample_churn.csv", f, "text/csv")}
            response = requests.post(f"{BASE_URL}/api/v1/upload", files=files)
        
        print(f"✅ Upload test: {response.status_code}")
        data = response.json()
        print(f"   Session token: {data['session_token']}")
        print(f"   Rows: {data['rows']}, Columns: {data['columns']}")
        return data['session_token']
    except Exception as e:
        print(f"❌ Upload test failed: {e}")
        return None

def test_profile(session_token):
    """Test data profiling"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/profile/{session_token}")
        print(f"✅ Profile test: {response.status_code}")
        data = response.json()
        print(f"   Columns analyzed: {len(data['metadata'])}")
        print(f"   Outliers found: {len(data['outliers'])}")
        return True
    except Exception as e:
        print(f"❌ Profile test failed: {e}")
        return False

def test_training(session_token):
    """Test model training"""
    try:
        response = requests.post(f"{BASE_URL}/api/v1/train", json={
            "session_token": session_token,
            "target_column": "churn"
        })
        print(f"✅ Training test: {response.status_code}")
        data = response.json()
        print(f"   Model token: {data['model_token']}")
        print(f"   Model type: {data['model_type']}")
        print(f"   Training time: {data['training_time']:.2f}s")
        return data['model_token']
    except Exception as e:
        print(f"❌ Training test failed: {e}")
        return None

def test_prediction(model_token):
    """Test prediction"""
    try:
        # Sample prediction data
        prediction_data = [
            {
                "age": 30,
                "gender": "Female",
                "tenure": 5,
                "monthly_charges": 50.0,
                "total_charges": 250.0,
                "contract_type": "Month-to-month",
                "payment_method": "Electronic check",
                "internet_service": "DSL",
                "online_security": "No",
                "online_backup": "No",
                "device_protection": "No",
                "tech_support": "No",
                "streaming_tv": "No",
                "streaming_movies": "No",
                "paperless_billing": "Yes"
            }
        ]
        
        response = requests.post(f"{BASE_URL}/api/v1/predict", json={
            "model_token": model_token,
            "data": prediction_data
        })
        print(f"✅ Prediction test: {response.status_code}")
        data = response.json()
        print(f"   Prediction: {data['predictions']}")
        print(f"   Confidence: {data['confidence_scores']}")
        return True
    except Exception as e:
        print(f"❌ Prediction test failed: {e}")
        return False

def test_summary(session_token, model_token):
    """Test summary generation"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/summary/{session_token}/{model_token}")
        print(f"✅ Summary test: {response.status_code}")
        data = response.json()
        print(f"   Data summary length: {len(data['data_summary'])}")
        print(f"   Model summary length: {len(data['model_summary'])}")
        print(f"   Insights count: {len(data['insights'])}")
        return True
    except Exception as e:
        print(f"❌ Summary test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Mini AI Analyst Backend Tests")
    print("=" * 50)
    
    # Test health
    if not test_health():
        print("❌ Backend is not running. Please start the backend first.")
        return
    
    print("\n" + "=" * 50)
    
    # Test upload
    session_token = test_upload()
    if not session_token:
        print("❌ Upload failed. Stopping tests.")
        return
    
    print("\n" + "=" * 50)
    
    # Test profile
    if not test_profile(session_token):
        print("❌ Profile failed. Stopping tests.")
        return
    
    print("\n" + "=" * 50)
    
    # Test training
    model_token = test_training(session_token)
    if not model_token:
        print("❌ Training failed. Stopping tests.")
        return
    
    print("\n" + "=" * 50)
    
    # Test prediction
    if not test_prediction(model_token):
        print("❌ Prediction failed.")
    
    print("\n" + "=" * 50)
    
    # Test summary
    if not test_summary(session_token, model_token):
        print("❌ Summary failed.")
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")

if __name__ == "__main__":
    main()
