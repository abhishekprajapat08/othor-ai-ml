import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';

interface FileUploadProps {
  onFileUpload: (file: File) => void;
}

const FileUpload: React.FC<FileUploadProps> = ({ onFileUpload }) => {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      if (file.type === 'text/csv' || file.name.endsWith('.csv')) {
        onFileUpload(file);
      } else {
        alert('Please upload a CSV file');
      }
    }
  }, [onFileUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv']
    },
    multiple: false,
    maxSize: 52428800 // 50MB
  });

  return (
    <div className="card">
      <h2>Upload Your CSV File</h2>
      <p style={{ color: '#4a5568', marginBottom: '2rem' }}>
        Upload a CSV file (max 50MB) to start analyzing your data and training machine learning models.
      </p>

      <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
        <input {...getInputProps()} />
        {isDragActive ? (
          <p>Drop the CSV file here...</p>
        ) : (
          <div>
            <p>📁 Drag and drop a CSV file here, or click to select</p>
            <p style={{ fontSize: '0.9rem', marginTop: '1rem', opacity: 0.7 }}>
              Supported format: CSV files up to 50MB
            </p>
          </div>
        )}
      </div>

      <div style={{ marginTop: '2rem' }}>
        <h3>What happens next?</h3>
        <ul style={{ color: '#4a5568', lineHeight: '1.6' }}>
          <li>📊 <strong>Data Profiling:</strong> Automatic schema detection and statistical analysis</li>
          <li>🔍 <strong>Outlier Detection:</strong> Identify unusual data points</li>
          <li>📈 <strong>Correlation Analysis:</strong> Find relationships between variables</li>
          <li>🤖 <strong>Model Training:</strong> Train ML models for predictions</li>
          <li>💡 <strong>Insights:</strong> Get actionable recommendations</li>
        </ul>
      </div>

      <div style={{ marginTop: '2rem', padding: '1rem', background: '#f7fafc', borderRadius: '8px' }}>
        <h4 style={{ marginTop: 0, color: '#2d3748' }}>Sample Use Cases:</h4>
        <ul style={{ color: '#4a5568', lineHeight: '1.6' }}>
          <li>Customer churn prediction</li>
          <li>Sales forecasting</li>
          <li>Fraud detection</li>
          <li>Credit risk assessment</li>
          <li>Product recommendation</li>
        </ul>
      </div>
    </div>
  );
};

export default FileUpload;
