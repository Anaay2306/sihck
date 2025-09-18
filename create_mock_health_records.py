#!/usr/bin/env python3
"""
Create Mock Health Records Database
This script creates sample patients, doctors, and health records for testing the health records system.
"""

import requests
import json
import time
from datetime import datetime, timedelta
import random
import sys

# Configuration
BASE_URL = "http://localhost:8000"

# Mock data for realistic health records
MOCK_PATIENTS = [
    {
        "user": {
            "name": "Priya Sharma",
            "email": "priya.sharma@example.com",
            "password": "patient123",
            "role": "patient",
            "phone": "9876543210"
        },
        "age": 28,
        "gender": "female",
        "village": "Rajpur Village",
        "medical_history": "No significant medical history. Occasional headaches.",
        "emergency_contact": "9876543211",
        "blood_group": "A+",
        "allergies": "None known"
    },
    {
        "user": {
            "name": "Rajesh Kumar",
            "email": "rajesh.kumar@example.com",
            "password": "patient123",
            "role": "patient",
            "phone": "9876543212"
        },
        "age": 45,
        "gender": "male",
        "village": "Sundarpur Village",
        "medical_history": "Hypertension, managed with medication. Family history of diabetes.",
        "emergency_contact": "9876543213",
        "blood_group": "O+",
        "allergies": "Penicillin"
    },
    {
        "user": {
            "name": "Meera Devi",
            "email": "meera.devi@example.com",
            "password": "patient123",
            "role": "patient",
            "phone": "9876543214"
        },
        "age": 35,
        "gender": "female",
        "village": "Greenfield Village",
        "medical_history": "Previous pregnancy complications. Anemia treated successfully.",
        "emergency_contact": "9876543215",
        "blood_group": "B+",
        "allergies": "Shellfish"
    },
    {
        "user": {
            "name": "Suresh Patel",
            "email": "suresh.patel@example.com",
            "password": "patient123",
            "role": "patient",
            "phone": "9876543216"
        },
        "age": 52,
        "gender": "male",
        "village": "Riverside Village",
        "medical_history": "Type 2 diabetes, well controlled. Previous heart palpitations.",
        "emergency_contact": "9876543217",
        "blood_group": "AB+",
        "allergies": "Aspirin"
    },
    {
        "user": {
            "name": "Anita Singh",
            "email": "anita.singh@example.com",
            "password": "patient123",
            "role": "patient",
            "phone": "9876543218"
        },
        "age": 31,
        "gender": "female",
        "village": "Hillside Village",
        "medical_history": "Asthma since childhood, well managed with inhalers.",
        "emergency_contact": "9876543219",
        "blood_group": "O-",
        "allergies": "Dust, pollen"
    }
]

MOCK_DOCTORS = [
    {
        "user": {
            "name": "Dr. Amit Verma",
            "email": "dr.amit.verma@example.com",
            "password": "doctor123",
            "role": "doctor",
            "phone": "9876543220"
        },
        "specialization": "General Medicine",
        "license_number": "MED001234",
        "location": "Rural Health Center - Rajpur",
        "experience_years": 12
    },
    {
        "user": {
            "name": "Dr. Sunita Gupta",
            "email": "dr.sunita.gupta@example.com",
            "password": "doctor123",
            "role": "doctor",
            "phone": "9876543221"
        },
        "specialization": "Pediatrics",
        "license_number": "MED001235",
        "location": "Community Health Center - Sundarpur",
        "experience_years": 8
    },
    {
        "user": {
            "name": "Dr. Ravi Sharma",
            "email": "dr.ravi.sharma@example.com",
            "password": "doctor123",
            "role": "doctor",
            "phone": "9876543222"
        },
        "specialization": "Cardiology",
        "license_number": "MED001236",
        "location": "District Hospital - Greenfield",
        "experience_years": 15
    }
]

