# How to Run Mini AI Analyst Application

## Option 1: Docker (Recommended - Easiest)

### Prerequisites
- Docker installed
- Docker Compose installed

### Quick Start
```bash
# Clone the repository (if not already done)
git clone <your-repo-url>
cd Assignment

# Make the start script executable
chmod +x start.sh

# Run the entire application
./start.sh
```

### Manual Docker Setup
```bash
# Create necessary directories
mkdir -p data models

# Build and start services
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Option 2: Local Development (with Virtual Environment)

### Prerequisites
- Python 3.9+ installed
- Node.js 16+ installed
- Git installed

### Backend Setup (with venv)

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p data models

# Run the backend server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
# Open a new terminal and navigate to frontend directory
cd frontend

# Install Node.js dependencies
npm install

# Set the API URL environment variable
# On Windows:
set REACT_APP_API_URL=http://localhost:8000
# On macOS/Linux:
export REACT_APP_API_URL=http://localhost:8000

# Run the frontend development server
npm start
```

### Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## Testing the Application

### Using Sample Data
1. Open http://localhost:3000 in your browser
2. Upload one of the sample CSV files from the `data/` directory:
   - `data/sample_churn.csv` (for classification)
   - `data/sample_sales.csv` (for regression)
3. Follow the workflow: Upload → Profile → Train → Predict → Summary

### API Testing
```bash
# Test backend directly
python test_backend.py

# Or use curl
curl http://localhost:8000/health
```

## Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   # Check what's using the port
   netstat -ano | findstr :8000  # Windows
   lsof -i :8000                 # macOS/Linux
   
   # Kill the process or use different ports
   ```

2. **Virtual environment not activated**
   ```bash
   # Make sure you see (venv) in your terminal prompt
   # If not, activate it:
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # macOS/Linux
   ```

3. **Dependencies not installed**
   ```bash
   # Reinstall requirements
   pip install -r requirements.txt
   ```

4. **Frontend can't connect to backend**
   - Ensure backend is running on port 8000
   - Check REACT_APP_API_URL environment variable
   - Verify CORS settings in backend

### Environment Variables

For local development, you can create a `.env` file in the backend directory:

```env
MAX_FILE_SIZE=52428800
UPLOAD_DIR=./data
MODEL_DIR=./models
RANDOM_STATE=42
TEST_SIZE=0.2
```

## Stopping the Application

### Docker
```bash
# Stop all services
docker-compose down

# Stop and remove volumes (deletes data)
docker-compose down -v
```

### Local Development
```bash
# Stop backend: Ctrl+C in the backend terminal
# Stop frontend: Ctrl+C in the frontend terminal

# Deactivate virtual environment
deactivate
```

## File Structure After Setup

```
Assignment/
├── backend/
│   ├── venv/                    # Virtual environment (local dev)
│   ├── data/                    # Uploaded CSV files
│   ├── models/                  # Trained model files
│   └── ...
├── frontend/
│   ├── node_modules/            # Node.js dependencies
│   └── ...
├── data/                        # Sample CSV files
├── models/                      # Shared model storage (Docker)
└── ...
```

## Next Steps

1. **Upload a CSV file** through the web interface
2. **View data profiling** results
3. **Train a model** by selecting a target column
4. **Make predictions** on new data
5. **Generate insights** and summaries
6. **Explore the API** at http://localhost:8000/docs

## Support

If you encounter any issues:
1. Check the troubleshooting section above
2. Verify all prerequisites are installed
3. Ensure ports 3000 and 8000 are available
4. Check the console/terminal for error messages
