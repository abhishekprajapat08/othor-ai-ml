from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
import uuid
import os
from pathlib import Path
from typing import List, Dict, Any
import shutil

from app.models.schemas import (
    UploadResponse, ProfileResponse, TrainRequest, TrainResponse,
    PredictRequest, PredictResponse, SummaryResponse, ErrorResponse
)
from app.services.data_profiler import DataProfiler
from app.services.ml_pipeline import MLPipeline
from app.services.insight_generator import InsightGenerator
from app.core.config import settings

router = APIRouter()

# Initialize services
data_profiler = DataProfiler()
ml_pipeline = MLPipeline()
insight_generator = InsightGenerator()

@router.post("/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    """
    Upload a CSV file for analysis.
    
    - **file**: CSV file to upload (max 50MB)
    - Returns session token for further API access
    """
    try:
        # Validate file type
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="Only CSV files are supported")
        
        # Validate file size
        if file.size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400, 
                detail=f"File size exceeds maximum limit of {settings.MAX_FILE_SIZE} bytes"
            )
        
        # Generate session token
        session_token = str(uuid.uuid4())
        
        # Save file
        file_path = Path(settings.UPLOAD_DIR) / f"{session_token}_{file.filename}"
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Profile the data
        profile_result = data_profiler.profile_data(session_token, str(file_path))
        
        return UploadResponse(
            session_token=session_token,
            filename=file.filename,
            rows=len(data_profiler.sessions[session_token]['df']),
            columns=len(data_profiler.sessions[session_token]['df'].columns),
            schema=profile_result['metadata']
        )
        
    except Exception as e:
        import traceback
        print(f"Upload error: {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/profile/{session_token}", response_model=ProfileResponse)
async def get_profile(session_token: str):
    """
    Get detailed profiling information for uploaded data.
    
    - **session_token**: Session token from upload endpoint
    - Returns comprehensive data analysis including outliers, correlations, etc.
    """
    try:
        session_data = data_profiler.get_session_data(session_token)
        
        return ProfileResponse(
            session_token=session_token,
            metadata=session_data['schema'],
            outliers=session_data['outliers'],
            correlations=session_data['correlations'],
            skewness=session_data['skewness'],
            data_leakage=session_data['data_leakage']
        )
        
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/train", response_model=TrainResponse)
async def train_model(request: TrainRequest):
    """
    Train a machine learning model on the uploaded data.
    
    - **session_token**: Session token from upload endpoint
    - **target_column**: Column to predict (optional, will be inferred if not provided)
    - Returns model token and training metrics
    """
    try:
        # Get session data
        session_data = data_profiler.get_session_data(request.session_token)
        schema = session_data['schema']
        
        # Determine target column
        target_column = request.target_column
        if not target_column:
            target_column = data_profiler.infer_target_column(schema)
            if not target_column:
                raise HTTPException(
                    status_code=400, 
                    detail="Could not infer target column. Please specify target_column parameter."
                )
        
        # Train model
        training_result = ml_pipeline.train_model(
            request.session_token, 
            target_column, 
            data_profiler
        )
        
        return TrainResponse(
            model_token=training_result['model_token'],
            target_column=training_result['target_column'],
            model_type=training_result['model_type'],
            metrics=training_result['metrics'],
            feature_importance=training_result['feature_importance'],
            training_time=training_result['training_time']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict", response_model=PredictResponse)
async def make_prediction(request: PredictRequest):
    """
    Make predictions using a trained model.
    
    - **model_token**: Model token from training endpoint
    - **data**: List of dictionaries containing feature values
    - Returns predictions and confidence scores
    """
    try:
        prediction_result = ml_pipeline.predict(request.model_token, request.data)
        
        return PredictResponse(
            predictions=prediction_result['predictions'],
            confidence_scores=prediction_result['confidence_scores'],
            prediction_time=prediction_result['prediction_time']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary/{session_token}/{model_token}", response_model=SummaryResponse)
async def get_summary(session_token: str, model_token: str):
    """
    Get natural language summary of data and model.
    
    - **session_token**: Session token from upload endpoint
    - **model_token**: Model token from training endpoint
    - Returns comprehensive summary with insights and recommendations
    """
    try:
        summary_result = insight_generator.generate_summary(
            session_token, 
            model_token, 
            data_profiler, 
            ml_pipeline
        )
        
        return SummaryResponse(
            data_summary=summary_result['data_summary'],
            model_summary=summary_result['model_summary'],
            insights=summary_result['insights'],
            recommendations=summary_result['recommendations']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sessions")
async def list_sessions():
    """
    List all active sessions.
    
    Returns list of session tokens and basic information.
    """
    try:
        sessions = []
        for session_token, session_data in data_profiler.sessions.items():
            sessions.append({
                'session_token': session_token,
                'filename': Path(session_data['file_path']).name,
                'rows': len(session_data['df']),
                'columns': len(session_data['df'].columns),
                'upload_time': 'N/A'  # Could add timestamp tracking
            })
        
        return {'sessions': sessions}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models")
async def list_models():
    """
    List all trained models.
    
    Returns list of model tokens and basic information.
    """
    try:
        models = []
        for model_token, model_info in ml_pipeline.models.items():
            models.append({
                'model_token': model_token,
                'target_column': model_info['target_column'],
                'model_type': model_info['model_name'],
                'problem_type': model_info['problem_type'],
                'training_time': model_info['training_time']
            })
        
        return {'models': models}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/session/{session_token}")
async def delete_session(session_token: str):
    """
    Delete a session and associated data.
    
    - **session_token**: Session token to delete
    """
    try:
        if session_token in data_profiler.sessions:
            # Remove file
            file_path = data_profiler.sessions[session_token]['file_path']
            if os.path.exists(file_path):
                os.remove(file_path)
            
            # Remove session data
            del data_profiler.sessions[session_token]
            
            return {"message": f"Session {session_token} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Session not found")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/model/{model_token}")
async def delete_model(model_token: str):
    """
    Delete a trained model.
    
    - **model_token**: Model token to delete
    """
    try:
        if model_token in ml_pipeline.models:
            # Remove model file
            model_path = ml_pipeline.models[model_token]['model_path']
            if os.path.exists(model_path):
                os.remove(model_path)
            
            # Remove model info
            del ml_pipeline.models[model_token]
            
            return {"message": f"Model {model_token} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Model not found")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
