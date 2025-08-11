import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    mean_squared_error, r2_score, classification_report
)
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("Warning: XGBoost not available. Using only scikit-learn models.")
import joblib
import uuid
import time
from typing import Dict, List, Any, Tuple, Optional
from pathlib import Path
try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print("Warning: SHAP not available. Feature importance will use model's built-in methods.")
from app.core.config import settings

class MLPipeline:
    def __init__(self):
        self.models = {}
        self.preprocessors = {}
        self.label_encoders = {}
    
    def preprocess_data(self, df: pd.DataFrame, schema: Dict[str, Any], target_column: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Preprocess data for ML training"""
        df_processed = df.copy()
        preprocessors = {}
        
        # Handle missing values in features (not target)
        for column, info in schema.items():
            if column == target_column:
                continue
                
            if info['null_percentage'] > 0:
                if info['col_type'] == 'numerical':
                    # Fill with median for numerical
                    median_val = df_processed[column].median()
                    df_processed.loc[:, column] = df_processed[column].fillna(median_val)
                else:
                    # Fill with mode for categorical/text
                    mode_val = df_processed[column].mode()[0] if len(df_processed[column].mode()) > 0 else 'Unknown'
                    df_processed.loc[:, column] = df_processed[column].fillna(mode_val)
        
        # Handle missing values in target column
        if schema[target_column]['null_percentage'] > 0:
            if schema[target_column]['col_type'] == 'numerical':
                median_val = df_processed[target_column].median()
                df_processed.loc[:, target_column] = df_processed[target_column].fillna(median_val)
            else:
                mode_val = df_processed[target_column].mode()[0] if len(df_processed[target_column].mode()) > 0 else 'Unknown'
                df_processed.loc[:, target_column] = df_processed[target_column].fillna(mode_val)
        
        # Encode categorical variables and text variables with low cardinality (features only)
        label_encoders = {}
        for column, info in schema.items():
            if column == target_column:
                continue
                
            # Encode categorical and text columns with low cardinality
            if info['col_type'] in ['categorical', 'text'] and info['unique_count'] <= 10:
                print(f"Encoding column: {column} (type: {info['col_type']}, unique: {info['unique_count']})")
                le = LabelEncoder()
                # Normalize case for string columns to avoid case sensitivity issues
                if info['col_type'] in ['categorical', 'text']:
                    df_processed[column] = df_processed[column].astype(str).str.title()
                df_processed[column] = le.fit_transform(df_processed[column])
                label_encoders[column] = le
                print(f"  Values after encoding: {df_processed[column].head().tolist()}")
        
        # Remove constant and high cardinality columns
        columns_to_drop = []
        for column, info in schema.items():
            if column == target_column:
                continue
                
            if info['is_constant'] or info['is_high_cardinality']:
                columns_to_drop.append(column)
        
        df_processed = df_processed.drop(columns=columns_to_drop)
        
        # Scale numerical features
        numerical_cols = [col for col in df_processed.columns 
                         if col != target_column and schema[col]['col_type'] == 'numerical']
        
        if numerical_cols:
            scaler = StandardScaler()
            df_processed[numerical_cols] = scaler.fit_transform(df_processed[numerical_cols])
            preprocessors['scaler'] = scaler
        
        preprocessors['label_encoders'] = label_encoders
        preprocessors['dropped_columns'] = columns_to_drop
        
        return df_processed, preprocessors
    
    def determine_problem_type(self, target_values: pd.Series) -> str:
        """Determine if it's classification or regression"""
        unique_count = target_values.nunique()
        
        if unique_count == 2:
            return 'binary_classification'
        elif unique_count <= 10:
            return 'multiclass_classification'
        else:
            return 'regression'
    
    def select_best_model(self, X_train: pd.DataFrame, y_train: pd.Series, problem_type: str) -> Any:
        """Select and train the best model based on problem type"""
        models = {}
        
        if problem_type == 'binary_classification':
            models['random_forest'] = RandomForestClassifier(n_estimators=100, random_state=settings.RANDOM_STATE)
            models['logistic_regression'] = LogisticRegression(random_state=settings.RANDOM_STATE, max_iter=1000)
            if XGBOOST_AVAILABLE:
                models['xgboost'] = xgb.XGBClassifier(random_state=settings.RANDOM_STATE)
            
        elif problem_type == 'multiclass_classification':
            models['random_forest'] = RandomForestClassifier(n_estimators=100, random_state=settings.RANDOM_STATE)
            models['logistic_regression'] = LogisticRegression(random_state=settings.RANDOM_STATE, max_iter=1000)
            if XGBOOST_AVAILABLE:
                models['xgboost'] = xgb.XGBClassifier(random_state=settings.RANDOM_STATE)
            
        else:  # regression
            models['random_forest'] = RandomForestRegressor(n_estimators=100, random_state=settings.RANDOM_STATE)
            models['linear_regression'] = LinearRegression()
            if XGBOOST_AVAILABLE:
                models['xgboost'] = xgb.XGBRegressor(random_state=settings.RANDOM_STATE)
        
        # Train all models and select the best one
        best_model = None
        best_score = -np.inf
        best_model_name = None
        
        for name, model in models.items():
            model.fit(X_train, y_train)
            score = model.score(X_train, y_train)
            
            if score > best_score:
                best_score = score
                best_model = model
                best_model_name = name
        
        return best_model, best_model_name
    
    def calculate_metrics(self, y_true: pd.Series, y_pred: pd.Series, problem_type: str) -> Dict[str, float]:
        """Calculate appropriate metrics based on problem type"""
        metrics = {}
        
        if problem_type in ['binary_classification', 'multiclass_classification']:
            metrics['accuracy'] = float(accuracy_score(y_true, y_pred))
            metrics['precision'] = float(precision_score(y_true, y_pred, average='weighted'))
            metrics['recall'] = float(recall_score(y_true, y_pred, average='weighted'))
            metrics['f1_score'] = float(f1_score(y_true, y_pred, average='weighted'))
        else:
            metrics['rmse'] = float(np.sqrt(mean_squared_error(y_true, y_pred)))
            metrics['r2_score'] = float(r2_score(y_true, y_pred))
            metrics['mae'] = float(np.mean(np.abs(y_true - y_pred)))
        
        return metrics
    
    def get_feature_importance(self, model: Any, feature_names: List[str], problem_type: str) -> Dict[str, float]:
        """Extract feature importance from the model"""
        importance_dict = {}
        
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importances = np.abs(model.coef_)
            if len(importances.shape) > 1:
                importances = np.mean(importances, axis=0)
        else:
            return {}
        
        for feature, importance in zip(feature_names, importances):
            importance_dict[feature] = float(importance)
        
        # Sort by importance
        importance_dict = dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))
        
        return importance_dict
    
    def train_model(self, session_token: str, target_column: str, data_profiler) -> Dict[str, Any]:
        """Main training function"""
        start_time = time.time()
        
        try:
            # Get session data
            session_data = data_profiler.get_session_data(session_token)
            df = session_data['df']
            schema = session_data['schema']
            
            # Validate target column
            if target_column not in df.columns:
                raise Exception(f"Target column '{target_column}' not found in dataset")
            
            # Preprocess data
            df_processed, preprocessors = self.preprocess_data(df, schema, target_column)
            
            # Encode target column if it's categorical
            target_encoder = None
            print(f"Target column type: {schema[target_column]['col_type']}")
            print(f"Target values before encoding: {df_processed[target_column].head().tolist()}")
            
            if schema[target_column]['col_type'] == 'categorical':
                target_encoder = LabelEncoder()
                df_processed[target_column] = target_encoder.fit_transform(df_processed[target_column].astype(str))
                preprocessors['target_encoder'] = target_encoder
                print(f"Target values after encoding: {df_processed[target_column].head().tolist()}")
            
            print(f"Target column dtype after processing: {df_processed[target_column].dtype}")
            
            # Prepare features and target
            X = df_processed.drop(columns=[target_column])
            y = df_processed[target_column]
            
            print(f"Final X columns: {X.columns.tolist()}")
            print(f"X dtypes: {X.dtypes.to_dict()}")
            print(f"X sample values: {X.head().to_dict()}")
            
            # Determine problem type
            problem_type = self.determine_problem_type(y)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=settings.TEST_SIZE, random_state=settings.RANDOM_STATE
            )
            
            # Select and train best model
            model, model_name = self.select_best_model(X_train, y_train, problem_type)
            
            # Make predictions
            y_pred = model.predict(X_test)
            
            # Calculate metrics
            metrics = self.calculate_metrics(y_test, y_pred, problem_type)
            
            # Get feature importance
            feature_importance = self.get_feature_importance(model, X.columns.tolist(), problem_type)
            
            # Generate model token
            model_token = str(uuid.uuid4())
            
            # Save model and preprocessors
            model_path = Path(settings.MODEL_DIR) / f"{model_token}.joblib"
            joblib.dump({
                'model': model,
                'preprocessors': preprocessors,
                'feature_names': X.columns.tolist(),
                'target_column': target_column,
                'problem_type': problem_type,
                'schema': schema
            }, model_path)
            
            # Store model info
            self.models[model_token] = {
                'model_path': str(model_path),
                'target_column': target_column,
                'problem_type': problem_type,
                'model_name': model_name,
                'metrics': metrics,
                'feature_importance': feature_importance,
                'training_time': time.time() - start_time
            }
            
            return {
                'model_token': model_token,
                'target_column': target_column,
                'model_type': f"{model_name}_{problem_type}",
                'metrics': metrics,
                'feature_importance': feature_importance,
                'training_time': time.time() - start_time
            }
            
        except Exception as e:
            import traceback
            print(f"Training error details: {str(e)}")
            print(f"Target column: {target_column}")
            print(f"Target column type: {schema[target_column]['col_type'] if target_column in schema else 'Not found'}")
            print(f"Target values sample: {df[target_column].head().tolist() if target_column in df.columns else 'Column not found'}")
            print(f"Traceback: {traceback.format_exc()}")
            raise Exception(f"Error training model: {str(e)}")
    
    def predict(self, model_token: str, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Make predictions using a trained model"""
        start_time = time.time()
        
        try:
            if model_token not in self.models:
                raise Exception("Model not found")
            
            # Load model
            model_path = self.models[model_token]['model_path']
            model_data = joblib.load(model_path)
            
            model = model_data['model']
            preprocessors = model_data['preprocessors']
            feature_names = model_data['feature_names']
            target_column = model_data['target_column']
            problem_type = model_data['problem_type']
            
            # Convert input data to DataFrame
            df_input = pd.DataFrame(data)
            
            # Apply preprocessing
            df_processed = df_input.copy()
            
            # Handle missing values
            for column in df_processed.columns:
                if column in preprocessors.get('label_encoders', {}):
                    # Fill missing categorical values
                    mode_val = df_processed[column].mode()[0] if len(df_processed[column].mode()) > 0 else 'Unknown'
                    df_processed.loc[:, column] = df_processed[column].fillna(mode_val)
                elif df_processed[column].dtype in ['int64', 'float64']:
                    # Fill missing numerical values
                    median_val = df_processed[column].median()
                    df_processed.loc[:, column] = df_processed[column].fillna(median_val)
            
            # Encode categorical variables
            for column, le in preprocessors.get('label_encoders', {}).items():
                if column in df_processed.columns:
                    # Normalize case to match training data
                    df_processed[column] = df_processed[column].astype(str).str.title()
                    try:
                        df_processed[column] = le.transform(df_processed[column])
                    except ValueError as e:
                        # Handle unseen labels by using the most common label
                        print(f"Warning: Unseen label in column {column}, using most common value")
                        most_common = le.classes_[0]  # Use first class as fallback
                        df_processed[column] = le.transform([most_common] * len(df_processed))
            
            # Remove dropped columns
            for column in preprocessors.get('dropped_columns', []):
                if column in df_processed.columns:
                    df_processed = df_processed.drop(columns=[column])
            
            # Scale numerical features
            if 'scaler' in preprocessors:
                numerical_cols = [col for col in df_processed.columns if col in feature_names]
                if numerical_cols:
                    df_processed[numerical_cols] = preprocessors['scaler'].transform(df_processed[numerical_cols])
            
            # Ensure all required features are present
            missing_features = set(feature_names) - set(df_processed.columns)
            if missing_features:
                raise Exception(f"Missing features: {missing_features}")
            
            # Select only the features used in training
            X = df_processed[feature_names]
            
            # Make predictions
            predictions = model.predict(X)
            
            # Calculate confidence scores (for classification)
            confidence_scores = []
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(X)
                confidence_scores = np.max(proba, axis=1).tolist()
            else:
                confidence_scores = [1.0] * len(predictions)
            
            return {
                'predictions': predictions.tolist(),
                'confidence_scores': confidence_scores,
                'prediction_time': time.time() - start_time
            }
            
        except Exception as e:
            raise Exception(f"Error making predictions: {str(e)}")
    
    def get_model_info(self, model_token: str) -> Dict[str, Any]:
        """Get information about a trained model"""
        if model_token not in self.models:
            raise Exception("Model not found")
        
        return self.models[model_token]
