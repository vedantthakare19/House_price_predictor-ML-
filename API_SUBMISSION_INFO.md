# API Submission Information

## 🌐 Live API URL
**Base URL:** `https://house-price-predictor-ml-y2a7.onrender.com`

## 📋 Available Endpoints

### 1. Root/Info Endpoint
- **URL:** `https://house-price-predictor-ml-y2a7.onrender.com/`
- **Method:** GET
- **Description:** Returns API information and available endpoints

### 2. Health Check
- **URL:** `https://house-price-predictor-ml-y2a7.onrender.com/health`
- **Method:** GET
- **Description:** Check if the API is running and model is loaded

### 3. Model Information
- **URL:** `https://house-price-predictor-ml-y2a7.onrender.com/model_info`
- **Method:** GET
- **Description:** Get details about the trained model

### 4. Single Prediction
- **URL:** `https://house-price-predictor-ml-y2a7.onrender.com/predict`
- **Method:** POST
- **Description:** Predict price for a single property

**Example Request:**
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

### 5. Batch Prediction
- **URL:** `https://house-price-predictor-ml-y2a7.onrender.com/batch_predict`
- **Method:** POST
- **Description:** Predict prices for multiple properties

### 6. Interactive API Documentation
- **Swagger UI:** `https://house-price-predictor-ml-y2a7.onrender.com/docs`
- **ReDoc:** `https://house-price-predictor-ml-y2a7.onrender.com/redoc`

## 🧪 Quick Test Commands

### Test Health Check
```bash
curl https://house-price-predictor-ml-y2a7.onrender.com/health
```

### Test Single Prediction
```bash
curl -X POST https://house-price-predictor-ml-y2a7.onrender.com/predict \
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

## 📊 Model Performance Metrics

- **R² Score:** 0.9832
- **MAE:** $19,488.06
- **RMSE:** $29,797.61

## ✅ Valid Input Values

### Location
- CityA, CityB, CityC, CityD, CityE

### Condition
- Excellent, Good, New, Poor

### Type
- Single Family, Condo, Townhouse

### Constraints
- **Size:** > 0 square feet
- **Bedrooms:** 1-5
- **Bathrooms:** 1-3
- **Year Built:** 1900-2024
- **Date Sold:** YYYY-MM-DD format (optional, defaults to today)

## 🔗 Submission Links

**For your case study submission, provide:**
1. **Main Interface (Web UI):** `https://house-price-predictor-ml-y2a7.onrender.com/` - Interactive web interface to make predictions
2. **API Base URL:** `https://house-price-predictor-ml-y2a7.onrender.com`
3. **API Documentation:** `https://house-price-predictor-ml-y2a7.onrender.com/docs` - Interactive Swagger UI
4. **Health Check:** `https://house-price-predictor-ml-y2a7.onrender.com/health`

## 📝 Notes

- The API may take 30-60 seconds to respond on the first request (cold start on free tier)
- After 15 minutes of inactivity, the service spins down and will wake up on the next request
- All endpoints are publicly accessible (no authentication required)
- The model is automatically trained during deployment using the provided dataset

