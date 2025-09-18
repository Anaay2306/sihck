#!/usr/bin/env python3
"""
Debug Health Records - Comprehensive Testing and Data Creation Script
This script will test the health records system and create sample data if needed.
"""

import requests
import json
import time
from datetime import datetime, timedelta
import sys

# Configuration
BASE_URL = "http://localhost:8000"
TEST_PATIENT_EMAIL = "debug_patient@example.com"
TEST_DOCTOR_EMAIL = "debug_doctor@example.com"
TEST_PASSWORD = "debugpassword123"

class HealthRecordsDebugger:
    def __init__(self):
        self.patient_token = None
        self.doctor_token = None
        self.patient_id = None
        self.doctor_id = None
        
    def log(self, message, status="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {status}: {message}")
        
    def test_backend_connection(self):
        """Test if backend is accessible"""
        self.log("Testing backend connection...")
        try:
            response = requests.get(f"{BASE_URL}/docs")
            if response.status_code == 200:
                self.log("✅ Backend is accessible")
                return True
            else:
                self.log(f"❌ Backend returned status {response.status_code}", "ERROR")
                return False
        except requests.exceptions.ConnectionError:
            self.log("❌ Cannot connect to backend. Is it running on http://localhost:8000?", "ERROR")
            return False
    
    def register_or_login_users(self):
        """Register or login test users"""
        self.log("Setting up test users...")
        
        # Try to login first, if fails then register
        if not self.login_patient():
            self.register_patient()
            self.login_patient()
            
        if not self.login_doctor():
            self.register_doctor()
            self.login_doctor()
    
    def register_patient(self):
        """Register test patient"""
        patient_data = {
            "user": {
                "name": "Debug Patient",
                "email": TEST_PATIENT_EMAIL,
                "password": TEST_PASSWORD,
                "role": "patient",
                "phone": "9876543210"
            },
            "age": 28,
            "gender": "female",
            "village": "Debug Village",
            "medical_history": "No significant medical history",
            "emergency_contact": "9876543210",
            "blood_group": "A+",
            "allergies": "None"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_data)
            if response.status_code == 200:
                self.log("✅ Patient registered successfully")
                return True
            else:
                self.log(f"⚠️ Patient registration response: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            self.log(f"❌ Patient registration error: {str(e)}", "ERROR")
            return False
    
    def register_doctor(self):
        """Register test doctor"""
        doctor_data = {
            "user": {
                "name": "Dr. Debug",
                "email": TEST_DOCTOR_EMAIL,
                "password": TEST_PASSWORD,
                "role": "doctor",
                "phone": "9876543211"
            },
            "specialization": "General Medicine",
            "license_number": "DEBUG123456",
            "location": "Debug Hospital",
            "experience_years": 8
        }
        
        try:
            response = requests.post(f"{BASE_URL}/auth/register/doctor", json=doctor_data)
            if response.status_code == 200:
                self.log("✅ Doctor registered successfully")
                return True
            else:
                self.log(f"⚠️ Doctor registration response: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            self.log(f"❌ Doctor registration error: {str(e)}", "ERROR")
            return False
    
    def login_patient(self):
        """Login patient"""
        login_data = {
            "username": TEST_PATIENT_EMAIL,
            "password": TEST_PASSWORD
        }
        
        try:
            response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
            if response.status_code == 200:
                self.patient_token = response.json()["access_token"]
                self.log("✅ Patient logged in successfully")
                return True
            else:
                self.log(f"⚠️ Patient login failed: {response.status_code}")
                return False
        except Exception as e:
            self.log(f"❌ Patient login error: {str(e)}", "ERROR")
            return False
    
    def login_doctor(self):
        """Login doctor"""
        login_data = {
            "username": TEST_DOCTOR_EMAIL,
            "password": TEST_PASSWORD
        }
        
        try:
            response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
            if response.status_code == 200:
                self.doctor_token = response.json()["access_token"]
                self.log("✅ Doctor logged in successfully")
                return True
            else:
                self.log(f"⚠️ Doctor login failed: {response.status_code}")
                return False
        except Exception as e:
            self.log(f"❌ Doctor login error: {str(e)}", "ERROR")
            return False
    
    def get_user_profiles(self):
        """Get user profile information and IDs"""
        self.log("Getting user profiles...")
        
        # Get patient profile and ID
        if self.patient_token:
            try:
                headers = {"Authorization": f"Bearer {self.patient_token}"}
                
                # Get current user info
                me_response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
                if me_response.status_code == 200:
                    user_data = me_response.json()
                    self.log(f"✅ Patient user data: {user_data.get('name')} (ID: {user_data.get('id')})")
                
                # Get patient ID from patients endpoint
                patients_response = requests.get(f"{BASE_URL}/patients/", headers=headers)
                if patients_response.status_code == 200:
                    patients = patients_response.json()
                    for patient in patients:
                        if patient.get("user", {}).get("email") == TEST_PATIENT_EMAIL:
                            self.patient_id = patient["id"]
                            self.log(f"✅ Found patient ID: {self.patient_id}")
                            break
                else:
                    self.log(f"❌ Failed to get patients list: {patients_response.status_code}")
                    
            except Exception as e:
                self.log(f"❌ Failed to get patient profile: {str(e)}", "ERROR")
        
        # Get doctor profile and ID
        if self.doctor_token:
            try:
                headers = {"Authorization": f"Bearer {self.doctor_token}"}
                
                # Get current user info
                me_response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
                if me_response.status_code == 200:
                    user_data = me_response.json()
                    self.log(f"✅ Doctor user data: {user_data.get('name')} (ID: {user_data.get('id')})")
                
                # Get doctor ID from doctors endpoint
                doctors_response = requests.get(f"{BASE_URL}/doctors/", headers=headers)
                if doctors_response.status_code == 200:
                    doctors = doctors_response.json()
                    for doctor in doctors:
                        if doctor.get("user", {}).get("email") == TEST_DOCTOR_EMAIL:
                            self.doctor_id = doctor["id"]
                            self.log(f"✅ Found doctor ID: {self.doctor_id}")
                            break
                else:
                    self.log(f"❌ Failed to get doctors list: {doctors_response.status_code}")
                    
            except Exception as e:
                self.log(f"❌ Failed to get doctor profile: {str(e)}", "ERROR")
    
    def create_sample_records(self):
        """Create sample health records"""
        self.log("Creating sample health records...")
        
        if not self.doctor_token or not self.patient_id or not self.doctor_id:
            self.log("❌ Missing required data for creating records", "ERROR")
            return False
        
        headers = {"Authorization": f"Bearer {self.doctor_token}"}
        
        # Sample records with realistic data
        sample_records = [
            {
                "patient_id": self.patient_id,
                "doctor_id": self.doctor_id,
                "symptoms": "High fever (102°F), severe headache, body aches, and fatigue for 3 days",
                "diagnosis": "Viral fever with dehydration",
                "prescriptions": "Paracetamol 500mg TID, ORS solution, complete bed rest for 5 days",
                "notes": "Patient advised to increase fluid intake. Follow-up if fever persists beyond 5 days. Monitor for any warning signs.",
                "is_emergency": False
            },
            {
                "patient_id": self.patient_id,
                "doctor_id": self.doctor_id,
                "symptoms": "Persistent dry cough for 2 weeks, mild fever, throat irritation",
                "diagnosis": "Upper respiratory tract infection",
                "prescriptions": "Azithromycin 500mg OD x 3 days, Dextromethorphan cough syrup, Steam inhalation",
                "notes": "Chest X-ray normal. Advised to avoid cold foods and drinks. Return if symptoms worsen.",
                "is_emergency": False
            },
            {
                "patient_id": self.patient_id,
                "doctor_id": self.doctor_id,
                "symptoms": "Sudden onset severe chest pain, shortness of breath, sweating",
                "diagnosis": "Acute chest pain - cardiac evaluation required",
                "prescriptions": "Aspirin 75mg, Atorvastatin 20mg, referred to cardiology",
                "notes": "ECG shows minor abnormalities. Patient stable now. Urgent cardiology consultation arranged.",
                "is_emergency": True
            },
            {
                "patient_id": self.patient_id,
                "doctor_id": self.doctor_id,
                "symptoms": "Annual health checkup - no specific complaints",
                "diagnosis": "General health assessment - all parameters normal",
                "prescriptions": "Multivitamin tablets, Calcium + Vitamin D3",
                "notes": "BP: 120/80, Weight: 65kg, Height: 165cm. All lab reports normal. Continue healthy lifestyle.",
                "is_emergency": False
            },
            {
                "patient_id": self.patient_id,
                "doctor_id": self.doctor_id,
                "symptoms": "Stomach pain, nausea, loss of appetite for 2 days",
                "diagnosis": "Gastritis",
                "prescriptions": "Pantoprazole 40mg BD, Domperidone 10mg TID, bland diet",
                "notes": "Advised to avoid spicy foods, alcohol, and NSAIDs. Small frequent meals recommended.",
                "is_emergency": False
            }
        ]
        
        created_records = []
        for i, record_data in enumerate(sample_records):
            try:
                response = requests.post(f"{BASE_URL}/records/", json=record_data, headers=headers)
                if response.status_code == 200:
                    record = response.json()
                    created_records.append(record)
                    self.log(f"✅ Created record {i+1}: {record['diagnosis']}")
                else:
                    self.log(f"❌ Failed to create record {i+1}: {response.status_code} - {response.text}", "ERROR")
            except Exception as e:
                self.log(f"❌ Error creating record {i+1}: {str(e)}", "ERROR")
        
        self.log(f"✅ Created {len(created_records)} sample records")
        return len(created_records) > 0
    
    def create_sample_emergency_alerts(self):
        """Create sample emergency alerts"""
        self.log("Creating sample emergency alerts...")
        
        if not self.patient_token or not self.patient_id:
            self.log("❌ Missing patient data for creating emergency alerts", "ERROR")
            return False
        
        headers = {"Authorization": f"Bearer {self.patient_token}"}
        
        emergency_alerts = [
            {
                "alert_type": "cardiac",
                "location": "Debug Hospital Emergency Room",
                "description": "Severe chest pain radiating to left arm, difficulty breathing, cold sweats"
            },
            {
                "alert_type": "respiratory",
                "location": "Home - Debug Village",
                "description": "Sudden severe asthma attack, unable to breathe properly, wheezing sounds"
            }
        ]
        
        created_alerts = []
        for i, alert_data in enumerate(emergency_alerts):
            try:
                response = requests.post(f"{BASE_URL}/emergency/alert", json=alert_data, headers=headers)
                if response.status_code == 200:
                    alert = response.json()
                    created_alerts.append(alert)
                    self.log(f"✅ Created emergency alert {i+1}: {alert['alert_type']}")
                else:
                    self.log(f"❌ Failed to create emergency alert {i+1}: {response.status_code} - {response.text}", "ERROR")
            except Exception as e:
                self.log(f"❌ Error creating emergency alert {i+1}: {str(e)}", "ERROR")
        
        self.log(f"✅ Created {len(created_alerts)} sample emergency alerts")
        return len(created_alerts) > 0
    
    def test_health_records_api(self):
        """Test the health records API"""
        self.log("Testing health records API...")
        
        if not self.patient_token:
            self.log("❌ No patient token available for testing", "ERROR")
            return False
        
        headers = {"Authorization": f"Bearer {self.patient_token}"}
        
        # Test different API calls
        test_cases = [
            {
                "name": "All Records",
                "url": f"{BASE_URL}/records/my-records",
                "params": {}
            },
            {
                "name": "Consultation Records Only",
                "url": f"{BASE_URL}/records/my-records",
                "params": {"record_type": "consultation"}
            },
            {
                "name": "Emergency Records Only",
                "url": f"{BASE_URL}/records/my-records",
                "params": {"record_type": "emergency"}
            },
            {
                "name": "Search by Fever",
                "url": f"{BASE_URL}/records/my-records",
                "params": {"search": "fever"}
            }
        ]
        
        all_working = True
        for test_case in test_cases:
            try:
                response = requests.get(test_case["url"], headers=headers, params=test_case["params"])
                
                if response.status_code == 200:
                    data = response.json()
                    records_count = len(data.get("records", []))
                    total_count = data.get("total", 0)
                    
                    self.log(f"✅ {test_case['name']}: {records_count} records returned (total: {total_count})")
                    
                    # Show sample record structure
                    if records_count > 0:
                        sample_record = data["records"][0]
                        self.log(f"   Sample record: {sample_record.get('type', 'N/A')} - {sample_record.get('summary', 'N/A')[:50]}...")
                    
                else:
                    self.log(f"❌ {test_case['name']} failed: {response.status_code} - {response.text}", "ERROR")
                    all_working = False
                    
            except Exception as e:
                self.log(f"❌ Error testing {test_case['name']}: {str(e)}", "ERROR")
                all_working = False
        
        return all_working
    
    def debug_frontend_data_flow(self):
        """Debug frontend data flow"""
        self.log("Debugging frontend data flow...")
        
        if not self.patient_token:
            self.log("❌ No patient token for frontend debugging", "ERROR")
            return
        
        headers = {"Authorization": f"Bearer {self.patient_token}"}
        
        try:
            # Simulate frontend API call
            response = requests.get(f"{BASE_URL}/records/my-records", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                
                self.log("📊 Frontend Data Flow Analysis:")
                self.log(f"   Response structure: {list(data.keys())}")
                self.log(f"   Records array length: {len(data.get('records', []))}")
                self.log(f"   Total records: {data.get('total', 0)}")
                self.log(f"   Has pagination: {'limit' in data and 'offset' in data}")
                
                if data.get("records"):
                    sample_record = data["records"][0]
                    self.log("   Sample record structure:")
                    for key, value in sample_record.items():
                        if isinstance(value, str) and len(value) > 50:
                            self.log(f"     {key}: {value[:50]}...")
                        else:
                            self.log(f"     {key}: {value}")
                
                # Generate frontend code example
                self.generate_frontend_code_example(data)
                
            else:
                self.log(f"❌ Frontend API call failed: {response.status_code} - {response.text}", "ERROR")
                
        except Exception as e:
            self.log(f"❌ Frontend debugging error: {str(e)}", "ERROR")
    
    def generate_frontend_code_example(self, sample_data):
        """Generate frontend code example based on actual data"""
        self.log("Generating frontend code example...")
        
        frontend_code = '''
// Frontend Health Records Component - Data Fetching Example
const fetchHealthRecords = async () => {
  try {
    setLoading(true);
    const token = localStorage.getItem('token');
    
    const response = await axios.get('/records/my-records', {
      headers: {
        'Authorization': `Bearer ${token}`
      },
      params: {
        record_type: recordType !== 'all' ? recordType : undefined,
        search: searchTerm || undefined,
        limit: 10,
        offset: (currentPage - 1) * 10
      }
    });
    
    console.log('API Response:', response.data);
    
    // Set records data
    setRecords(response.data.records || []);
    setTotalRecords(response.data.total || 0);
    
  } catch (error) {
    console.error('Failed to fetch records:', error);
    setRecords([]);
    setTotalRecords(0);
  } finally {
    setLoading(false);
  }
};

// Frontend Rendering Example
const renderRecordCard = (record) => (
  <div key={record.id} className="record-card">
    <div className="record-header">
      <span className="record-type">{record.type}</span>
      <span className="record-date">{formatDate(record.date)}</span>
    </div>
    
    <div className="record-content">
      <h4>{record.summary}</h4>
      
      {record.symptoms && (
        <div className="record-field">
          <strong>Symptoms:</strong> {record.symptoms}
        </div>
      )}
      
      {record.diagnosis && (
        <div className="record-field">
          <strong>Diagnosis:</strong> {record.diagnosis}
        </div>
      )}
      
      {record.prescriptions && (
        <div className="record-field">
          <strong>Prescriptions:</strong> {record.prescriptions}
        </div>
      )}
      
      {record.doctor_name && (
        <div className="record-field">
          <strong>Doctor:</strong> Dr. {record.doctor_name}
        </div>
      )}
    </div>
  </div>
);

// Usage in component
{records.length > 0 ? (
  records.map(renderRecordCard)
) : (
  <div className="empty-state">
    <h3>No Health Records Found</h3>
    <p>Your medical records will appear here once you have consultations.</p>
  </div>
)}
'''
        
        # Save to file
        with open('frontend_example.js', 'w') as f:
            f.write(frontend_code)
        
        self.log("✅ Frontend code example saved to 'frontend_example.js'")
    
    def run_complete_debug(self):
        """Run complete debugging process"""
        self.log("🚀 Starting Complete Health Records Debug Process")
        self.log("=" * 60)
        
        # Step 1: Test backend connection
        if not self.test_backend_connection():
            return False
        
        # Step 2: Setup users
        self.register_or_login_users()
        
        # Step 3: Get user profiles and IDs
        self.get_user_profiles()
        
        # Step 4: Create sample data
        self.create_sample_records()
        self.create_sample_emergency_alerts()
        
        # Step 5: Test API
        time.sleep(2)  # Allow data to be processed
        api_working = self.test_health_records_api()
        
        # Step 6: Debug frontend flow
        self.debug_frontend_data_flow()
        
        self.log("=" * 60)
        if api_working:
            self.log("✅ Health Records Debug Complete - System Working!")
            self.log("📋 Summary:")
            self.log(f"   Patient Token: {self.patient_token[:20]}..." if self.patient_token else "   No patient token")
            self.log(f"   Doctor Token: {self.doctor_token[:20]}..." if self.doctor_token else "   No doctor token")
            self.log(f"   Patient ID: {self.patient_id}")
            self.log(f"   Doctor ID: {self.doctor_id}")
            self.log("   Sample data created and API tested successfully")
            return True
        else:
            self.log("❌ Some issues found during debugging")
            return False

if __name__ == "__main__":
    print("Health Records Debug Tool")
    print("=" * 60)
    print("This tool will:")
    print("• Test backend connectivity")
    print("• Create test users (patient and doctor)")
    print("• Generate sample health records")
    print("• Test the health records API")
    print("• Debug frontend data flow")
    print("• Generate code examples")
    print()
    
    debugger = HealthRecordsDebugger()
    success = debugger.run_complete_debug()
    
    if success:
        print("\n🎉 Debug completed successfully!")
        print("The health records system should now work properly.")
        print("Check the generated 'frontend_example.js' for implementation details.")
    else:
        print("\n❌ Debug found issues. Check the logs above for details.")
    
    sys.exit(0 if success else 1)
