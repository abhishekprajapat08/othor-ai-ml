import pandas as pd
import numpy as np
from typing import Dict, List, Any
from app.services.data_profiler import DataProfiler
from app.services.ml_pipeline import MLPipeline

class InsightGenerator:
    def __init__(self):
        pass
    
    def generate_data_summary(self, df: pd.DataFrame, schema: Dict[str, Any]) -> str:
        """Generate a natural language summary of the dataset"""
        total_rows = len(df)
        total_cols = len(df.columns)
        
        # Count column types
        col_types = {}
        for col_info in schema.values():
            col_type = col_info['col_type']
            col_types[col_type] = col_types.get(col_type, 0) + 1
        
        # Find columns with missing data
        missing_cols = [col for col, info in schema.items() if info['null_percentage'] > 0]
        missing_percentage = len(missing_cols) / total_cols * 100
        
        # Find high cardinality columns
        high_cardinality_cols = [col for col, info in schema.items() if info['is_high_cardinality']]
        
        # Find constant columns
        constant_cols = [col for col, info in schema.items() if info['is_constant']]
        
        summary = f"This dataset contains {total_rows:,} rows and {total_cols} columns. "
        
        if col_types:
            type_desc = []
            for col_type, count in col_types.items():
                type_desc.append(f"{count} {col_type}")
            summary += f"The columns are distributed as: {', '.join(type_desc)}. "
        
        if missing_cols:
            summary += f"Missing data is present in {len(missing_cols)} columns ({missing_percentage:.1f}% of columns). "
        
        if high_cardinality_cols:
            summary += f"There are {len(high_cardinality_cols)} high cardinality columns that may need special handling. "
        
        if constant_cols:
            summary += f"Found {len(constant_cols)} constant columns with no variance. "
        
        # Add data quality insights
        quality_issues = []
        if missing_percentage > 50:
            quality_issues.append("high missing data rate")
        if len(high_cardinality_cols) > total_cols * 0.3:
            quality_issues.append("many high cardinality features")
        if len(constant_cols) > 0:
            quality_issues.append("constant features present")
        
        if quality_issues:
            summary += f"Data quality concerns include: {', '.join(quality_issues)}. "
        
        return summary
    
    def generate_model_summary(self, model_info: Dict[str, Any], schema: Dict[str, Any]) -> str:
        """Generate a natural language summary of the trained model"""
        target_column = model_info['target_column']
        problem_type = model_info['problem_type']
        model_name = model_info['model_name']
        metrics = model_info['metrics']
        feature_importance = model_info['feature_importance']
        training_time = model_info['training_time']
        
        summary = f"The model was trained to predict '{target_column}' using a {model_name} algorithm. "
        
        # Problem type description
        if problem_type == 'binary_classification':
            summary += "This is a binary classification problem. "
        elif problem_type == 'multiclass_classification':
            summary += "This is a multi-class classification problem. "
        else:
            summary += "This is a regression problem. "
        
        # Model performance
        if 'accuracy' in metrics:
            summary += f"The model achieved {metrics['accuracy']:.3f} accuracy, "
            summary += f"{metrics['precision']:.3f} precision, "
            summary += f"{metrics['recall']:.3f} recall, and "
            summary += f"{metrics['f1_score']:.3f} F1-score. "
        elif 'r2_score' in metrics:
            summary += f"The model achieved R² score of {metrics['r2_score']:.3f}, "
            summary += f"RMSE of {metrics['rmse']:.3f}, and "
            summary += f"MAE of {metrics['mae']:.3f}. "
        
        # Training time
        summary += f"Training completed in {training_time:.2f} seconds. "
        
        # Feature importance
        if feature_importance:
            top_features = list(feature_importance.items())[:5]
            top_feature_names = [feature for feature, _ in top_features]
            summary += f"The top 5 most important features are: {', '.join(top_feature_names)}. "
        
        return summary
    
    def generate_insights(self, df: pd.DataFrame, schema: Dict[str, Any], 
                         correlations: Dict[str, Dict[str, float]], 
                         outliers: Dict[str, List[int]]) -> List[str]:
        """Generate actionable insights from the data"""
        insights = []
        
        # Data quality insights
        missing_cols = [col for col, info in schema.items() if info['null_percentage'] > 20]
        if missing_cols:
            insights.append(f"High missing data (>20%) detected in columns: {', '.join(missing_cols)}")
        
        constant_cols = [col for col, info in schema.items() if info['is_constant']]
        if constant_cols:
            insights.append(f"Constant columns detected: {', '.join(constant_cols)} - consider removing these features")
        
        # Correlation insights
        high_correlations = []
        for col1, corr_dict in correlations.items():
            for col2, corr_value in corr_dict.items():
                if abs(corr_value) > 0.8:
                    high_correlations.append(f"{col1} and {col2} (r={corr_value:.3f})")
        
        if high_correlations:
            insights.append(f"High correlations detected: {', '.join(high_correlations[:3])}")
        
        # Outlier insights
        outlier_cols = [col for col, indices in outliers.items() if len(indices) > 0]
        if outlier_cols:
            total_outliers = sum(len(indices) for indices in outliers.values())
            insights.append(f"Outliers detected in {len(outlier_cols)} columns with {total_outliers} total outlier points")
        
        # Distribution insights
        numerical_cols = [col for col, info in schema.items() if info['col_type'] == 'numerical']
        for col in numerical_cols:
            if col in schema:
                skewness = schema[col].get('skewness', 0)
                if abs(skewness) > 1:
                    direction = "right" if skewness > 0 else "left"
                    insights.append(f"Column '{col}' shows {direction}-skewed distribution (skewness: {skewness:.2f})")
        
        return insights
    
    def generate_recommendations(self, schema: Dict[str, Any], model_info: Dict[str, Any], 
                               insights: List[str]) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Data preprocessing recommendations
        missing_cols = [col for col, info in schema.items() if info['null_percentage'] > 0]
        if missing_cols:
            recommendations.append("Consider imputation strategies for missing values")
        
        high_cardinality_cols = [col for col, info in schema.items() if info['is_high_cardinality']]
        if high_cardinality_cols:
            recommendations.append("Consider feature engineering for high cardinality categorical variables")
        
        # Model recommendations
        metrics = model_info.get('metrics', {})
        if 'accuracy' in metrics and metrics['accuracy'] < 0.7:
            recommendations.append("Model performance is below 70% - consider feature engineering or different algorithms")
        elif 'r2_score' in metrics and metrics['r2_score'] < 0.5:
            recommendations.append("Model explains less than 50% of variance - consider additional features or different approach")
        
        # Feature importance recommendations
        feature_importance = model_info.get('feature_importance', {})
        if feature_importance:
            low_importance_features = [feature for feature, importance in feature_importance.items() if importance < 0.01]
            if low_importance_features:
                recommendations.append(f"Consider removing low-importance features: {', '.join(low_importance_features[:3])}")
        
        # General recommendations
        recommendations.append("Consider cross-validation for more robust model evaluation")
        recommendations.append("Monitor model performance on new data to detect concept drift")
        
        return recommendations
    
    def generate_summary(self, session_token: str, model_token: str, 
                        data_profiler: DataProfiler, ml_pipeline: MLPipeline) -> Dict[str, Any]:
        """Generate comprehensive summary including data and model insights"""
        try:
            # Get session data
            session_data = data_profiler.get_session_data(session_token)
            df = session_data['df']
            schema = session_data['schema']
            correlations = session_data['correlations']
            outliers = session_data['outliers']
            
            # Get model info
            model_info = ml_pipeline.get_model_info(model_token)
            
            # Generate summaries
            data_summary = self.generate_data_summary(df, schema)
            model_summary = self.generate_model_summary(model_info, schema)
            
            # Generate insights and recommendations
            insights = self.generate_insights(df, schema, correlations, outliers)
            recommendations = self.generate_recommendations(schema, model_info, insights)
            
            return {
                'data_summary': data_summary,
                'model_summary': model_summary,
                'insights': insights,
                'recommendations': recommendations
            }
            
        except Exception as e:
            raise Exception(f"Error generating summary: {str(e)}")
