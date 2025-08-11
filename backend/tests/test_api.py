import pytest
from fastapi.testclient import TestClient
import pandas as pd
import tempfile
import os
from pathlib import Path

from main import app

client = TestClient(app)

@pytest.fixture
def sample_csv():
    """Create a sample CSV file for testing"""
    data = {
        'age': [25, 30, 35, 40, 45],
        'income': [50000, 60000, 70000, 80000, 90000],
        'churn': [0, 1, 0, 1, 0],
        'category': ['A', 'B', 'A', 'B', 'A']
    }
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        df.to_csv(f.name, index=False)
        yield f.name
    
    # Cleanup
    os.unlink(f.name)

def test_root_endpoint():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Mini AI Analyst API is running!"}

def test_health_check():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "ai-analyst-api"}

def test_upload_csv(sample_csv):
    """Test CSV upload endpoint"""
    with open(sample_csv, 'rb') as f:
        response = client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert "session_token" in data
    assert data["filename"] == "test.csv"
    assert data["rows"] == 5
    assert data["columns"] == 4
    assert "schema" in data

def test_upload_invalid_file():
    """Test upload with invalid file type"""
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
        f.write(b"test data")
        f.flush()
        
        with open(f.name, 'rb') as file:
            response = client.post(
                "/api/v1/upload",
                files={"file": ("test.txt", file, "text/plain")}
            )
    
    os.unlink(f.name)
    assert response.status_code == 400
    assert "Only CSV files are supported" in response.json()["detail"]

def test_profile_endpoint(sample_csv):
    """Test data profiling endpoint"""
    # First upload a file
    with open(sample_csv, 'rb') as f:
        upload_response = client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    session_token = upload_response.json()["session_token"]
    
    # Then get profile
    response = client.get(f"/api/v1/profile/{session_token}")
    assert response.status_code == 200
    data = response.json()
    assert data["session_token"] == session_token
    assert "metadata" in data
    assert "outliers" in data
    assert "correlations" in data
    assert "skewness" in data
    assert "data_leakage" in data

def test_profile_invalid_session():
    """Test profile endpoint with invalid session token"""
    response = client.get("/api/v1/profile/invalid-token")
    assert response.status_code == 404

def test_train_model(sample_csv):
    """Test model training endpoint"""
    # First upload a file
    with open(sample_csv, 'rb') as f:
        upload_response = client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    session_token = upload_response.json()["session_token"]
    
    # Then train model
    train_data = {
        "session_token": session_token,
        "target_column": "churn"
    }
    
    response = client.post("/api/v1/train", json=train_data)
    assert response.status_code == 200
    data = response.json()
    assert "model_token" in data
    assert data["target_column"] == "churn"
    assert "model_type" in data
    assert "metrics" in data
    assert "feature_importance" in data
    assert "training_time" in data

def test_train_model_auto_infer_target(sample_csv):
    """Test model training with automatic target inference"""
    # First upload a file
    with open(sample_csv, 'rb') as f:
        upload_response = client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    session_token = upload_response.json()["session_token"]
    
    # Then train model without specifying target
    train_data = {
        "session_token": session_token
    }
    
    response = client.post("/api/v1/train", json=train_data)
    assert response.status_code == 200
    data = response.json()
    assert "model_token" in data
    assert "target_column" in data

def test_predict_endpoint(sample_csv):
    """Test prediction endpoint"""
    # First upload and train
    with open(sample_csv, 'rb') as f:
        upload_response = client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    session_token = upload_response.json()["session_token"]
    
    train_data = {
        "session_token": session_token,
        "target_column": "churn"
    }
    
    train_response = client.post("/api/v1/train", json=train_data)
    model_token = train_response.json()["model_token"]
    
    # Make prediction
    prediction_data = {
        "model_token": model_token,
        "data": [
            {"age": 30, "income": 65000, "category": "A"},
            {"age": 35, "income": 75000, "category": "B"}
        ]
    }
    
    response = client.post("/api/v1/predict", json=prediction_data)
    assert response.status_code == 200
    data = response.json()
    assert "predictions" in data
    assert "confidence_scores" in data
    assert "prediction_time" in data
    assert len(data["predictions"]) == 2

def test_summary_endpoint(sample_csv):
    """Test summary endpoint"""
    # First upload and train
    with open(sample_csv, 'rb') as f:
        upload_response = client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    session_token = upload_response.json()["session_token"]
    
    train_data = {
        "session_token": session_token,
        "target_column": "churn"
    }
    
    train_response = client.post("/api/v1/train", json=train_data)
    model_token = train_response.json()["model_token"]
    
    # Get summary
    response = client.get(f"/api/v1/summary/{session_token}/{model_token}")
    assert response.status_code == 200
    data = response.json()
    assert "data_summary" in data
    assert "model_summary" in data
    assert "insights" in data
    assert "recommendations" in data

def test_list_sessions(sample_csv):
    """Test listing sessions endpoint"""
    # Upload a file first
    with open(sample_csv, 'rb') as f:
        client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    response = client.get("/api/v1/sessions")
    assert response.status_code == 200
    data = response.json()
    assert "sessions" in data
    assert len(data["sessions"]) > 0

def test_list_models(sample_csv):
    """Test listing models endpoint"""
    # Upload and train first
    with open(sample_csv, 'rb') as f:
        upload_response = client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    session_token = upload_response.json()["session_token"]
    
    train_data = {
        "session_token": session_token,
        "target_column": "churn"
    }
    
    client.post("/api/v1/train", json=train_data)
    
    response = client.get("/api/v1/models")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert len(data["models"]) > 0

def test_delete_session(sample_csv):
    """Test session deletion endpoint"""
    # Upload a file first
    with open(sample_csv, 'rb') as f:
        upload_response = client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    session_token = upload_response.json()["session_token"]
    
    # Delete session
    response = client.delete(f"/api/v1/session/{session_token}")
    assert response.status_code == 200
    assert "deleted successfully" in response.json()["message"]

def test_delete_model(sample_csv):
    """Test model deletion endpoint"""
    # Upload and train first
    with open(sample_csv, 'rb') as f:
        upload_response = client.post(
            "/api/v1/upload",
            files={"file": ("test.csv", f, "text/csv")}
        )
    
    session_token = upload_response.json()["session_token"]
    
    train_data = {
        "session_token": session_token,
        "target_column": "churn"
    }
    
    train_response = client.post("/api/v1/train", json=train_data)
    model_token = train_response.json()["model_token"]
    
    # Delete model
    response = client.delete(f"/api/v1/model/{model_token}")
    assert response.status_code == 200
    assert "deleted successfully" in response.json()["message"]
