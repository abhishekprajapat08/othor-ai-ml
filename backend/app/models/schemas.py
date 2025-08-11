from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any, Union
from datetime import datetime

class UploadResponse(BaseModel):
    session_token: str
    filename: str
    rows: int
    columns: int
    schema: Dict[str, Any]
    
    model_config = {
        'protected_namespaces': ()
    }

class ColumnInfo(BaseModel):
    dtype: str
    unique_count: int
    null_percentage: float
    is_high_cardinality: bool
    is_constant: bool
    sample_values: List[Any]

class ProfileResponse(BaseModel):
    session_token: str
    metadata: Dict[str, ColumnInfo]
    outliers: Dict[str, List[int]]
    correlations: Dict[str, Dict[str, float]]
    skewness: Dict[str, float]
    data_leakage: List[str]

class TrainRequest(BaseModel):
    session_token: str
    target_column: Optional[str] = None

class TrainResponse(BaseModel):
    model_token: str
    target_column: str
    model_type: str
    metrics: Dict[str, float]
    feature_importance: Dict[str, float]
    training_time: float
    
    model_config = {
        'protected_namespaces': ()
    }

class PredictRequest(BaseModel):
    model_token: str
    data: List[Dict[str, Any]]

class PredictResponse(BaseModel):
    predictions: List[Any]
    confidence_scores: List[float]
    prediction_time: float

class SummaryResponse(BaseModel):
    data_summary: str
    model_summary: str
    insights: List[str]
    recommendations: List[str]
    
    model_config = {
        'protected_namespaces': ()
    }

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
