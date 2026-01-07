// script.js
const API_URL = 'http://localhost:8000';
let equipmentList = [];

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    checkAPIStatus();
    setupEventListeners();
});

function setupEventListeners() {
    document.getElementById('prediction-form').addEventListener('submit', async function(e) {
        e.preventDefault();
        await predictEquipment();
    });
}

async function checkAPIStatus() {
    try {
        const response = await fetch(`${API_URL}/health`);
        if (response.ok) {
            document.getElementById('api-status').className = 'badge bg-success';
            document.getElementById('api-status').textContent = 'API: Connected';
            document.getElementById('api-url').textContent = API_URL;
            return true;
        }
    } catch (error) {
        document.getElementById('api-status').className = 'badge bg-danger';
        document.getElementById('api-status').textContent = 'API: Disconnected';
        console.warn('API not available, using mock data');
        return false;
    }
}

async function loadSampleData() {
    try {
        const response = await fetch(`${API_URL}/sample-equipment`);
        if (response.ok) {
            const sampleData = await response.json();
            equipmentList = [];
            
            // Predict for each sample equipment
            for (const eq of sampleData) {
                try {
                    const prediction = await predictSingleEquipment(eq);
                    equipmentList.push({...eq, ...prediction});
                } catch (error) {
                    console.error('Prediction failed for:', eq.equipment_id, error);
                    // Add with mock data
                    equipmentList.push({
                        ...eq,
                        failure_prediction: eq.error_frequency > 5,
                        risk_score: Math.min(eq.error_frequency * 12, 100),
                        risk_category: eq.error_frequency > 5 ? 'High' : 'Low',
                        probability: eq.error_frequency > 5 ? 0.85 : 0.15,
                        recommendations: ['Sample recommendation'],
                        alert_needed: eq.error_frequency > 5
                    });
                }
            }
            
            updateDashboard();
            updateEquipmentTable();
            updateAlerts();
            showToast('Demo data loaded successfully!', 'success');
        }
    } catch (error) {
        console.error('Error loading sample data:', error);
        // Use hardcoded sample data
        equipmentList = [
            {
                equipment_id: 'EQ001',
                equipment_type: 'Ventilator',
                daily_usage_hours: 20.5,
                error_frequency: 8,
                days_since_maintenance: 250,
                operating_temperature: 42.3,
                vibration_level: 8.5,
                last_service_quality: 'Poor',
                age_years: 7,
                failure_prediction: true,
                risk_score: 95.5,
                risk_category: 'High',
                recommendations: ['Schedule immediate maintenance', 'Reduce daily usage'],
                alert_needed: true
            },
            {
                equipment_id: 'EQ002',
                equipment_type: 'ECG',
                daily_usage_hours: 8.0,
                error_frequency: 1,
                days_since_maintenance: 60,
                operating_temperature: 25.0,
                vibration_level: 2.1,
                last_service_quality: 'Excellent',
                age_years: 3,
                failure_prediction: false,
                risk_score: 15.2,
                risk_category: 'Low',
                recommendations: ['Continue regular maintenance'],
                alert_needed: false
            }
        ];
        
        updateDashboard();
        updateEquipmentTable();
        updateAlerts();
        showToast('Using offline demo data', 'warning');
    }
}

function clearData() {
    equipmentList = [];
    updateDashboard();
    updateEquipmentTable();
    updateAlerts();
    showToast('All data cleared', 'info');
}

function updateDashboard() {
    const total = equipmentList.length;
    const highRisk = equipmentList.filter(eq => eq.risk_category === 'High').length;
    const failurePredicted = equipmentList.filter(eq => eq.failure_prediction).length;
    const healthy = total - failurePredicted;
    
    document.getElementById('total-equipment').textContent = total;
    document.getElementById('high-risk').textContent = highRisk;
    document.getElementById('failure-predicted').textContent = failurePredicted;
    document.getElementById('healthy-equipment').textContent = healthy;
    
    // Update last updated time
    const now = new Date();
    document.getElementById('last-updated').textContent = 
        `Last updated: ${now.toLocaleTimeString()}`;
    
    // Show/hide no data message
    document.getElementById('no-data').style.display = total > 0 ? 'none' : 'table-row';
}

