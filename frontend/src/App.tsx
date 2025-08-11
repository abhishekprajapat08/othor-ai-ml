import React, { useState, useEffect } from 'react';
import axios from 'axios';
import FileUpload from './components/FileUpload';
import DataProfile from './components/DataProfile';
import ModelTraining from './components/ModelTraining';
import Predictions from './components/Predictions';
import Summary from './components/Summary';
import './App.css';

// Configure axios base URL
axios.defaults.baseURL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

interface SessionData {
  session_token: string;
  filename: string;
  rows: number;
  columns: number;
  schema: any;
}

interface ModelData {
  model_token: string;
  target_column: string;
  model_type: string;
  metrics: any;
  feature_importance: any;
  training_time: number;
}

function App() {
  const [currentStep, setCurrentStep] = useState<'upload' | 'profile' | 'train' | 'predict' | 'summary'>('upload');
  const [sessionData, setSessionData] = useState<SessionData | null>(null);
  const [modelData, setModelData] = useState<ModelData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const handleFileUpload = async (file: File) => {
    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await axios.post('/api/v1/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setSessionData(response.data);
      setSuccess('File uploaded successfully!');
      setCurrentStep('profile');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload file');
    } finally {
      setLoading(false);
    }
  };

  const handleModelTraining = async (targetColumn: string) => {
    if (!sessionData) return;

    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const response = await axios.post('/api/v1/train', {
        session_token: sessionData.session_token,
        target_column: targetColumn,
      });

      setModelData(response.data);
      setSuccess('Model trained successfully!');
      setCurrentStep('predict');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to train model');
    } finally {
      setLoading(false);
    }
  };

  const handlePrediction = async (predictionData: any[]) => {
    if (!modelData) return;

    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const response = await axios.post('/api/v1/predict', {
        model_token: modelData.model_token,
        data: predictionData,
      });

      setSuccess('Predictions generated successfully!');
      setCurrentStep('summary');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate predictions');
    } finally {
      setLoading(false);
    }
  };

  const resetApp = () => {
    setSessionData(null);
    setModelData(null);
    setCurrentStep('upload');
    setError(null);
    setSuccess(null);
  };

  return (
    <div className="App">
      <div className="header">
        <div className="container">
          <h1>Mini AI Analyst</h1>
          <p>Upload CSV files and get automated insights and ML predictions</p>
        </div>
      </div>

      <div className="container">
        {/* Progress Indicator */}
        <div className="progress-indicator">
          <div className={`step ${currentStep === 'upload' ? 'active' : ''} ${['profile', 'train', 'predict', 'summary'].includes(currentStep) ? 'completed' : ''}`}>
            <span className="step-number">1</span>
            <span className="step-label">Upload Data</span>
          </div>
          <div className={`step ${currentStep === 'profile' ? 'active' : ''} ${['train', 'predict', 'summary'].includes(currentStep) ? 'completed' : ''}`}>
            <span className="step-number">2</span>
            <span className="step-label">Profile Data</span>
          </div>
          <div className={`step ${currentStep === 'train' ? 'active' : ''} ${['predict', 'summary'].includes(currentStep) ? 'completed' : ''}`}>
            <span className="step-number">3</span>
            <span className="step-label">Train Model</span>
          </div>
          <div className={`step ${currentStep === 'predict' ? 'active' : ''} ${['summary'].includes(currentStep) ? 'completed' : ''}`}>
            <span className="step-number">4</span>
            <span className="step-label">Make Predictions</span>
          </div>
          <div className={`step ${currentStep === 'summary' ? 'active' : ''}`}>
            <span className="step-number">5</span>
            <span className="step-label">View Summary</span>
          </div>
        </div>

        {/* Error and Success Messages */}
        {error && (
          <div className="error">
            <strong>Error:</strong> {error}
          </div>
        )}

        {success && (
          <div className="success">
            <strong>Success:</strong> {success}
          </div>
        )}

        {/* Loading Spinner */}
        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            <p>Processing...</p>
          </div>
        )}

        {/* Main Content */}
        {!loading && (
          <>
            {currentStep === 'upload' && (
              <FileUpload onFileUpload={handleFileUpload} />
            )}

            {currentStep === 'profile' && sessionData && (
              <DataProfile 
                sessionData={sessionData} 
                onNext={() => setCurrentStep('train')}
                onBack={() => setCurrentStep('upload')}
              />
            )}

            {currentStep === 'train' && sessionData && (
              <ModelTraining 
                sessionData={sessionData}
                onTrain={handleModelTraining}
                onBack={() => setCurrentStep('profile')}
              />
            )}

            {currentStep === 'predict' && modelData && (
              <Predictions 
                modelData={modelData}
                onPredict={handlePrediction}
                onBack={() => setCurrentStep('train')}
              />
            )}

            {currentStep === 'summary' && sessionData && modelData && (
              <Summary 
                sessionData={sessionData}
                modelData={modelData}
                onReset={resetApp}
              />
            )}
          </>
        )}

        {/* Reset Button */}
        {(sessionData || modelData) && (
          <div style={{ textAlign: 'center', marginTop: '2rem' }}>
            <button className="btn btn-secondary" onClick={resetApp}>
              Start Over
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
