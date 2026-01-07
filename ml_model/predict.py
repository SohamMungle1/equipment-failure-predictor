# ml_model/predict.py
import pickle
import json
import pandas as pd
import numpy as np

class EquipmentFailurePredictor:
    def __init__(self, model_path='model.pkl', encoders_path='label_encoders.pkl'):
        print("Loading model and encoders...")
        
        # Get the directory where predict.py is located
        import os
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Construct full paths
        model_path = os.path.join(current_dir, 'model.pkl')
        encoders_path = os.path.join(current_dir, 'label_encoders.pkl')
        features_path = os.path.join(current_dir, 'features.json')
        
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)
        
        with open(encoders_path, 'rb') as f:
            self.label_encoders = pickle.load(f)
        
        with open(features_path, 'r') as f:
            self.features = json.load(f)
        
        print(f"Model loaded with {len(self.features)} features")
        
    
    def preprocess(self, input_data):
        """Preprocess input data"""
        df = pd.DataFrame([input_data])
        
        # Encode categorical variables
        for col, le in self.label_encoders.items():
            if col in df.columns:
                # Handle unseen labels
                if df[col].iloc[0] in le.classes_:
                    df[col] = le.transform([df[col].iloc[0]])[0]
                else:
                    df[col] = le.transform([le.classes_[0]])[0]
        
        # Ensure all features are present
        for feature in self.features:
            if feature not in df.columns:
                df[feature] = 0
        
        return df[self.features]
    
    def predict(self, equipment_data):
        """Make prediction"""
        # Preprocess
        processed_data = self.preprocess(equipment_data)
        
        # Predict
        prediction = self.model.predict(processed_data)[0]
        probability = self.model.predict_proba(processed_data)[0][1]
        risk_score = probability * 100
        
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

# Example usage
if __name__ == "__main__":
    print("\n" + "="*50)
    print("EQUIPMENT FAILURE PREDICTOR - DEMO")
    print("="*50)
    
    predictor = EquipmentFailurePredictor()
    
    # Test prediction 1 - High risk equipment
    print("\n📋 Test 1 - High Risk Equipment:")
    test_data_1 = {
        'equipment_type': 'Ventilator',
        'daily_usage_hours': 20.5,
        'error_frequency': 8,
        'days_since_maintenance': 250,
        'operating_temperature': 42.3,
        'vibration_level': 8.5,
        'last_service_quality': 'Poor',
        'age_years': 7
    }
    
    result_1 = predictor.predict(test_data_1)
    print(f"\nEquipment: Ventilator")
    print(f"Risk Score: {result_1['risk_score']}%")
    print(f"Risk Category: {result_1['risk_category']}")
    print(f"Failure Predicted: {result_1['failure_prediction']}")
    print("\nRecommendations:")
    for rec in result_1['recommendations']:
        print(f"  • {rec}")
    
    # Test prediction 2 - Low risk equipment
    print("\n" + "-"*50)
    print("📋 Test 2 - Low Risk Equipment:")
    test_data_2 = {
        'equipment_type': 'ECG',
        'daily_usage_hours': 8.0,
        'error_frequency': 1,
        'days_since_maintenance': 60,
        'operating_temperature': 25.0,
        'vibration_level': 2.1,
        'last_service_quality': 'Excellent',
        'age_years': 3
    }
    
    result_2 = predictor.predict(test_data_2)
    print(f"\nEquipment: ECG Machine")
    print(f"Risk Score: {result_2['risk_score']}%")
    print(f"Risk Category: {result_2['risk_category']}")
    print(f"Failure Predicted: {result_2['failure_prediction']}")
    print("\nRecommendations:")
    for rec in result_2['recommendations']:
        print(f"  • {rec}")
    
    print("\n" + "="*50)
    print("✅ Demo completed successfully!")
    print("="*50)