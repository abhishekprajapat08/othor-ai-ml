import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
import json
from pathlib import Path
from app.core.config import settings

class DataProfiler:
    def __init__(self):
        self.sessions = {}
    
    def infer_schema(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Infer schema and metadata for each column"""
        schema = {}
        
        for column in df.columns:
            col_data = df[column]
            dtype = str(col_data.dtype)
            
            # Basic statistics
            unique_count = col_data.nunique()
            null_percentage = (col_data.isnull().sum() / len(col_data)) * 100
            
            # Determine column type
            if dtype in ['object', 'string']:
                # Check if it's datetime
                try:
                    pd.to_datetime(col_data.dropna(), errors='coerce')
                    # If more than 50% are successfully parsed as datetime, consider it datetime
                    parsed_dates = pd.to_datetime(col_data.dropna(), errors='coerce')
                    if parsed_dates.notna().sum() / len(parsed_dates) > 0.5:
                        col_type = 'datetime'
                    else:
                        # Check if it's categorical
                        if unique_count <= min(50, len(col_data) * 0.1):
                            col_type = 'categorical'
                        else:
                            col_type = 'text'
                except:
                    # Check if it's categorical
                    if unique_count <= min(50, len(col_data) * 0.1):
                        col_type = 'categorical'
                    else:
                        col_type = 'text'
            elif dtype in ['int64', 'float64']:
                if unique_count == 2:
                    col_type = 'boolean'
                else:
                    col_type = 'numerical'
            else:
                col_type = 'unknown'
            
            # Check for high cardinality and constant columns
            is_high_cardinality = unique_count > min(100, len(col_data) * 0.5)
            is_constant = unique_count == 1
            
            # Sample values
            sample_values = col_data.dropna().head(5).tolist()
            
            schema[column] = {
                'dtype': dtype,
                'col_type': col_type,
                'unique_count': int(unique_count),
                'null_percentage': float(null_percentage),
                'is_high_cardinality': is_high_cardinality,
                'is_constant': is_constant,
                'sample_values': sample_values
            }
        
        return schema
    
    def detect_outliers(self, df: pd.DataFrame, schema: Dict[str, Any]) -> Dict[str, List[int]]:
        """Detect outliers in numerical columns using IQR method"""
        outliers = {}
        
        for column, info in schema.items():
            if info['col_type'] == 'numerical':
                col_data = df[column].dropna()
                if len(col_data) > 0:
                    Q1 = col_data.quantile(0.25)
                    Q3 = col_data.quantile(0.75)
                    IQR = Q3 - Q1
                    
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    outlier_indices = df[
                        (df[column] < lower_bound) | (df[column] > upper_bound)
                    ].index.tolist()
                    
                    outliers[column] = outlier_indices
        
        return outliers
    
    def calculate_correlations(self, df: pd.DataFrame, schema: Dict[str, Any]) -> Dict[str, Dict[str, float]]:
        """Calculate pairwise correlations between numerical columns"""
        numerical_cols = [col for col, info in schema.items() if info['col_type'] == 'numerical']
        
        if len(numerical_cols) < 2:
            return {}
        
        corr_matrix = df[numerical_cols].corr()
        correlations = {}
        
        for col1 in numerical_cols:
            correlations[col1] = {}
            for col2 in numerical_cols:
                if col1 != col2:
                    correlations[col1][col2] = float(corr_matrix.loc[col1, col2])
        
        return correlations
    
    def calculate_skewness(self, df: pd.DataFrame, schema: Dict[str, Any]) -> Dict[str, float]:
        """Calculate skewness for numerical columns"""
        skewness = {}
        
        for column, info in schema.items():
            if info['col_type'] == 'numerical':
                col_data = df[column].dropna()
                if len(col_data) > 0:
                    skewness[column] = float(col_data.skew())
        
        return skewness
    
    def detect_data_leakage(self, df: pd.DataFrame, schema: Dict[str, Any], target_column: str = None) -> List[str]:
        """Detect potential data leakage issues"""
        leakage_issues = []
        
        # Check for perfect correlations with target
        if target_column and target_column in schema:
            if schema[target_column]['col_type'] == 'numerical':
                numerical_cols = [col for col, info in schema.items() if info['col_type'] == 'numerical']
                for col in numerical_cols:
                    if col != target_column:
                        correlation = abs(df[col].corr(df[target_column]))
                        if correlation > 0.95:
                            leakage_issues.append(f"High correlation ({correlation:.3f}) between {col} and target {target_column}")
        
        # Check for ID-like columns
        for column, info in schema.items():
            if info['unique_count'] == len(df) and info['col_type'] in ['text', 'numerical']:
                leakage_issues.append(f"Column {column} appears to be an ID (unique values = row count)")
        
        # Check for constant columns
        for column, info in schema.items():
            if info['is_constant']:
                leakage_issues.append(f"Column {column} is constant (no variance)")
        
        return leakage_issues
    
    def profile_data(self, session_token: str, file_path: str) -> Dict[str, Any]:
        """Main profiling function"""
        try:
            # Read CSV file
            df = pd.read_csv(file_path)
            
            # Infer schema
            schema = self.infer_schema(df)
            
            # Detect outliers
            outliers = self.detect_outliers(df, schema)
            
            # Calculate correlations
            correlations = self.calculate_correlations(df, schema)
            
            # Calculate skewness
            skewness = self.calculate_skewness(df, schema)
            
            # Detect data leakage
            data_leakage = self.detect_data_leakage(df, schema)
            
            # Store session data
            self.sessions[session_token] = {
                'df': df,
                'file_path': file_path,
                'schema': schema,
                'outliers': outliers,
                'correlations': correlations,
                'skewness': skewness,
                'data_leakage': data_leakage
            }
            
            return {
                'session_token': session_token,
                'metadata': schema,
                'outliers': outliers,
                'correlations': correlations,
                'skewness': skewness,
                'data_leakage': data_leakage
            }
            
        except Exception as e:
            raise Exception(f"Error profiling data: {str(e)}")
    
    def get_session_data(self, session_token: str) -> Dict[str, Any]:
        """Get stored session data"""
        if session_token not in self.sessions:
            raise Exception("Session not found")
        return self.sessions[session_token]
    
    def infer_target_column(self, schema: Dict[str, Any]) -> str:
        """Infer the most likely target column"""
        target_candidates = []
        
        for column, info in schema.items():
            score = 0
            
            # Check for common target column names
            target_keywords = ['target', 'label', 'class', 'outcome', 'result', 'prediction']
            if any(keyword in column.lower() for keyword in target_keywords):
                score += 10
            
            # Check for binary classification (2 unique values)
            if info['unique_count'] == 2:
                score += 5
            
            # Check for reasonable null percentage
            if info['null_percentage'] < 20:
                score += 3
            
            # Check for non-high cardinality
            if not info['is_high_cardinality']:
                score += 2
            
            target_candidates.append((column, score))
        
        # Return the column with highest score
        if target_candidates:
            return max(target_candidates, key=lambda x: x[1])[0]
        
        return None
