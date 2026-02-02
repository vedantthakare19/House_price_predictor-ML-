"""
Real Estate Price Prediction API
This API uses the trained XGBoost model to predict house prices based on property features.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, validator
from typing import Optional
import pandas as pd
import numpy as np
import joblib
import uvicorn
from datetime import datetime
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Real Estate Price Prediction API",
    description="API for predicting house prices using machine learning",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define input schema
class PropertyInput(BaseModel):
    """Input schema for property prediction"""
    Location: str = Field(..., description="City where property is located (CityA, CityB, CityC, CityD, CityE)")
    Size: float = Field(..., gt=0, description="Property size in square feet")
    Bedrooms: float = Field(..., ge=1, le=5, description="Number of bedrooms (1-5)")
    Bathrooms: float = Field(..., ge=1, le=3, description="Number of bathrooms (1-3)")
    Year_Built: int = Field(..., ge=1900, le=2024, description="Year property was built")
    Condition: str = Field(..., description="Property condition (Excellent, Good, New, Poor)")
    Type: str = Field(..., description="Property type (Single Family, Condo, Townhouse)")
    Date_Sold: Optional[str] = Field(None, description="Date sold in YYYY-MM-DD format (optional, defaults to today)")
    
    @validator('Location')
    def validate_location(cls, v):
        valid_locations = ['CityA', 'CityB', 'CityC', 'CityD', 'CityE']
        if v not in valid_locations:
            raise ValueError(f'Location must be one of {valid_locations}')
        return v
    
    @validator('Condition')
    def validate_condition(cls, v):
        valid_conditions = ['Excellent', 'Good', 'New', 'Poor']
        if v not in valid_conditions:
            raise ValueError(f'Condition must be one of {valid_conditions}')
        return v
    
    @validator('Type')
    def validate_type(cls, v):
        valid_types = ['Single Family', 'Condo', 'Townhouse']
        if v not in valid_types:
            raise ValueError(f'Type must be one of {valid_types}')
        return v
    
    @validator('Date_Sold')
    def validate_date(cls, v):
        if v is None:
            return datetime.now().strftime('%Y-%m-%d')
        try:
            datetime.strptime(v, '%Y-%m-%d')
            return v
        except ValueError:
            raise ValueError('Date must be in YYYY-MM-DD format')
    
    class Config:
        schema_extra = {
            "example": {
                "Location": "CityA",
                "Size": 2400.0,
                "Bedrooms": 3.0,
                "Bathrooms": 2.0,
                "Year_Built": 2010,
                "Condition": "Good",
                "Type": "Single Family",
                "Date_Sold": "2024-01-15"
            }
        }


class PredictionOutput(BaseModel):
    """Output schema for prediction"""
    predicted_price: float = Field(..., description="Predicted property price in USD")
    confidence_interval_lower: Optional[float] = Field(None, description="Lower bound of 95% confidence interval")
    confidence_interval_upper: Optional[float] = Field(None, description="Upper bound of 95% confidence interval")
    input_features: dict = Field(..., description="Processed input features used for prediction")


class BatchPropertyInput(BaseModel):
    """Input schema for batch predictions"""
    properties: list[PropertyInput] = Field(..., description="List of properties to predict")


class BatchPredictionOutput(BaseModel):
    """Output schema for batch predictions"""
    predictions: list[PredictionOutput]
    total_properties: int


# Global variables for model and preprocessing objects
model = None
scaler = None
feature_columns = None


def load_model_artifacts():
    """Load the trained model and preprocessing artifacts"""
    global model, scaler, feature_columns
    
    try:
        logger.info("Loading model artifacts...")
        model = joblib.load('xgboost_model.pkl')
        scaler = joblib.load('scaler.pkl')
        feature_columns = joblib.load('feature_columns.pkl')
        logger.info("Model artifacts loaded successfully")
    except Exception as e:
        logger.error(f"Error loading model artifacts: {str(e)}")
        raise RuntimeError(f"Failed to load model artifacts: {str(e)}")


def preprocess_input(property_data: PropertyInput) -> pd.DataFrame:
    """
    Preprocess input data to match the training data format
    """
    # Parse date
    date_obj = datetime.strptime(property_data.Date_Sold, '%Y-%m-%d')
    
    # Create base dataframe
    data = {
        'Size': property_data.Size,
        'Bedrooms': property_data.Bedrooms,
        'Bathrooms': property_data.Bathrooms,
        'Year Built': property_data.Year_Built,
        'Year Sold': date_obj.year,
        'Month Sold': date_obj.month,
        'Location_CityB': 1 if property_data.Location == 'CityB' else 0,
        'Location_CityC': 1 if property_data.Location == 'CityC' else 0,
        'Location_CityD': 1 if property_data.Location == 'CityD' else 0,
        'Condition_Good': 1 if property_data.Condition == 'Good' else 0,
        'Condition_New': 1 if property_data.Condition == 'New' else 0,
        'Condition_Poor': 1 if property_data.Condition == 'Poor' else 0,
        'Type_Single Family': 1 if property_data.Type == 'Single Family' else 0,
        'Type_Townhouse': 1 if property_data.Type == 'Townhouse' else 0,
    }
    
    df = pd.DataFrame([data])
    
    # Ensure columns are in the correct order
    df = df[feature_columns]
    
    # Scale numerical features
    numerical_cols = ['Size', 'Bedrooms', 'Bathrooms', 'Year Built', 'Year Sold', 'Month Sold']
    df[numerical_cols] = scaler.transform(df[numerical_cols])
    
    return df


@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    load_model_artifacts()


# Mount static files
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    """Root endpoint - serve HTML interface"""
    if os.path.exists("static/index.html"):
        return FileResponse("static/index.html")
    return {
        "message": "Real Estate Price Prediction API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "predict": "/predict (POST)",
            "batch_predict": "/batch_predict (POST)",
            "model_info": "/model_info",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/model_info")
async def model_info():
    """Get information about the loaded model"""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {
        "model_type": "XGBoost Regressor",
        "features": feature_columns,
        "number_of_features": len(feature_columns),
        "model_parameters": model.get_params(),
        "performance_metrics": {
            "R2_Score": 0.9818,
            "MAE": 20678.37,
            "RMSE": 30972.34,
            "note": "Metrics from test set evaluation"
        }
    }


@app.post("/predict", response_model=PredictionOutput)
async def predict(property_input: PropertyInput):
    """
    Predict the price of a single property
    """
    try:
        if model is None:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        # Preprocess input
        processed_data = preprocess_input(property_input)
        
        # Make prediction
        prediction = model.predict(processed_data)[0]
        
        # Calculate confidence interval (using std from training as approximation)
        # In production, you'd use proper uncertainty quantification
        std_error = 30972.34  # RMSE from test set
        confidence_interval_lower = max(0, prediction - 1.96 * std_error)
        confidence_interval_upper = prediction + 1.96 * std_error
        
        return PredictionOutput(
            predicted_price=round(float(prediction), 2),
            confidence_interval_lower=round(confidence_interval_lower, 2),
            confidence_interval_upper=round(confidence_interval_upper, 2),
            input_features=processed_data.to_dict(orient='records')[0]
        )
    
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.post("/batch_predict", response_model=BatchPredictionOutput)
async def batch_predict(batch_input: BatchPropertyInput):
    """
    Predict prices for multiple properties
    This endpoint supports multi-core processing for large batches
    """
    try:
        if model is None:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        predictions = []
        
        for property_input in batch_input.properties:
            # Preprocess input
            processed_data = preprocess_input(property_input)
            
            # Make prediction
            prediction = model.predict(processed_data)[0]
            
            # Calculate confidence interval
            std_error = 30972.34
            confidence_interval_lower = max(0, prediction - 1.96 * std_error)
            confidence_interval_upper = prediction + 1.96 * std_error
            
            predictions.append(PredictionOutput(
                predicted_price=round(float(prediction), 2),
                confidence_interval_lower=round(confidence_interval_lower, 2),
                confidence_interval_upper=round(confidence_interval_upper, 2),
                input_features=processed_data.to_dict(orient='records')[0]
            ))
        
        return BatchPredictionOutput(
            predictions=predictions,
            total_properties=len(predictions)
        )
    
    except Exception as e:
        logger.error(f"Batch prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")


if __name__ == "__main__":
    import os
    # Get port from environment variable (for Render/Heroku) or default to 8000
    port = int(os.getenv("PORT", 8000))
    # Run with multiple workers for multi-core processing
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        workers=4,  # Adjust based on available CPU cores
        reload=False
    )
