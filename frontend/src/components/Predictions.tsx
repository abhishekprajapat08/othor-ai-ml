import React, { useState } from 'react';
import { Bar } from 'react-chartjs-2';

interface ModelData {
  model_token: string;
  target_column: string;
  model_type: string;
  metrics: any;
  feature_importance: any;
  training_time: number;
}

interface PredictionsProps {
  modelData: ModelData;
  onPredict: (predictionData: any[]) => void;
  onBack: () => void;
}

const Predictions: React.FC<PredictionsProps> = ({ modelData, onPredict, onBack }) => {
  const [predictionData, setPredictionData] = useState<any[]>([{}]);

  const handleAddRow = () => {
    setPredictionData([...predictionData, {}]);
  };

  const handleRemoveRow = (index: number) => {
    if (predictionData.length > 1) {
      const newData = predictionData.filter((_, i) => i !== index);
      setPredictionData(newData);
    }
  };

  const handleInputChange = (index: number, field: string, value: string) => {
    const newData = [...predictionData];
    newData[index] = { ...newData[index], [field]: value };
    setPredictionData(newData);
  };

  const handlePredict = async () => {
    // Filter out empty rows and validate data
    const validData = predictionData.filter(row => 
      Object.keys(row).length > 0 && Object.values(row).some(val => val !== '')
    );
    
    if (validData.length === 0) {
      alert('Please enter at least one row of data');
      return;
    }

    onPredict(validData);
  };

  // Get feature names from feature importance
  const featureNames = Object.keys(modelData.feature_importance || {});

  return (
    <div className="card">
      <h2>Make Predictions</h2>
      <p style={{ color: '#4a5568', marginBottom: '2rem' }}>
        Use your trained model to make predictions on new data.
      </p>

      {/* Model Info */}
      <div className="summary-section">
        <h3>Model Information</h3>
        <div className="grid">
          <div className="metric-card">
            <div className="metric-value">{modelData.model_type}</div>
            <div className="metric-label">Model Type</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{modelData.target_column}</div>
            <div className="metric-label">Target Column</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{Object.keys(modelData.metrics).length}</div>
            <div className="metric-label">Metrics Available</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{featureNames.length}</div>
            <div className="metric-label">Features</div>
          </div>
        </div>
      </div>

      {/* Model Performance */}
      <div className="summary-section">
        <h3>Model Performance</h3>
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

      {/* Feature Importance Chart */}
      {modelData.feature_importance && Object.keys(modelData.feature_importance).length > 0 && (
        <div className="chart-container">
          <h3>Feature Importance</h3>
          <Bar
            data={{
              labels: Object.keys(modelData.feature_importance).slice(0, 10),
              datasets: [{
                label: 'Importance',
                data: Object.values(modelData.feature_importance).slice(0, 10),
                backgroundColor: '#667eea',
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

      {/* Prediction Input */}
      <div className="summary-section">
        <h3>Enter Data for Prediction</h3>
        <p>Provide values for the features to get predictions:</p>
        
        <div style={{ marginBottom: '1rem' }}>
          <button className="btn btn-secondary" onClick={handleAddRow}>
            + Add Row
          </button>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table className="table">
            <thead>
              <tr>
                <th>Row</th>
                {featureNames.map(feature => (
                  <th key={feature}>{feature}</th>
                ))}
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {predictionData.map((row, index) => (
                <tr key={index}>
                  <td>{index + 1}</td>
                  {featureNames.map(feature => (
                    <td key={feature}>
                      <input
                        type="text"
                        placeholder={`Enter ${feature}`}
                        value={row[feature] || ''}
                        onChange={(e) => handleInputChange(index, feature, e.target.value)}
                        style={{ width: '100%', padding: '8px', border: '1px solid #e2e8f0', borderRadius: '4px' }}
                      />
                    </td>
                  ))}
                  <td>
                    <button 
                      className="btn btn-secondary" 
                      onClick={() => handleRemoveRow(index)}
                      style={{ padding: '4px 8px', fontSize: '0.8rem' }}
                      disabled={predictionData.length === 1}
                    >
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div style={{ marginTop: '1rem' }}>
          <p style={{ fontSize: '0.9rem', color: '#4a5568' }}>
            <strong>Note:</strong> Enter values for all features. Missing values will be filled with defaults.
          </p>
        </div>
      </div>

      {/* Sample Data */}
      <div className="summary-section">
        <h3>Sample Data Format</h3>
        <p>Here's an example of how to format your input data:</p>
        <div style={{ 
          background: '#f7fafc', 
          padding: '1rem', 
          borderRadius: '8px', 
          fontFamily: 'monospace',
          fontSize: '0.9rem'
        }}>
          {featureNames.slice(0, 3).map(feature => (
            <div key={feature}>{feature}: [numerical value]</div>
          ))}
          {featureNames.length > 3 && <div>...</div>}
        </div>
      </div>

      {/* Navigation */}
      <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', marginTop: '2rem' }}>
        <button className="btn btn-secondary" onClick={onBack}>
          ← Back
        </button>
        <button className="btn" onClick={handlePredict}>
          Make Predictions →
        </button>
      </div>
    </div>
  );
};

export default Predictions;