# Realistic health record templates
HEALTH_RECORD_TEMPLATES = [
    # Common conditions
    {
        "symptoms": "High fever (102°F), severe headache, body aches, nausea, and fatigue for 3 days",
        "diagnosis": "Viral fever with dehydration",
        "prescriptions": "Paracetamol 500mg TID, ORS solution, complete bed rest for 5 days, plenty of fluids",
        "notes": "Patient advised to increase fluid intake. Monitor temperature. Return if fever persists beyond 5 days or if any warning signs develop.",
        "is_emergency": False
    },
    {
        "symptoms": "Persistent dry cough for 2 weeks, mild fever (99°F), throat irritation, chest discomfort",
        "diagnosis": "Upper respiratory tract infection",
        "prescriptions": "Azithromycin 500mg OD x 3 days, Dextromethorphan cough syrup 10ml TID, Steam inhalation",
        "notes": "Chest examination normal. Advised to avoid cold foods and drinks. Complete the antibiotic course. Follow-up if symptoms worsen.",
        "is_emergency": False
    },
    {
        "symptoms": "Sudden onset severe chest pain radiating to left arm, shortness of breath, sweating, nausea",
        "diagnosis": "Acute chest pain - possible cardiac event, requires immediate evaluation",
        "prescriptions": "Aspirin 75mg stat, Atorvastatin 20mg OD, referred to cardiology urgently",
        "notes": "ECG shows ST changes. Patient stable after initial treatment. Urgent cardiology consultation arranged. Advised complete rest.",
        "is_emergency": True
    },
    {
        "symptoms": "Stomach pain, nausea, vomiting, loss of appetite for 2 days, mild fever",
        "diagnosis": "Acute gastritis",
        "prescriptions": "Pantoprazole 40mg BD before meals, Domperidone 10mg TID, bland diet for 1 week",
        "notes": "Advised to avoid spicy foods, alcohol, and NSAIDs. Small frequent meals recommended. Return if symptoms persist.",
        "is_emergency": False
    },
    {
        "symptoms": "Severe headache, dizziness, blurred vision, neck stiffness for 1 day",
        "diagnosis": "Migraine with aura",
        "prescriptions": "Sumatriptan 50mg as needed, Propranolol 40mg BD for prophylaxis, rest in dark room",
        "notes": "Neurological examination normal. Advised to identify and avoid triggers. Maintain headache diary.",
        "is_emergency": False
    },
    {
        "symptoms": "Difficulty breathing, wheezing, chest tightness, cough with white sputum",
        "diagnosis": "Acute asthma exacerbation",
        "prescriptions": "Salbutamol inhaler 2 puffs QID, Prednisolone 40mg OD x 5 days, continue regular medications",
        "notes": "Peak flow improved after bronchodilator. Advised proper inhaler technique. Environmental trigger avoidance discussed.",
        "is_emergency": False
    },
    {
        "symptoms": "High blood pressure reading (160/100), headache, dizziness, fatigue",
        "diagnosis": "Hypertension - uncontrolled",
        "prescriptions": "Amlodipine 5mg OD, lifestyle modifications, low salt diet, regular exercise",
        "notes": "BP monitoring advised. Dietary counseling provided. Follow-up in 2 weeks to assess response to treatment.",
        "is_emergency": False
    },
    {
        "symptoms": "Increased thirst, frequent urination, fatigue, blurred vision for 1 week",
        "diagnosis": "Diabetes mellitus - newly diagnosed",
        "prescriptions": "Metformin 500mg BD, diabetic diet plan, blood glucose monitoring",
        "notes": "HbA1c: 8.2%. Diabetic education provided. Referred to dietitian. Regular follow-up scheduled.",
        "is_emergency": False
    },
    {
        "symptoms": "Joint pain in knees and hands, morning stiffness, swelling for 2 months",
        "diagnosis": "Osteoarthritis",
        "prescriptions": "Diclofenac 50mg BD after meals, physiotherapy, hot water fomentation",
        "notes": "X-ray shows joint space narrowing. Weight reduction advised. Avoid prolonged standing. Regular gentle exercise recommended.",
        "is_emergency": False
    },
    {
        "symptoms": "Annual health checkup - no specific complaints, routine screening",
        "diagnosis": "General health assessment - all parameters within normal limits",
        "prescriptions": "Multivitamin tablets OD, Calcium + Vitamin D3 supplements",
        "notes": "BP: 120/80, Weight: 65kg, Height: 165cm. All lab reports normal. Continue healthy lifestyle. Next checkup in 6 months.",
        "is_emergency": False
    }
]

