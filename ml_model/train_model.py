# ml_model/train_model.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder
import pickle
import json

print("=== Loading Data ===")
df = pd.read_csv('../data/synthetic_equipment_data.csv')
print(f"Data shape: {df.shape}")
print(f"Columns: {list(df.columns)}")

# Encode categorical columns
label_encoders = {}
categorical_cols = ['equipment_type', 'last_service_quality']

for col in categorical_cols:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    label_encoders[col] = le
    print(f"Encoded: {col} -> {list(le.classes_)}")

# Features and target
features = [
    'equipment_type', 'daily_usage_hours', 'error_frequency',
    'days_since_maintenance', 'operating_temperature',
    'vibration_level', 'last_service_quality', 'age_years'
]

X = df[features]
y = df['failure_in_next_30_days']

print(f"\n=== Data Split ===")
print(f"Total samples: {len(df)}")
print(f"Features: {features}")
print(f"Target distribution: {y.value_counts().to_dict()}")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"Training samples: {X_train.shape[0]}")
print(f"Testing samples: {X_test.shape[0]}")

# Train Random Forest
print("\n=== Training Model ===")
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    random_state=42,
    class_weight='balanced'
)
model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

# Evaluation
print("\n=== Model Performance ===")
print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
print(f"\nClassification Report:")
print(classification_report(y_test, y_pred))

# Feature importance
feature_importance = pd.DataFrame({
    'feature': features,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)

print("\n=== Feature Importance ===")
print(feature_importance.to_string(index=False))

# Save model and encoders
with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)

with open('label_encoders.pkl', 'wb') as f:
    pickle.dump(label_encoders, f)

# Save feature names
with open('features.json', 'w') as f:
    json.dump(features, f)

print("\n✅ Model saved as 'model.pkl'")
print("✅ Encoders saved as 'label_encoders.pkl'")
print("✅ Features saved as 'features.json'")
print("\n✅ Training complete!")