function updateEquipmentTable() {
    const tbody = document.getElementById('equipment-table');
    
    // Clear existing rows except the no-data row
    const rows = tbody.querySelectorAll('tr:not(#no-data)');
    rows.forEach(row => row.remove());
    
    equipmentList.forEach(eq => {
        const riskClass = `risk-${eq.risk_category?.toLowerCase() || 'low'}`;
        const row = document.createElement('tr');
        
        row.innerHTML = `
            <td><strong>${eq.equipment_id}</strong></td>
            <td>${eq.equipment_type}</td>
            <td>${eq.daily_usage_hours}</td>
            <td><span class="badge ${eq.error_frequency > 5 ? 'bg-danger' : 'bg-secondary'}">${eq.error_frequency}</span></td>
            <td>
                <div class="progress" style="height: 10px;">
                    <div class="progress-bar ${riskClass.replace('risk-', 'bg-')}" 
                         style="width: ${eq.risk_score || 0}%"></div>
                </div>
                <small>${eq.risk_score || 0}%</small>
            </td>
            <td><span class="risk-badge ${riskClass}">${eq.risk_category || 'Low'}</span></td>
            <td>
                <span class="badge ${eq.failure_prediction ? 'bg-danger' : 'bg-success'}">
                    ${eq.failure_prediction ? 'Failure' : 'Healthy'}
                </span>
            </td>
            <td>
                <button class="btn btn-sm btn-outline-primary" onclick="viewDetails('${eq.equipment_id}')" title="View Details">
                    <i class="fas fa-eye"></i>
                </button>
            </td>
        `;
        
        tbody.appendChild(row);
    });
}

function updateAlerts() {
    const container = document.getElementById('alerts-container');
    const card = document.getElementById('alerts-card');
    const countElement = document.getElementById('alert-count');
    
    container.innerHTML = '';
    
    const highRiskEquipment = equipmentList.filter(eq => eq.alert_needed || eq.risk_category === 'High');
    
    if (highRiskEquipment.length === 0) {
        card.style.display = 'none';
        return;
    }
    
    card.style.display = 'block';
    countElement.textContent = highRiskEquipment.length;
    
    highRiskEquipment.forEach(eq => {
        const alertDiv = document.createElement('div');
        alertDiv.className = 'alert-item';
        alertDiv.innerHTML = `
            <div class="d-flex justify-content-between align-items-center">
                <div>
                    <strong><i class="fas fa-exclamation-triangle me-2"></i>${eq.equipment_id} - ${eq.equipment_type}</strong>
                    <p class="mb-0 mt-1">Risk: ${eq.risk_score}% | ${eq.recommendations?.[0] || 'Immediate attention required'}</p>
                </div>
                <span class="badge bg-danger">URGENT</span>
            </div>
        `;
        container.appendChild(alertDiv);
    });
}

async function predictEquipment() {
    // Get form data
    const formData = {
        equipment_id: document.getElementById('equipment-id').value,
        equipment_type: document.getElementById('equipment-type').value,
        daily_usage_hours: parseFloat(document.getElementById('daily-usage').value),
        error_frequency: parseInt(document.getElementById('error-frequency').value),
        days_since_maintenance: parseInt(document.getElementById('days-maintenance').value),
        operating_temperature: parseFloat(document.getElementById('temperature').value),
        vibration_level: parseFloat(document.getElementById('vibration').value),
        last_service_quality: document.getElementById('service-quality').value,
        age_years: parseInt(document.getElementById('age').value)
    };
    
    try {
        const response = await fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        
        const result = await response.json();
        displayResult(result);
        
        // Add to equipment list
        equipmentList.push({...formData, ...result});
        updateDashboard();
        updateEquipmentTable();
        updateAlerts();
        
        showToast('Prediction successful!', 'success');
        
    } catch (error) {
        console.error('Error:', error);
        
        // Fallback to mock prediction
        const mockResult = generateMockPrediction(formData);
        displayResult(mockResult);
        
        equipmentList.push({...formData, ...mockResult});
        updateDashboard();
        updateEquipmentTable();
        updateAlerts();
        
        showToast('Using offline prediction', 'warning');
    }
}

async function predictSingleEquipment(equipment) {
    try {
        const response = await fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(equipment)
        });
        
        if (response.ok) {
            return await response.json();
        }
    } catch (error) {
        console.error('API error:', error);
    }
    
    // Fallback to mock prediction
    return generateMockPrediction(equipment);
}

