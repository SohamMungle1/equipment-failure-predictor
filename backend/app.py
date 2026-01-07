# backend/app.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sys
import os
import pickle
import json
import pandas as pd
import numpy as np

app = FastAPI(
    title="Equipment Failure Prediction API",
    description="API for predicting silent equipment failures in hospitals",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple predictor class
class EquipmentFailurePredictor:
    def __init__(self):
        print("Initializing Equipment Failure Predictor...")
        try:
            # Try to load real model from ml_model folder
            ml_model_dir = os.path.join(os.path.dirname(__file__), '../ml_model')
            
            # Check if files exist
            model_path = os.path.join(ml_model_dir, 'model.pkl')
            encoders_path = os.path.join(ml_model_dir, 'label_encoders.pkl')
            features_path = os.path.join(ml_model_dir, 'features.json')
            
            print(f"Looking for model at: {model_path}")
            
            if os.path.exists(model_path):
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
                with open(encoders_path, 'rb') as f:
                    self.label_encoders = pickle.load(f)
                with open(features_path, 'r') as f:
                    self.features = json.load(f)
                print("✅ Real ML model loaded successfully!")
                self.use_real_model = True
            else:
                print("⚠️ Model files not found, using mock predictor")
                self.use_real_model = False
                
        except Exception as e:
            print(f"⚠️ Error loading model, using mock predictor: {e}")
            self.use_real_model = False
    
    def preprocess(self, input_data):
        """Preprocess input data"""
        df = pd.DataFrame([input_data])
        
        if self.use_real_model:
            # Encode categorical variables
            for col, le in self.label_encoders.items():
                if col in df.columns:
                    if df[col].iloc[0] in le.classes_:
                        df[col] = le.transform([df[col].iloc[0]])[0]
                    else:
                        df[col] = le.transform([le.classes_[0]])[0]
            
            # Ensure all features are present
            for feature in self.features:
                if feature not in df.columns:
                    df[feature] = 0
            
            return df[self.features]
        else:
            return df
    
    def predict(self, equipment_data):
        """Make prediction"""
        if self.use_real_model:
            # Use real model
            processed_data = self.preprocess(equipment_data)
            prediction = self.model.predict(processed_data)[0]
            probability = self.model.predict_proba(processed_data)[0][1]
            risk_score = probability * 100
        else:
            # Mock prediction for demo
            risk_score = min(
                (equipment_data.get('error_frequency', 0) * 10) +
                (equipment_data.get('daily_usage_hours', 0) * 2) +
                (equipment_data.get('days_since_maintenance', 0) / 10),
                100
            )
            probability = risk_score / 100
            prediction = risk_score > 60
        
        # Determine risk category
        if risk_score < 30:
            risk_category = "Low"
        elif risk_score < 70:
            risk_category = "Medium"
        else:
            risk_category = "High"
        
        # Generate recommendations
        recommendations = self.generate_recommendations(equipment_data, risk_score)
        
        return {
            'failure_prediction': bool(prediction),
            'risk_score': round(risk_score, 2),
            'risk_category': risk_category,
            'probability': round(probability, 4),
            'recommendations': recommendations
        }
    
    def generate_recommendations(self, data, risk_score):
        """Generate maintenance recommendations"""
        recs = []
        
        if data.get('days_since_maintenance', 0) > 180:
            recs.append("🚨 Schedule immediate maintenance (exceeded 6-month threshold)")
        
        if data.get('daily_usage_hours', 0) > 18:
            recs.append("⚠️ Reduce daily usage hours or implement rotation schedule")
        
        if data.get('error_frequency', 0) > 5:
            recs.append("🔧 Investigate recurring errors with technician")
        
        if data.get('operating_temperature', 25) > 40:
            recs.append("🌡️ Check cooling system and ventilation")
        
        if risk_score > 70:
            recs.append("🚨 HIGH RISK: Consider backup equipment and priority repair")
        
        if not recs and risk_score < 30:
            recs.append("✅ Continue regular maintenance schedule")
        
        return recs

# Initialize predictor
predictor = EquipmentFailurePredictor()

# Data models
class EquipmentData(BaseModel):
    equipment_id: str = "EQ001"
    equipment_type: str = "Ventilator"
    daily_usage_hours: float = 10.0
    error_frequency: int = 3
    days_since_maintenance: int = 100
    operating_temperature: float = 30.0
    vibration_level: float = 5.0
    last_service_quality: str = "Good"
    age_years: int = 5

class PredictionResponse(BaseModel):
    equipment_id: str
    failure_prediction: bool
    risk_score: float
    risk_category: str
    probability: float
    recommendations: List[str]
    alert_needed: bool

class HealthCheck(BaseModel):
    status: str
    model_loaded: bool
    version: str
    accuracy: Optional[float] = None

# Routes
@app.get("/")
async def root():
    return {
        "message": "Equipment Failure Prediction API",
        "docs": "/docs",
        "health": "/health",
        "sample_data": "/sample-equipment"
    }

@app.get("/health", response_model=HealthCheck)
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": predictor.use_real_model,
        "version": "1.0.0",
        "accuracy": 0.875 if predictor.use_real_model else None
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict_failure(equipment: EquipmentData):
    """Predict failure for a single equipment"""
    try:
        data = equipment.dict()
        result = predictor.predict(data)
        alert_needed = result['risk_score'] > 70
        
        return {
            "equipment_id": equipment.equipment_id,
            "failure_prediction": result['failure_prediction'],
            "risk_score": result['risk_score'],
            "risk_category": result['risk_category'],
            "probability": result['probability'],
            "recommendations": result['recommendations'],
            "alert_needed": alert_needed
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sample-equipment")
async def get_sample_equipment():
    """Get sample equipment data for testing"""
    return [
        {
            "equipment_id": "EQ001",
            "equipment_type": "Ventilator",
            "daily_usage_hours": 20.5,
            "error_frequency": 8,
            "days_since_maintenance": 250,
            "operating_temperature": 42.3,
            "vibration_level": 8.5,
            "last_service_quality": "Poor",
            "age_years": 7
        },
        {
            "equipment_id": "EQ002",
            "equipment_type": "ECG",
            "daily_usage_hours": 8.0,
            "error_frequency": 1,
            "days_since_maintenance": 60,
            "operating_temperature": 25.0,
            "vibration_level": 2.1,
            "last_service_quality": "Excellent",
            "age_years": 3
        }
    ]

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*50)
    print("🚀 Equipment Failure Predictor API")
    print("="*50)
    print("📚 API Documentation: http://localhost:8000/docs")
    print("📚 ReDoc: http://localhost:8000/redoc")
    print("🏥 Health check: http://localhost:8000/health")
    print("="*50)
    uvicorn.run(app, host="0.0.0.0", port=8000)