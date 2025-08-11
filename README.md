# Mini AI Analyst as a Service (AaaS)

A comprehensive microservice that allows users to upload business-related CSVs, automatically analyze the data, train machine learning models, and return insights and predictions via an API and dashboard.

## 🚀 Features

### Backend (FastAPI)
- **CSV Ingestion**: Stream-based file upload (up to 50MB)
- **Data Profiling**: Automatic schema inference, outlier detection, correlation analysis
- **AutoML Pipeline**: Automated model training with preprocessing
- **Inference API**: Real-time predictions with confidence scores
- **Insight Generation**: Natural language summaries of data and models

### Frontend (React)
- **Modern Dashboard**: Clean, responsive UI for data upload and analysis
- **Interactive Visualizations**: Charts for data insights and model performance
- **Real-time Updates**: Live status updates during model training
- **Error Handling**: Graceful error states and loading indicators

### ML Pipeline
- **Smart Preprocessing**: Automatic encoding, missing value handling
- **Model Selection**: RandomForest, XGBoost, Logistic Regression
- **Feature Importance**: SHAP values and correlation analysis
- **Model Persistence**: Save and reuse trained models

## 🛠️ Tech Stack

- **Backend**: FastAPI, Python 3.9+
- **ML**: Scikit-learn, XGBoost, Pandas, NumPy
- **Frontend**: React, TypeScript, Chart.js
- **Storage**: Local file system (models and data)
- **Containerization**: Docker & Docker Compose
- **Testing**: pytest

## 📋 Prerequisites

- Python 3.9+
- Node.js 16+
- Docker & Docker Compose (optional)

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <your-repo-url>
cd Assignment

# Start all services
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

#### Backend Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt

# Start backend server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup
```bash
# Install dependencies
cd frontend
npm install

# Start development server
npm start
```

## 📚 API Documentation

### Core Endpoints

#### 1. Upload CSV
```http
POST /upload
Content-Type: multipart/form-data

Response:
{
  "session_token": "uuid",
  "filename": "data.csv",
  "rows": 1000,
  "columns": 10,
  "schema": {...}
}
```

#### 2. Data Profiling
```http
GET /profile/{session_token}

Response:
{
  "metadata": {...},
  "outliers": {...},
  "correlations": {...},
  "skewness": {...}
}
```

#### 3. Model Training
```http
POST /train
{
  "session_token": "uuid",
  "target_column": "churn"
}

Response:
{
  "model_token": "uuid",
  "metrics": {...},
  "feature_importance": {...}
}
```

#### 4. Predictions
```http
POST /predict
{
  "model_token": "uuid",
  "data": [...]
}

Response:
{
  "predictions": [...],
  "confidence_scores": [...]
}
```

#### 5. Summary
```http
GET /summary/{session_token}/{model_token}

Response:
{
  "data_summary": "...",
  "model_summary": "...",
  "insights": [...]
}
```

## 📊 Sample Use Case

1. **Upload Data**: User uploads a customer churn dataset
2. **Auto-Profile**: System detects schema, identifies target variable
3. **Train Model**: Automated preprocessing and model training
4. **Get Insights**: Natural language summary and feature importance
5. **Make Predictions**: Real-time predictions via API

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📁 Project Structure

```
Assignment/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── services/
│   │   └── utils/
│   ├── tests/
│   ├── requirements.txt
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── utils/
│   ├── package.json
│   └── public/
├── data/
├── models/
├── docker-compose.yml
└── README.md
```

## 🔧 Configuration

Environment variables can be set in `.env` file:

```env
# Backend
MAX_FILE_SIZE=52428800  # 50MB
UPLOAD_DIR=./data
MODEL_DIR=./models

# Frontend
REACT_APP_API_URL=http://localhost:8000
```

## 🚀 Deployment

### Production Docker
```bash
docker-compose -f docker-compose.prod.yml up --build
```

### Manual Deployment
1. Build frontend: `npm run build`
2. Serve backend with production ASGI server
3. Configure reverse proxy (nginx)

## 📈 Performance

- **File Upload**: Streaming for large files
- **Model Training**: Background processing
- **Inference**: < 100ms response time
- **Memory Usage**: Optimized for large datasets

## 🔒 Security

- File type validation
- Size limits
- Session-based access
- Input sanitization

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests
4. Submit pull request

## 📝 License

MIT License

## 👨‍💻 Author

[Your Name] - Full Stack AI Developer

## ⏱️ Time Taken

- **Total**: ~10 hours
- **Backend**: 6 hours
- **Frontend**: 3 hours
- **Testing & Documentation**: 1 hour

## 🎯 Optional Features Implemented

- ✅ Background job processing
- ✅ Interactive visualizations
- ✅ SHAP feature importance
- ✅ Natural language summaries
- ✅ Comprehensive error handling
- ✅ Docker containerization
- ✅ Unit tests
- ✅ API documentation