EMERGENCY_TEMPLATES = [
    {
        "alert_type": "cardiac",
        "location": "Home - Rajpur Village",
        "description": "Severe chest pain radiating to left arm, difficulty breathing, cold sweats, feeling of impending doom"
    },
    {
        "alert_type": "respiratory",
        "location": "Workplace - Sundarpur",
        "description": "Sudden severe asthma attack, unable to breathe properly, wheezing sounds, panic"
    },
    {
        "alert_type": "neurological",
        "location": "Home - Greenfield Village",
        "description": "Sudden severe headache, confusion, difficulty speaking, weakness on right side"
    },
    {
        "alert_type": "trauma",
        "location": "Road accident - Highway near Riverside",
        "description": "Motor vehicle accident, multiple injuries, bleeding, loss of consciousness"
    },
    {
        "alert_type": "other",
        "location": "Home - Hillside Village",
        "description": "Severe allergic reaction after eating, swelling of face and throat, difficulty swallowing"
    }
]

class MockHealthRecordsCreator:
    def __init__(self):
        self.patients = []
        self.doctors = []
        self.patient_tokens = {}
        self.doctor_tokens = {}
        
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
    
    def register_patients(self):
        """Register all mock patients"""
        self.log("Registering mock patients...")
        
        for i, patient_data in enumerate(MOCK_PATIENTS):
            try:
                response = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_data)
                if response.status_code == 200:
                    patient_info = response.json()
                    self.patients.append(patient_info)
                    self.log(f"✅ Registered patient: {patient_data['user']['name']}")
                    
                    # Login to get token
                    login_data = {
                        "username": patient_data['user']['email'],
                        "password": patient_data['user']['password']
                    }
                    login_response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
                    if login_response.status_code == 200:
                        token = login_response.json()["access_token"]
                        self.patient_tokens[patient_data['user']['email']] = token
                        
                else:
                    self.log(f"⚠️ Patient registration failed for {patient_data['user']['name']}: {response.status_code}")
                    
            except Exception as e:
                self.log(f"❌ Error registering patient {patient_data['user']['name']}: {str(e)}", "ERROR")
        
        self.log(f"✅ Registered {len(self.patients)} patients")
    
    def register_doctors(self):
        """Register all mock doctors"""
        self.log("Registering mock doctors...")
        
        for i, doctor_data in enumerate(MOCK_DOCTORS):
            try:
                response = requests.post(f"{BASE_URL}/auth/register/doctor", json=doctor_data)
                if response.status_code == 200:
                    doctor_info = response.json()
                    self.doctors.append(doctor_info)
                    self.log(f"✅ Registered doctor: {doctor_data['user']['name']}")
                    
                    # Login to get token
                    login_data = {
                        "username": doctor_data['user']['email'],
                        "password": doctor_data['user']['password']
                    }
                    login_response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
                    if login_response.status_code == 200:
                        token = login_response.json()["access_token"]
                        self.doctor_tokens[doctor_data['user']['email']] = token
                        
                else:
                    self.log(f"⚠️ Doctor registration failed for {doctor_data['user']['name']}: {response.status_code}")
                    
            except Exception as e:
                self.log(f"❌ Error registering doctor {doctor_data['user']['name']}: {str(e)}", "ERROR")
        
        self.log(f"✅ Registered {len(self.doctors)} doctors")
    
    def get_patient_and_doctor_ids(self):
        """Get patient and doctor IDs from the database"""
        self.log("Getting patient and doctor IDs...")
        
        # Get patient IDs
        for patient_email, token in self.patient_tokens.items():
            try:
                headers = {"Authorization": f"Bearer {token}"}
                patients_response = requests.get(f"{BASE_URL}/patients/", headers=headers)
                
                if patients_response.status_code == 200:
                    patients = patients_response.json()
                    for patient in patients:
                        if patient.get("user", {}).get("email") == patient_email:
                            # Update patient info with ID
                            for p in self.patients:
                                if p.get("user", {}).get("email") == patient_email:
                                    p["patient_id"] = patient["id"]
                                    break
                            break
            except Exception as e:
                self.log(f"❌ Error getting patient ID for {patient_email}: {str(e)}", "ERROR")
        
        # Get doctor IDs
        for doctor_email, token in self.doctor_tokens.items():
            try:
                headers = {"Authorization": f"Bearer {token}"}
                doctors_response = requests.get(f"{BASE_URL}/doctors/", headers=headers)
                
                if doctors_response.status_code == 200:
                    doctors = doctors_response.json()
                    for doctor in doctors:
                        if doctor.get("user", {}).get("email") == doctor_email:
                            # Update doctor info with ID
                            for d in self.doctors:
                                if d.get("user", {}).get("email") == doctor_email:
                                    d["doctor_id"] = doctor["id"]
                                    break
                            break
            except Exception as e:
                self.log(f"❌ Error getting doctor ID for {doctor_email}: {str(e)}", "ERROR")
    
    def create_health_records(self):
        """Create health records for all patients"""
        self.log("Creating health records...")
        
        total_records_created = 0
        
        for patient in self.patients:
            if "patient_id" not in patient:
                self.log(f"⚠️ Skipping patient {patient.get('user', {}).get('name')} - no patient ID")
                continue
            
            patient_name = patient.get('user', {}).get('name', 'Unknown')
            patient_id = patient["patient_id"]
            
            # Create 3-7 random health records for each patient
            num_records = random.randint(3, 7)
            
            for i in range(num_records):
                # Select random doctor
                doctor = random.choice(self.doctors)
                if "doctor_id" not in doctor:
                    continue
                
                doctor_email = doctor.get('user', {}).get('email')
                doctor_token = self.doctor_tokens.get(doctor_email)
                
                if not doctor_token:
                    continue
                
                # Select random health record template
                record_template = random.choice(HEALTH_RECORD_TEMPLATES)
                
                # Create record with random date in the past (1-365 days ago)
                days_ago = random.randint(1, 365)
                record_date = datetime.now() - timedelta(days=days_ago)
                
                record_data = {
                    "patient_id": patient_id,
                    "doctor_id": doctor["doctor_id"],
                    "symptoms": record_template["symptoms"],
                    "diagnosis": record_template["diagnosis"],
                    "prescriptions": record_template["prescriptions"],
                    "notes": record_template["notes"],
                    "is_emergency": record_template["is_emergency"]
                }
                
                try:
                    headers = {"Authorization": f"Bearer {doctor_token}"}
                    response = requests.post(f"{BASE_URL}/records/", json=record_data, headers=headers)
                    
                    if response.status_code == 200:
                        total_records_created += 1
                        self.log(f"✅ Created record for {patient_name}: {record_template['diagnosis']}")
                    else:
                        self.log(f"❌ Failed to create record for {patient_name}: {response.status_code}")
                        
                except Exception as e:
                    self.log(f"❌ Error creating record for {patient_name}: {str(e)}", "ERROR")
                
                # Small delay to avoid overwhelming the server
                time.sleep(0.1)
        
        self.log(f"✅ Created {total_records_created} health records")
    
    def create_emergency_alerts(self):
        """Create emergency alerts for some patients"""
        self.log("Creating emergency alerts...")
        
        total_alerts_created = 0
        
        # Create 1-2 emergency alerts for each patient
        for patient in self.patients:
            if "patient_id" not in patient:
                continue
            
            patient_name = patient.get('user', {}).get('name', 'Unknown')
            patient_email = patient.get('user', {}).get('email')
            patient_token = self.patient_tokens.get(patient_email)
            
            if not patient_token:
                continue
            
            # Create 0-2 emergency alerts per patient
            num_alerts = random.randint(0, 2)
            
            for i in range(num_alerts):
                # Select random emergency template
                alert_template = random.choice(EMERGENCY_TEMPLATES)
                
                alert_data = {
                    "alert_type": alert_template["alert_type"],
                    "location": alert_template["location"],
                    "description": alert_template["description"]
                }
                
                try:
                    headers = {"Authorization": f"Bearer {patient_token}"}
                    response = requests.post(f"{BASE_URL}/emergency/alert", json=alert_data, headers=headers)
                    
                    if response.status_code == 200:
                        total_alerts_created += 1
                        self.log(f"✅ Created emergency alert for {patient_name}: {alert_template['alert_type']}")
                    else:
                        self.log(f"❌ Failed to create emergency alert for {patient_name}: {response.status_code}")
                        
                except Exception as e:
                    self.log(f"❌ Error creating emergency alert for {patient_name}: {str(e)}", "ERROR")
                
                time.sleep(0.1)
        
        self.log(f"✅ Created {total_alerts_created} emergency alerts")
    
    def print_summary(self):
        """Print summary of created data"""
        self.log("📊 Mock Database Summary:")
        self.log(f"   Patients: {len(self.patients)}")
        self.log(f"   Doctors: {len(self.doctors)}")
        
        # Print patient details
        self.log("\n👥 Patients Created:")
        for patient in self.patients:
            user = patient.get('user', {})
            self.log(f"   • {user.get('name')} ({user.get('email')}) - {patient.get('age')}y, {patient.get('village')}")
        
        # Print doctor details
        self.log("\n👨‍⚕️ Doctors Created:")
        for doctor in self.doctors:
            user = doctor.get('user', {})
            self.log(f"   • {user.get('name')} ({user.get('email')}) - {doctor.get('specialization')}")
        
        # Print login credentials
        self.log("\n🔑 Login Credentials:")
        self.log("   Patients (all use password: patient123):")
        for patient in self.patients:
            user = patient.get('user', {})
            self.log(f"     - {user.get('email')}")
        
        self.log("   Doctors (all use password: doctor123):")
        for doctor in self.doctors:
            user = doctor.get('user', {})
            self.log(f"     - {user.get('email')}")
    
    def create_complete_mock_database(self):
        """Create complete mock database with patients and health records"""
        self.log("🚀 Creating Complete Mock Health Records Database")
        self.log("=" * 60)
        
        try:
            # Step 1: Test backend connection
            if not self.test_backend_connection():
                return False
            
            # Step 2: Register patients
            self.register_patients()
            time.sleep(1)
            
            # Step 3: Register doctors
            self.register_doctors()
            time.sleep(1)
            
            # Step 4: Get patient and doctor IDs
            self.get_patient_and_doctor_ids()
            time.sleep(1)
            
            # Step 5: Create health records
            self.create_health_records()
            time.sleep(1)
            
            # Step 6: Create emergency alerts
            self.create_emergency_alerts()
            
            # Step 7: Print summary
            self.print_summary()
            
            self.log("=" * 60)
            self.log("✅ Mock Database Creation Complete!")
            self.log("You can now login with any of the created accounts to test the health records system.")
            
            return True
            
        except Exception as e:
            self.log(f"❌ Mock database creation failed: {str(e)}", "ERROR")
            return False

if __name__ == "__main__":
    print("Mock Health Records Database Creator")
    print("=" * 60)
    print("This script will create:")
    print("• 5 sample patients with realistic profiles")
    print("• 3 sample doctors with different specializations")
    print("• 15-35 health records with realistic medical data")
    print("• 0-10 emergency alerts")
    print()
    
    creator = MockHealthRecordsCreator()
    success = creator.create_complete_mock_database()
    
    if success:
        print("\n🎉 Mock database created successfully!")
        print("You can now test the health records system with realistic data.")
    else:
        print("\n❌ Mock database creation failed. Check the logs above for details.")
    
    sys.exit(0 if success else 1)
