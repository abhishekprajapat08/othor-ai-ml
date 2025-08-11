import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Bar } from 'react-chartjs-2';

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

interface SummaryProps {
  sessionData: SessionData;
  modelData: ModelData;
  onReset: () => void;
}

const Summary: React.FC<SummaryProps> = ({ sessionData, modelData, onReset }) => {
  const [summaryData, setSummaryData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const response = await axios.get(`/api/v1/summary/${sessionData.session_token}/${modelData.model_token}`);
        setSummaryData(response.data);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to fetch summary');
      } finally {
        setLoading(false);
      }
    };

    fetchSummary();
  }, [sessionData.session_token, modelData.model_token]);

  if (loading) {
    return (
      <div className="card">
        <div className="loading">
          <div className="spinner"></div>
          <p>Generating comprehensive summary...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card">
        <div className="error">
          <strong>Error:</strong> {error}
        </div>
        <button className="btn btn-secondary" onClick={onReset}>
          Start Over
        </button>
      </div>
    );
  }

  return (
    <div>
      <div className="card">
        <h2>Analysis Complete! 🎉</h2>
        <p style={{ color: '#4a5568', marginBottom: '2rem' }}>
          Your data has been analyzed and a machine learning model has been trained successfully.
        </p>

        {/* Success Metrics */}
        <div className="grid">
          <div className="metric-card">
            <div className="metric-value">{sessionData.rows.toLocaleString()}</div>
            <div className="metric-label">Data Points Analyzed</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{sessionData.columns}</div>
            <div className="metric-label">Features Processed</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{modelData.model_type}</div>
            <div className="metric-label">Best Model</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{modelData.training_time.toFixed(2)}s</div>
            <div className="metric-label">Training Time</div>
          </div>
        </div>

        {/* Data Summary */}
        {summaryData && (
          <div className="summary-section">
            <h3>📊 Data Summary</h3>
            <p style={{ lineHeight: '1.6', color: '#4a5568' }}>
              {summaryData.data_summary}
            </p>
          </div>
        )}

        {/* Model Summary */}
        {summaryData && (
          <div className="summary-section">
            <h3>🤖 Model Summary</h3>
            <p style={{ lineHeight: '1.6', color: '#4a5568' }}>
              {summaryData.model_summary}
            </p>
          </div>
        )}

        {/* Model Performance */}
        <div className="summary-section">
          <h3>📈 Model Performance</h3>
          <div className="grid">
            {Object.entries(modelData.metrics).map(([metric, value]: [string, any]) => (
              <div key={metric} className="metric-card">
                <div className="metric-value">
                  {typeof value === 'number' ? value.toFixed(3) : value}
                </div>
                <div className="metric-label">{metric.replace(/_/g, ' ').toUpperCase()}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Feature Importance */}
        {modelData.feature_importance && Object.keys(modelData.feature_importance).length > 0 && (
          <div className="chart-container">
            <h3>🎯 Top Feature Importance</h3>
            <Bar
              data={{
                labels: Object.keys(modelData.feature_importance).slice(0, 10),
                datasets: [{
                  label: 'Importance',
                  data: Object.values(modelData.feature_importance).slice(0, 10),
                  backgroundColor: [
                    '#667eea',
                    '#764ba2',
                    '#f093fb',
                    '#f5576c',
                    '#4facfe',
                    '#00f2fe',
                    '#43e97b',
                    '#38f9d7',
                    '#fa709a',
                    '#fee140'
                  ],
                  borderWidth: 0
                }]
              }}
              options={{
                responsive: true,
                plugins: {
                  legend: {
                    display: false
                  }
                },
                scales: {
                  y: {
                    beginAtZero: true
                  }
                }
              }}
            />
          </div>
        )}

        {/* Key Insights */}
        {summaryData && summaryData.insights && summaryData.insights.length > 0 && (
          <div className="summary-section">
            <h3>💡 Key Insights</h3>
            <ul className="insights-list">
              {summaryData.insights.map((insight: string, index: number) => (
                <li key={index}>{insight}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Recommendations */}
        {summaryData && summaryData.recommendations && summaryData.recommendations.length > 0 && (
          <div className="summary-section">
            <h3>🚀 Recommendations</h3>
            <ul className="insights-list">
              {summaryData.recommendations.map((recommendation: string, index: number) => (
                <li key={index}>✅ {recommendation}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Next Steps */}
        <div className="summary-section">
          <h3>🔄 Next Steps</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '1rem' }}>
            <div style={{ 
              background: '#f7fafc', 
              padding: '1rem', 
              borderRadius: '8px', 
              border: '1px solid #e2e8f0' 
            }}>
              <h4 style={{ marginTop: 0, color: '#2d3748' }}>📊 Monitor Performance</h4>
              <p style={{ fontSize: '0.9rem', color: '#4a5568', margin: 0 }}>
                Track model performance on new data to detect concept drift
              </p>
            </div>
            <div style={{ 
              background: '#f7fafc', 
              padding: '1rem', 
              borderRadius: '8px', 
              border: '1px solid #e2e8f0' 
            }}>
              <h4 style={{ marginTop: 0, color: '#2d3748' }}>🔧 Feature Engineering</h4>
              <p style={{ fontSize: '0.9rem', color: '#4a5568', margin: 0 }}>
                Create new features based on domain knowledge to improve accuracy
              </p>
            </div>
            <div style={{ 
              background: '#f7fafc', 
              padding: '1rem', 
              borderRadius: '8px', 
              border: '1px solid #e2e8f0' 
            }}>
              <h4 style={{ marginTop: 0, color: '#2d3748' }}>🤖 Try Different Models</h4>
              <p style={{ fontSize: '0.9rem', color: '#4a5568', margin: 0 }}>
                Experiment with other algorithms or hyperparameter tuning
              </p>
            </div>
            <div style={{ 
              background: '#f7fafc', 
              padding: '1rem', 
              borderRadius: '8px', 
              border: '1px solid #e2e8f0' 
            }}>
              <h4 style={{ marginTop: 0, color: '#2d3748' }}>📈 Collect More Data</h4>
              <p style={{ fontSize: '0.9rem', color: '#4a5568', margin: 0 }}>
                Gather additional relevant features to enhance predictions
              </p>
            </div>
          </div>
        </div>

        {/* API Access */}
        <div className="summary-section">
          <h3>🔗 API Access</h3>
          <p>You can now use the following tokens to access your data and model via API:</p>
          <div style={{ 
            background: '#f7fafc', 
            padding: '1rem', 
            borderRadius: '8px',
            fontFamily: 'monospace',
            fontSize: '0.9rem',
            wordBreak: 'break-all'
          }}>
            <div><strong>Session Token:</strong> {sessionData.session_token}</div>
            <div><strong>Model Token:</strong> {modelData.model_token}</div>
          </div>
          <p style={{ fontSize: '0.9rem', color: '#4a5568', marginTop: '1rem' }}>
            Use these tokens to make predictions programmatically or access detailed analysis results.
          </p>
        </div>

        {/* Action Buttons */}
        <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', marginTop: '2rem' }}>
          <button className="btn" onClick={onReset}>
            🚀 Start New Analysis
          </button>
          <button className="btn btn-secondary" onClick={() => window.print()}>
            📄 Print Report
          </button>
        </div>
      </div>
    </div>
  );
};

export default Summary;
