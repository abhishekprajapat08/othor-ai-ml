import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  PointElement,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  PointElement
);

interface SessionData {
  session_token: string;
  filename: string;
  rows: number;
  columns: number;
  schema: any;
}

interface DataProfileProps {
  sessionData: SessionData;
  onNext: () => void;
  onBack: () => void;
}

const DataProfile: React.FC<DataProfileProps> = ({ sessionData, onNext, onBack }) => {
  const [profileData, setProfileData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const response = await axios.get(`/api/v1/profile/${sessionData.session_token}`);
        setProfileData(response.data);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to fetch profile data');
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, [sessionData.session_token]);

  if (loading) {
    return (
      <div className="card">
        <div className="loading">
          <div className="spinner"></div>
          <p>Analyzing your data...</p>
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
        <button className="btn btn-secondary" onClick={onBack}>
          Go Back
        </button>
      </div>
    );
  }

  if (!profileData) {
    return (
      <div className="card">
        <div className="error">No profile data available</div>
        <button className="btn btn-secondary" onClick={onBack}>
          Go Back
        </button>
      </div>
    );
  }

  // Prepare chart data
  const columnTypes: Record<string, number> = Object.values(profileData.metadata).reduce((acc: Record<string, number>, col: any) => {
    acc[col.col_type] = (acc[col.col_type] || 0) + 1;
    return acc;
  }, {});

  const nullPercentages = Object.entries(profileData.metadata).map(([col, data]: [string, any]) => ({
    column: col,
    percentage: data.null_percentage
  })).filter(item => item.percentage > 0).sort((a, b) => b.percentage - a.percentage);

  return (
    <div>
      <div className="card">
        <h2>Data Profile Analysis</h2>
        <p style={{ color: '#4a5568', marginBottom: '2rem' }}>
          Comprehensive analysis of your dataset: {sessionData.filename}
        </p>

        {/* Basic Metrics */}
        <div className="grid">
          <div className="metric-card">
            <div className="metric-value">{sessionData.rows.toLocaleString()}</div>
            <div className="metric-label">Total Rows</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{sessionData.columns}</div>
            <div className="metric-label">Total Columns</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{Object.keys(profileData.metadata).length}</div>
            <div className="metric-label">Analyzed Columns</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{Object.keys(profileData.outliers).length}</div>
            <div className="metric-label">Columns with Outliers</div>
          </div>
        </div>

        {/* Column Types Distribution */}
        <div className="chart-container">
          <h3>Column Types Distribution</h3>
          <Bar
            data={{
              labels: Object.keys(columnTypes),
              datasets: [{
                label: 'Number of Columns',
                data: Object.values(columnTypes),
                backgroundColor: [
                  '#667eea',
                  '#764ba2',
                  '#f093fb',
                  '#f5576c',
                  '#4facfe'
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
                  beginAtZero: true,
                  ticks: {
                    stepSize: 1
                  }
                }
              }
            }}
          />
        </div>

        {/* Missing Data Analysis */}
        {nullPercentages.length > 0 && (
          <div className="chart-container">
            <h3>Missing Data Analysis</h3>
            <Bar
              data={{
                labels: nullPercentages.map(item => item.column),
                datasets: [{
                  label: 'Missing Percentage',
                  data: nullPercentages.map(item => item.percentage),
                  backgroundColor: '#f5576c',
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
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                      callback: function(value) {
                        return value + '%';
                      }
                    }
                  }
                }
              }}
            />
          </div>
        )}

        {/* Data Quality Issues */}
        <div className="summary-section">
          <h3>Data Quality Insights</h3>
          {profileData.data_leakage.length > 0 ? (
            <ul className="insights-list">
              {profileData.data_leakage.map((issue: string, index: number) => (
                <li key={index}>⚠️ {issue}</li>
              ))}
            </ul>
          ) : (
            <p>✅ No major data quality issues detected</p>
          )}
        </div>

        {/* Column Details Table */}
        <div className="summary-section">
          <h3>Column Details</h3>
          <div style={{ overflowX: 'auto' }}>
            <table className="table">
              <thead>
                <tr>
                  <th>Column</th>
                  <th>Type</th>
                  <th>Unique Values</th>
                  <th>Missing %</th>
                  <th>Issues</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(profileData.metadata).map(([col, data]: [string, any]) => (
                  <tr key={col}>
                    <td><strong>{col}</strong></td>
                    <td>{data.col_type}</td>
                    <td>{data.unique_count}</td>
                    <td>{data.null_percentage.toFixed(1)}%</td>
                    <td>
                      {data.is_constant && '🔄 Constant'}
                      {data.is_high_cardinality && '📊 High Cardinality'}
                      {data.null_percentage > 20 && '❌ High Missing'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Navigation */}
        <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', marginTop: '2rem' }}>
          <button className="btn btn-secondary" onClick={onBack}>
            ← Back
          </button>
          <button className="btn" onClick={onNext}>
            Train Model →
          </button>
        </div>
      </div>
    </div>
  );
};

export default DataProfile;
