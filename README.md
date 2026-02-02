# Real Estate Price Prediction API

A production-ready FastAPI application for predicting house prices using machine learning. Built with XGBoost and designed for multi-core processing.

## 📋 Overview

This API predicts real estate property prices based on features like location, size, bedrooms, bathrooms, year built, condition, and property type. The model achieves:

- **R² Score**: 0.9818
- **MAE**: $20,678.37
- **RMSE**: $30,972.34

## 🚀 Features

- **Single Prediction**: Predict price for one property
- **Batch Prediction**: Predict prices for multiple properties at once
- **Multi-core Processing**: Utilizes all available CPU cores for optimal performance
- **Input Validation**: Comprehensive validation of all input parameters
- **Confidence Intervals**: Provides 95% confidence intervals for predictions
- **RESTful API**: Standard HTTP endpoints with JSON request/response
- **Docker Support**: Easy deployment with Docker
- **API Documentation**: Auto-generated interactive API docs (Swagger/OpenAPI)

## 📦 Installation

### Option 1: Local Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd real-estate-price-prediction
```

2. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Train the model** (if model artifacts are not included):
```bash
python train_model.py
```

This will create:
- `xgboost_model.pkl` - Trained XGBoost model
- `scaler.pkl` - StandardScaler for feature normalization
- `feature_columns.pkl` - List of feature columns
- `model_metrics.pkl` - Model performance metrics

5. **Run the API**:
```bash
# Development mode (single worker)
uvicorn app:app --reload --host 0.0.0.0 --port 8000

# Production mode (4 workers for multi-core processing)
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

### Option 2: Docker Deployment

1. **Build the Docker image**:
```bash
docker build -t real-estate-api .
```

2. **Run the container**:
```bash
docker run -p 8000:8000 real-estate-api
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once the API is running, visit:
- **Interactive API Docs (Swagger)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc

## 🔧 API Endpoints

### 1. Health Check
```bash
GET /health
```

**Response**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2024-02-01T10:30:00"
}
```

### 2. Model Information
```bash
GET /model_info
```

**Response**:
```json
{
  "model_type": "XGBoost Regressor",
  "features": ["Size", "Bedrooms", ...],
  "number_of_features": 14,
  "performance_metrics": {
    "R2_Score": 0.9818,
    "MAE": 20678.37,
    "RMSE": 30972.34
  }
}
```

### 3. Single Prediction
```bash
POST /predict
```

**Request Body**:
```json
{
  "Location": "CityA",
  "Size": 2400.0,
  "Bedrooms": 3.0,
  "Bathrooms": 2.0,
  "Year_Built": 2010,
  "Condition": "Good",
  "Type": "Single Family",
  "Date_Sold": "2024-01-15"
}
```

**Response**:
```json
{
  "predicted_price": 450000.00,
  "confidence_interval_lower": 389027.66,
  "confidence_interval_upper": 510972.34,
  "input_features": {...}
}
```

### 4. Batch Prediction
```bash
POST /batch_predict
```

**Request Body**:
```json
{
  "properties": [
    {
      "Location": "CityA",
      "Size": 2400.0,
      "Bedrooms": 3.0,
      "Bathrooms": 2.0,
      "Year_Built": 2010,
      "Condition": "Good",
      "Type": "Single Family",
      "Date_Sold": "2024-01-15"
    },
    {
      "Location": "CityC",
      "Size": 3200.0,
      "Bedrooms": 4.0,
      "Bathrooms": 3.0,
      "Year_Built": 2015,
      "Condition": "Excellent",
      "Type": "Single Family",
      "Date_Sold": "2024-02-20"
    }
  ]
}
```

**Response**:
```json
{
  "predictions": [
    {
      "predicted_price": 450000.00,
      "confidence_interval_lower": 389027.66,
      "confidence_interval_upper": 510972.34,
      "input_features": {...}
    },
    {
      "predicted_price": 580000.00,
      "confidence_interval_lower": 519027.66,
      "confidence_interval_upper": 640972.34,
      "input_features": {...}
    }
  ],
  "total_properties": 2
}
```

## 🧪 Testing

Run the test client to verify all endpoints:

