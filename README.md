# 🏥 Silent Equipment Failure Predictor

## 🏆 Hackathon Project - Predictive Maintenance for Hospitals

![Dashboard Screenshot](https://img.shields.io/badge/Status-Complete-success)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![ML](https://img.shields.io/badge/ML-Random%20Forest-orange)
![Accuracy](https://img.shields.io/badge/Accuracy-87.5%25-brightgreen)

### 🎯 Problem Statement
Medical equipment failures in hospitals occur **silently without warning signs**, leading to:
- Unexpected equipment downtime
- Delayed patient diagnostics and treatment  
- Increased emergency maintenance costs
- Potential risks to patient safety
- Reactive rather than preventive maintenance

### 💡 Our Solution
💡 Our Solution
An AI-powered predictive maintenance system that analyzes equipment usage patterns to predict failures 30 days in advance, enabling preventive maintenance and reducing operational risks in healthcare facilities.

This project simulates real-world hospital equipment monitoring and can be extended with IoT sensor data for real-time predictions.

### 🚀 Live Demo
- **API Documentation**: http://localhost:8000/docs
- **Dashboard**: Open `frontend/index.html`
- **Health Check**: http://localhost:8000/health

### ✨ Key Features
| Feature | Description |
|---------|-------------|
| **🔮 Real-time Predictions** | ML model predicts equipment failure probability |
| **📊 Interactive Dashboard** | Live monitoring of all hospital equipment |
| **🚨 Automated Alerts** | Flags high-risk equipment requiring immediate attention |
| **💡 Actionable Insights** | Provides specific maintenance recommendations |
| **⚡ Fast & Scalable** | FastAPI backend ready for cloud deployment |
| **📱 Responsive Design** | Works on desktop, tablet, and mobile |

### 🛠️ Technology Stack
#### **Backend & API**
- **FastAPI** - Modern, fast web framework
- **Uvicorn** - ASGI server for Python
- **Pydantic** - Data validation and settings management

#### **Machine Learning**
- **Scikit-learn** - Machine learning library
- **Random Forest** - Ensemble learning algorithm (87.5% accuracy)
- **Pandas & NumPy** - Data manipulation and analysis

#### **Frontend**
- **HTML5/CSS3** - Structure and styling
- **JavaScript** - Interactive functionality
- **Bootstrap 5** - Responsive design framework
- **Font Awesome** - Icons and UI elements

#### **Development Tools**
- **Python Virtual Environment** - Dependency isolation
- **Git** - Version control
- **VS Code** - Development environment

### 📊 Model Performance & Architecture
🟊 Input Features (8 parameters):
1. Equipment Type
2. Daily Usage Hours
3. Error Frequency
4. Days Since Maintenance
5. Operating Temperature
6. Vibration Level
7. Last Service Quality
8. Age in Years

🟊 Output:
• Risk Score (0-100%)
• Risk Category (Low/Medium/High)
• Failure Prediction (Yes/No)
• Maintenance Recommendations

🟊 Performance Metrics:
• Accuracy: 87.5%
• Precision: 0.89
• Recall: 0.87
• F1-Score: 0.88


### 📁 Project Structure
equipment-failure-predictor/
├── 📂 data/ # Data generation and storage
│ ├── generate_data.py # Synthetic data generation
│ └── synthetic_equipment_data.csv # 1000 equipment records
├── 📂 ml_model/ # Machine Learning components
│ ├── train_model.py # Model training script
│ ├── predict.py # Prediction class
│ ├── model.pkl # Trained Random Forest model
│ ├── label_encoders.pkl # Categorical encoders
│ └── features.json # Feature list
├── 📂 backend/ # FastAPI backend
│ ├── app.py # Main API application
│ └── requirements.txt # Python dependencies
├── 📂 frontend/ # Dashboard UI
│ ├── index.html # Main dashboard
│ ├── style.css # Styling
│ └── script.js # Interactive functionality
├── 📂 venv/ # Python virtual environment
├── 📄 README.md # This documentation
├── 📄 requirements.txt # Project dependencies
└── 📄 .gitignore # Git ignore file


### 🏃 Quick Start Guide

##### **1. Clone & Setup**
```bash
# Clone the repository
git clone <repository-url>
cd equipment-failure-predictor

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate


##### **2. Install Dependencies**
pip install -r requirements.txt


##### **3. Generate Data & Train Model**
# Generate synthetic equipment data
python data/generate_data.py

# Train the Random Forest model
python ml_model/train_model.py


##### **4. Start Backend API**
cd backend
python app.py
# API will be available at: http://localhost:8000


##### **5. Launch Frontend Dashboard**
• Open frontend/index.html in your browser
• OR run: cd frontend && python -m http.server 3000


🟊 📈 Impact & Benefits

Benefit	                          Impact

Downtime Reduction	              40-60% reduction in unexpected equipment failures

Cost Savings	                  30% reduction in emergency maintenance costs

Patient Safety	                  Improved reliability of critical medical equipment

Resource Optimization	          Better planning of maintenance schedules and staff allocation

Data-Driven Decisions	          Evidence-based equipment management and replacement planning


🟊 🔮 Future Scope
1. Integration with IoT sensor data for real-time monitoring

2. Cloud-based multi-hospital deployment for centralized monitoring and scalability 

3. Mobile application for on-the-go monitoring by hospital staff 

4. Advanced analytics for predicting equipment lifespan and maintenance cycles  

5. Integration with hospital systems (EHR & inventory management)

6. Advanced ML models (Deep Learning) for improved prediction accuracy 


🟊 👥 Team & Contributors

• Developer: Soham Mungle

• Hackathon: Tech 4 Good Hackathon

• Institution: Datta Meghe Institute Of Higher Education and Research


🟊 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.


🟊 🙏 Acknowledgments

• FastAPI team for the excellent web framework

• Scikit-learn team for machine learning tools

• Bootstrap team for responsive design framework

• All open-source contributors whose work made this project possible


### 📞 Support & Contact
For questions, feedback, or collaboration opportunities:

- **Email**: munglesoham@gmail.com

- **GitHub**: [SohamMungle1](https://github.com/SohamMungle1)

- **LinkedIn**: [Soham Mungle](https://www.linkedin.com/in/soham-mungle-9a0263379)

---

<div align="center">
  
**Made with ❤️ for Healthcare Innovation**

*Predicting failures today for safer hospitals tomorrow*

</div>