function generateMockPrediction(data) {
    // Simple mock prediction
    let riskScore = 0;
    
    if (data.daily_usage_hours > 18) riskScore += 30;
    if (data.error_frequency > 5) riskScore += 25;
    if (data.days_since_maintenance > 180) riskScore += 25;
    if (data.operating_temperature > 40) riskScore += 20;
    if (data.last_service_quality === 'Poor') riskScore += 20;
    
    riskScore = Math.min(riskScore, 100);
    
    let riskCategory = 'Low';
    if (riskScore > 70) riskCategory = 'High';
    else if (riskScore > 30) riskCategory = 'Medium';
    
    const failurePrediction = riskScore > 60;
    
    const recommendations = [];
    if (data.days_since_maintenance > 180) {
        recommendations.push('Schedule maintenance immediately');
    }
    if (data.daily_usage_hours > 18) {
        recommendations.push('Reduce daily usage hours');
    }
    if (riskScore > 70) {
        recommendations.push('HIGH RISK: Prepare backup equipment');
    }
    if (recommendations.length === 0) {
        recommendations.push('Continue regular maintenance schedule');
    }
    
    return {
        failure_prediction: failurePrediction,
        risk_score: riskScore,
        risk_category: riskCategory,
        probability: riskScore / 100,
        recommendations: recommendations,
        alert_needed: riskScore > 70
    };
}

function displayResult(result) {
    const resultCard = document.getElementById('result-card');
    const resultHeader = document.getElementById('result-header');
    const resultTitle = document.getElementById('result-title');
    const riskBar = document.getElementById('risk-bar');
    const resultDetails = document.getElementById('result-details');
    const recommendationsDiv = document.getElementById('recommendations');
    
    // Set colors based on risk
    let bgColor, textColor;
    switch(result.risk_category) {
        case 'High':
            bgColor = 'bg-danger';
            textColor = 'text-white';
            break;
        case 'Medium':
            bgColor = 'bg-warning';
            textColor = 'text-dark';
            break;
        default:
            bgColor = 'bg-success';
            textColor = 'text-white';
    }
    
    // Update UI
    resultHeader.className = `card-header ${bgColor} ${textColor}`;
    resultTitle.textContent = `${result.equipment_id} - ${result.risk_category} Risk`;
    riskBar.className = `progress-bar ${bgColor}`;
    riskBar.style.width = `${result.risk_score}%`;
    riskBar.textContent = `${result.risk_score}%`;
    
    resultDetails.innerHTML = `
        <div class="row">
            <div class="col-6">
                <p><strong>Risk Score:</strong><br>
                <span class="display-6 ${textColor}">${result.risk_score}%</span></p>
            </div>
            <div class="col-6">
                <p><strong>Failure Prediction:</strong><br>
                <span class="display-6 ${result.failure_prediction ? 'text-danger' : 'text-success'}">
                    ${result.failure_prediction ? 'YES' : 'NO'}
                </span></p>
            </div>
        </div>
        <p><strong>Alert Needed:</strong> <span class="badge ${result.alert_needed ? 'bg-danger' : 'bg-success'}">
            ${result.alert_needed ? 'YES - URGENT' : 'No'}
        </span></p>
    `;
    
    // Display recommendations
    recommendationsDiv.innerHTML = '<h6><i class="fas fa-lightbulb me-2"></i>Recommendations:</h6>';
    result.recommendations.forEach(rec => {
        const recDiv = document.createElement('div');
        recDiv.className = 'recommendation-item';
        recDiv.innerHTML = `<i class="fas fa-arrow-right me-2"></i>${rec}`;
        recommendationsDiv.appendChild(recDiv);
    });
    
    // Show the result card
    resultCard.style.display = 'block';
    
    // Scroll to result
    resultCard.scrollIntoView({ behavior: 'smooth' });
}

function viewDetails(equipmentId) {
    const equipment = equipmentList.find(eq => eq.equipment_id === equipmentId);
    if (equipment) {
        // Fill form with equipment data
        document.getElementById('equipment-id').value = equipment.equipment_id;
        document.getElementById('equipment-type').value = equipment.equipment_type;
        document.getElementById('daily-usage').value = equipment.daily_usage_hours;
        document.getElementById('error-frequency').value = equipment.error_frequency;
        document.getElementById('days-maintenance').value = equipment.days_since_maintenance;
        document.getElementById('temperature').value = equipment.operating_temperature;
        document.getElementById('vibration').value = equipment.vibration_level;
        document.getElementById('service-quality').value = equipment.last_service_quality;
        document.getElementById('age').value = equipment.age_years;
        
        // Display result
        displayResult(equipment);
        
        showToast(`Loaded details for ${equipmentId}`, 'info');
    }
}

function showToast(message, type = 'info') {
    // Create toast element
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type === 'success' ? 'success' : type === 'warning' ? 'warning' : 'info'} border-0`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'warning' ? 'exclamation-triangle' : 'info-circle'} me-2"></i>
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    // Add to page
    document.body.appendChild(toast);
    
    // Initialize and show
    const bsToast = new bootstrap.Toast(toast, { delay: 3000 });
    bsToast.show();
    
    // Remove after hidden
    toast.addEventListener('hidden.bs.toast', function () {
        document.body.removeChild(toast);
    });
}