```bash
python test_api.py
```

This will test:
- Health check endpoint
- Model info endpoint
- Single prediction
- Batch prediction
- Error handling

## 📊 Valid Input Values

### Location
- CityA, CityB, CityC, CityD, CityE

### Condition
- Excellent, Good, New, Poor

### Type
- Single Family, Condo, Townhouse

### Constraints
- **Size**: > 0 square feet
- **Bedrooms**: 1-5
- **Bathrooms**: 1-3
- **Year Built**: 1900-2024
- **Date Sold**: YYYY-MM-DD format (optional, defaults to today)

## ⚡ Multi-Core Processing

The API is configured to use multiple workers for handling concurrent requests:

```bash
# Adjust the number of workers based on your CPU cores
uvicorn app:app --workers 4
```

For Docker deployment, the number of workers is set in the `Dockerfile`. Modify the `CMD` line to adjust:

```dockerfile
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

**Recommended workers**: `2 × CPU cores + 1`

## 🔍 Example Usage with cURL

**Single Prediction**:
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "Location": "CityA",
    "Size": 2400.0,
    "Bedrooms": 3.0,
    "Bathrooms": 2.0,
    "Year_Built": 2010,
    "Condition": "Good",
    "Type": "Single Family",
    "Date_Sold": "2024-01-15"
  }'
```

**Batch Prediction**:
```bash
curl -X POST "http://localhost:8000/batch_predict" \
  -H "Content-Type: application/json" \
  -d '{
    "properties": [
      {
        "Location": "CityA",
        "Size": 2400.0,
        "Bedrooms": 3.0,
        "Bathrooms": 2.0,
        "Year_Built": 2010,
        "Condition": "Good",
        "Type": "Single Family"
      }
    ]
  }'
```

## 🐍 Example Usage with Python

```python
import requests

# API endpoint
url = "http://localhost:8000/predict"

# Property data
property_data = {
    "Location": "CityA",
    "Size": 2400.0,
    "Bedrooms": 3.0,
    "Bathrooms": 2.0,
    "Year_Built": 2010,
    "Condition": "Good",
    "Type": "Single Family",
    "Date_Sold": "2024-01-15"
}

# Make prediction
response = requests.post(url, json=property_data)
result = response.json()

print(f"Predicted Price: ${result['predicted_price']:,.2f}")
print(f"Confidence Interval: ${result['confidence_interval_lower']:,.2f} - ${result['confidence_interval_upper']:,.2f}")
```

## 📁 Project Structure

```
.
├── app.py                    # FastAPI application
├── train_model.py            # Model training script
├── test_api.py               # API test client
├── requirements.txt          # Python dependencies
├── Dockerfile               # Docker configuration
├── README.md                # This file
├── xgboost_model.pkl        # Trained model (generated)
├── scaler.pkl               # Feature scaler (generated)
├── feature_columns.pkl      # Feature list (generated)
└── model_metrics.pkl        # Model metrics (generated)
```

## 🔐 Security Considerations

For production deployment:

1. **Add authentication**: Implement API key or JWT authentication
2. **Rate limiting**: Add rate limiting to prevent abuse
3. **HTTPS**: Always use HTTPS in production
4. **Input sanitization**: Already implemented via Pydantic validation
5. **Monitoring**: Add logging and monitoring (e.g., Prometheus, Grafana)

## 📈 Performance Optimization

- **Caching**: Consider adding Redis for caching frequent predictions
- **Load balancing**: Use nginx or similar for load balancing
- **Database**: Add PostgreSQL for storing prediction history
- **Async processing**: For very large batches, consider using Celery

## 🐛 Troubleshooting

**Model not loading**:
- Ensure model artifacts exist: `xgboost_model.pkl`, `scaler.pkl`, `feature_columns.pkl`
- Run `python train_model.py` to generate them

**Port already in use**:
- Change the port: `uvicorn app:app --port 8001`

**Memory issues with batch predictions**:
- Reduce batch size or increase available RAM
- Process in smaller chunks

## 📝 License

This project is licensed under the MIT License.

## 👥 Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Built with**: Python 3.11, FastAPI, XGBoost, scikit-learn
