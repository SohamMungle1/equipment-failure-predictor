# data/generate_data.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)

# Generate 1000 equipment records
n_samples = 1000

data = {
    'equipment_id': [f'EQ{str(i).zfill(4)}' for i in range(1, n_samples+1)],
    'equipment_type': np.random.choice(['ECG', 'Ventilator', 'Autoclave', 'Analyzer', 'Microscope'], n_samples),
    'daily_usage_hours': np.random.uniform(2, 24, n_samples).round(2),
    'error_frequency': np.random.randint(0, 10, n_samples),
    'days_since_maintenance': np.random.randint(1, 365, n_samples),
    'operating_temperature': np.random.uniform(20, 45, n_samples).round(2),
    'vibration_level': np.random.uniform(0, 10, n_samples).round(3),
    'last_service_quality': np.random.choice(['Excellent', 'Good', 'Average', 'Poor'], n_samples),
    'age_years': np.random.randint(0, 15, n_samples)
}

# Create failure status based on conditions (simulating real patterns)
df = pd.DataFrame(data)

# Simulate failure probability
failure_prob = (
    (df['daily_usage_hours'] > 18) * 0.3 +
    (df['error_frequency'] > 5) * 0.4 +
    (df['days_since_maintenance'] > 180) * 0.3 +
    (df['operating_temperature'] > 40) * 0.2 +
    (df['vibration_level'] > 7) * 0.25 +
    (df['last_service_quality'] == 'Poor') * 0.35 +
    (df['age_years'] > 10) * 0.3
)

# Add some noise
failure_prob += np.random.normal(0, 0.1, n_samples)
failure_prob = np.clip(failure_prob, 0, 1)

# Create binary failure label (1 = failure expected in next 30 days)
df['failure_in_next_30_days'] = (failure_prob > 0.6).astype(int)

# Add risk score (0-100)
df['risk_score'] = (failure_prob * 100).round(2)

# Save to CSV
df.to_csv('synthetic_equipment_data.csv', index=False)
print(f"Generated {len(df)} records")
print(f"Failures predicted: {df['failure_in_next_30_days'].sum()}")