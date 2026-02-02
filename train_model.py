"""
Training script for Real Estate Price Prediction Model
This script trains the XGBoost model and saves all necessary artifacts for the API
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor
import joblib
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_and_prepare_data(filepath):
    """Load and prepare the data"""
    logger.info(f"Loading data from {filepath}")
    df = pd.read_excel(filepath)
    logger.info(f"Data loaded. Shape: {df.shape}")
    
    return df


def handle_missing_values(df):
    """Handle missing values in the dataset"""
    logger.info("Handling missing values...")
    
    # Drop rows with missing target variable
    df_processed = df.copy()
    df_processed.dropna(subset=['Price'], inplace=True)
    logger.info(f"Shape after dropping missing Price: {df_processed.shape}")
    
    # Impute numerical columns with median
    for col in ['Size', 'Bedrooms', 'Bathrooms', 'Year Built']:
        median_val = df_processed[col].median()
        df_processed[col] = df_processed[col].fillna(median_val)
        logger.info(f"Imputed {col} with median: {median_val}")
    
    # Impute categorical column with mode
    mode_condition = df_processed['Condition'].mode()[0]
    df_processed['Condition'] = df_processed['Condition'].fillna(mode_condition)
    logger.info(f"Imputed Condition with mode: {mode_condition}")
    
    return df_processed


def feature_engineering(df):
    """Create new features from existing ones"""
    logger.info("Performing feature engineering...")
    
    # Extract date features
    df['Year Sold'] = df['Date Sold'].dt.year
    df['Month Sold'] = df['Date Sold'].dt.month
    
    # One-hot encode categorical features
    categorical_cols_to_encode = ['Location', 'Condition', 'Type']
    df = pd.get_dummies(df, columns=categorical_cols_to_encode, drop_first=True)
    
    logger.info(f"Shape after feature engineering: {df.shape}")
    return df


def scale_features(df, feature_columns):
    """Scale numerical features"""
    logger.info("Scaling numerical features...")
    
    scaler = StandardScaler()
    numerical_cols = ['Size', 'Bedrooms', 'Bathrooms', 'Year Built', 'Year Sold', 'Month Sold']
    
    df[numerical_cols] = scaler.fit_transform(df[numerical_cols])
    
    return df, scaler


def train_model(X_train, y_train):
    """Train the XGBoost model with optimized parameters"""
    logger.info("Training XGBoost model...")
    
    model = XGBRegressor(
        n_estimators=100,
        max_depth=8,
        learning_rate=0.1,
        random_state=42,
        n_jobs=-1  # Use all available cores
    )
    
    model.fit(X_train, y_train)
    logger.info("Model training completed")
    
    return model


def evaluate_model(model, X_test, y_test):
    """Evaluate the model performance"""
    logger.info("Evaluating model...")
    
    y_pred = model.predict(X_test)
    
    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)
    
    logger.info(f"Model Performance:")
    logger.info(f"  MAE: ${mae:,.2f}")
    logger.info(f"  MSE: ${mse:,.2f}")
    logger.info(f"  RMSE: ${rmse:,.2f}")
    logger.info(f"  R² Score: {r2:.4f}")
    
    return {
        'MAE': mae,
        'MSE': mse,
        'RMSE': rmse,
        'R2': r2
    }


def save_model_artifacts(model, scaler, feature_columns, metrics):
    """Save model and preprocessing artifacts"""
    logger.info("Saving model artifacts...")
    
    # Save model
    joblib.dump(model, 'xgboost_model.pkl')
    logger.info("Model saved to xgboost_model.pkl")
    
    # Save scaler
    joblib.dump(scaler, 'scaler.pkl')
    logger.info("Scaler saved to scaler.pkl")
    
    # Save feature columns
    joblib.dump(feature_columns, 'feature_columns.pkl')
    logger.info("Feature columns saved to feature_columns.pkl")
    
    # Save metrics
    joblib.dump(metrics, 'model_metrics.pkl')
    logger.info("Metrics saved to model_metrics.pkl")


def main():
    """Main training pipeline"""
    logger.info("=" * 80)
    logger.info("Starting Real Estate Price Prediction Model Training")
    logger.info("=" * 80)
    
    # Load data
    df = load_and_prepare_data('Case Study 1 Data.xlsx')
    
    # Handle missing values
    df = handle_missing_values(df)
    
    # Feature engineering
    df = feature_engineering(df)
    
    # Prepare features and target
    X = df.drop(columns=['Property ID', 'Date Sold', 'Price'])
    y = df['Price']
    
    feature_columns = X.columns.tolist()
    logger.info(f"Number of features: {len(feature_columns)}")
    
    # Scale features
    X, scaler = scale_features(X, feature_columns)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    logger.info(f"Training set size: {X_train.shape[0]}")
    logger.info(f"Test set size: {X_test.shape[0]}")
    
    # Train model
    model = train_model(X_train, y_train)
    
    # Evaluate model
    metrics = evaluate_model(model, X_test, y_test)
    
    # Save artifacts
    save_model_artifacts(model, scaler, feature_columns, metrics)
    
    logger.info("=" * 80)
    logger.info("Training completed successfully!")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()
