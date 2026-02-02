"""
Test client for the Real Estate Price Prediction API
This script demonstrates how to use the API for both single and batch predictions
"""

import requests
import json
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:8000"


def test_health_check():
    """Test the health check endpoint"""
    print("\n" + "="*80)
    print("Testing Health Check Endpoint")
    print("="*80)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    

def test_model_info():
    """Test the model info endpoint"""
    print("\n" + "="*80)
    print("Testing Model Info Endpoint")
    print("="*80)
    
    response = requests.get(f"{BASE_URL}/model_info")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_single_prediction():
    """Test single property prediction"""
    print("\n" + "="*80)
    print("Testing Single Prediction Endpoint")
    print("="*80)
    
    # Example property data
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
    
    print(f"Input Data: {json.dumps(property_data, indent=2)}")
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=property_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"\nStatus Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Predicted Price: ${result['predicted_price']:,.2f}")
        print(f"Confidence Interval: ${result['confidence_interval_lower']:,.2f} - ${result['confidence_interval_upper']:,.2f}")
    else:
        print(f"Error: {response.text}")


def test_batch_prediction():
    """Test batch property prediction"""
    print("\n" + "="*80)
    print("Testing Batch Prediction Endpoint")
    print("="*80)
    
    # Example batch of properties
    batch_data = {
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
            },
            {
                "Location": "CityB",
                "Size": 1800.0,
                "Bedrooms": 2.0,
                "Bathrooms": 2.0,
                "Year_Built": 2005,
                "Condition": "Good",
                "Type": "Condo",
                "Date_Sold": "2024-03-10"
            }
        ]
    }
    
    print(f"Number of properties: {len(batch_data['properties'])}")
    
    response = requests.post(
        f"{BASE_URL}/batch_predict",
        json=batch_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"\nStatus Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"\nTotal Properties Processed: {result['total_properties']}")
        print("\nPredictions:")
        for i, pred in enumerate(result['predictions'], 1):
            print(f"\n  Property {i}:")
            print(f"    Predicted Price: ${pred['predicted_price']:,.2f}")
            print(f"    Confidence Interval: ${pred['confidence_interval_lower']:,.2f} - ${pred['confidence_interval_upper']:,.2f}")
    else:
        print(f"Error: {response.text}")


def test_error_handling():
    """Test API error handling with invalid data"""
    print("\n" + "="*80)
    print("Testing Error Handling")
    print("="*80)
    
    # Invalid location
    invalid_data = {
        "Location": "InvalidCity",
        "Size": 2400.0,
        "Bedrooms": 3.0,
        "Bathrooms": 2.0,
        "Year_Built": 2010,
        "Condition": "Good",
        "Type": "Single Family"
    }
    
    print(f"Sending invalid location: {invalid_data['Location']}")
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=invalid_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("Real Estate Price Prediction API - Test Client")
    print("="*80)
    
    try:
        # Test health check
        test_health_check()
        
        # Test model info
        test_model_info()
        
        # Test single prediction
        test_single_prediction()
        
        # Test batch prediction
        test_batch_prediction()
        
        # Test error handling
        test_error_handling()
        
        print("\n" + "="*80)
        print("All tests completed!")
        print("="*80 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to the API server.")
        print("Make sure the API is running at", BASE_URL)
        print("Start it with: uvicorn app:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    main()
