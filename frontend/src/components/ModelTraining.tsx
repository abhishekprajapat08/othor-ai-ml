import React, { useState } from 'react';

interface SessionData {
  session_token: string;
  filename: string;
  rows: number;
  columns: number;
  schema: any;
}

interface ModelTrainingProps {
  sessionData: SessionData;
  onTrain: (targetColumn: string) => void;
  onBack: () => void;
}

const ModelTraining: React.FC<ModelTrainingProps> = ({ sessionData, onTrain, onBack }) => {
  const [targetColumn, setTargetColumn] = useState('');
  const [autoDetected, setAutoDetected] = useState<string | null>(null);

  // Auto-detect target column
  React.useEffect(() => {
    const detectTarget = () => {
      const targetKeywords = ['target', 'label', 'class', 'outcome', 'result', 'prediction', 'churn', 'fraud'];
      const candidates = Object.entries(sessionData.schema).map(([col, data]: [string, any]) => {
        let score = 0;
        
        // Check for target keywords in column name
        if (targetKeywords.some(keyword => col.toLowerCase().includes(keyword))) {
          score += 10;
        }
        
        // Check for binary classification (2 unique values)
        if (data.unique_count === 2) {
          score += 5;
        }
        
        // Check for reasonable null percentage
        if (data.null_percentage < 20) {
          score += 3;
        }
        
        // Check for non-high cardinality
        if (!data.is_high_cardinality) {
          score += 2;
        }
        
        return { column: col, score, data };
      });
      
      const bestCandidate = candidates.reduce((best, current) => 
        current.score > best.score ? current : best
      );
      
      if (bestCandidate.score > 5) {
        setAutoDetected(bestCandidate.column);
        setTargetColumn(bestCandidate.column);
      }
    };
    
    detectTarget();
  }, [sessionData.schema]);

  const handleTrain = () => {
    if (targetColumn) {
      onTrain(targetColumn);
    }
  };

  const getColumnType = (colName: string) => {
    const colData = sessionData.schema[colName];
    if (!colData) return 'unknown';
    
    if (colData.col_type === 'numerical') {
      return colData.unique_count === 2 ? 'Binary' : 'Numerical';
    }
    return colData.col_type.charAt(0).toUpperCase() + colData.col_type.slice(1);
  };

  const getProblemType = (colName: string) => {
    const colData = sessionData.schema[colName];
    if (!colData) return 'Unknown';
    
    if (colData.col_type === 'numerical') {
      if (colData.unique_count === 2) {
        return 'Binary Classification';
      } else if (colData.unique_count <= 10) {
        return 'Multi-class Classification';
      } else {
        return 'Regression';
      }
    } else if (colData.col_type === 'categorical') {
      if (colData.unique_count === 2) {
        return 'Binary Classification';
      } else {
        return 'Multi-class Classification';
      }
    }
    return 'Classification';
  };

  return (
    <div className="card">
      <h2>Train Machine Learning Model</h2>
      <p style={{ color: '#4a5568', marginBottom: '2rem' }}>
        Select a target column to train a predictive model. The system will automatically choose the best algorithm.
      </p>

      {/* Auto-detection notice */}
      {autoDetected && (
        <div className="success" style={{ marginBottom: '2rem' }}>
          <strong>Auto-detected target:</strong> "{autoDetected}" - {getProblemType(autoDetected)}
          {autoDetected !== targetColumn && (
            <button 
              className="btn" 
              style={{ marginLeft: '1rem', padding: '4px 12px', fontSize: '0.9rem' }}
              onClick={() => setTargetColumn(autoDetected)}
            >
              Use This
            </button>
          )}
        </div>
      )}

      {/* Target Column Selection */}
      <div className="form-group">
        <label htmlFor="targetColumn">Target Column (What you want to predict):</label>
        <select
          id="targetColumn"
          value={targetColumn}
          onChange={(e) => setTargetColumn(e.target.value)}
          style={{ marginBottom: '1rem' }}
        >
          <option value="">Select a target column...</option>
          {Object.keys(sessionData.schema).map(col => (
            <option key={col} value={col}>
              {col} ({getColumnType(col)})
            </option>
          ))}
        </select>
      </div>

      {/* Selected Column Info */}
      {targetColumn && (
        <div className="summary-section">
          <h3>Selected Target: {targetColumn}</h3>
          <div className="grid">
            <div className="metric-card">
              <div className="metric-value">{getProblemType(targetColumn)}</div>
              <div className="metric-label">Problem Type</div>
            </div>
            <div className="metric-card">
              <div className="metric-value">{sessionData.schema[targetColumn]?.unique_count}</div>
              <div className="metric-label">Unique Values</div>
            </div>
            <div className="metric-card">
              <div className="metric-value">{sessionData.schema[targetColumn]?.null_percentage.toFixed(1)}%</div>
              <div className="metric-label">Missing Data</div>
            </div>
            <div className="metric-card">
              <div className="metric-value">{sessionData.schema[targetColumn]?.col_type}</div>
              <div className="metric-label">Data Type</div>
            </div>
          </div>
        </div>
      )}

      {/* Available Columns */}
      <div className="summary-section">
        <h3>Available Features</h3>
        <p>These columns will be used as features to predict the target:</p>
        <div style={{ overflowX: 'auto' }}>
          <table className="table">
            <thead>
              <tr>
                <th>Column</th>
                <th>Type</th>
                <th>Unique Values</th>
                <th>Missing %</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(sessionData.schema)
                .filter(([col]) => col !== targetColumn)
                .map(([col, data]: [string, any]) => (
                  <tr key={col}>
                    <td><strong>{col}</strong></td>
                    <td>{data.col_type}</td>
                    <td>{data.unique_count}</td>
                    <td>{data.null_percentage.toFixed(1)}%</td>
                    <td>
                      {data.is_constant ? (
                        <span style={{ color: '#e53e3e' }}>❌ Constant (will be removed)</span>
                      ) : data.is_high_cardinality ? (
                        <span style={{ color: '#d69e2e' }}>⚠️ High Cardinality</span>
                      ) : (
                        <span style={{ color: '#38a169' }}>✅ Good Feature</span>
                      )}
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Model Training Info */}
      <div className="summary-section">
        <h3>What happens during training?</h3>
        <ul style={{ color: '#4a5568', lineHeight: '1.6' }}>
          <li>🔧 <strong>Preprocessing:</strong> Handle missing values, encode categorical variables</li>
          <li>📊 <strong>Feature Engineering:</strong> Remove constant columns, scale numerical features</li>
          <li>🤖 <strong>Model Selection:</strong> Test multiple algorithms (Random Forest, XGBoost, Logistic Regression)</li>
          <li>📈 <strong>Evaluation:</strong> Calculate accuracy, precision, recall, F1-score</li>
          <li>🎯 <strong>Feature Importance:</strong> Identify the most important predictors</li>
        </ul>
      </div>

      {/* Navigation */}
      <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', marginTop: '2rem' }}>
        <button className="btn btn-secondary" onClick={onBack}>
          ← Back
        </button>
        <button 
          className="btn" 
          onClick={handleTrain}
          disabled={!targetColumn}
        >
          {targetColumn ? `Train Model (${getProblemType(targetColumn)})` : 'Select Target Column'}
        </button>
      </div>
    </div>
  );
};

export default ModelTraining;
