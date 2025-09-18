#!/usr/bin/env python3
"""
Add Sample Health Records to Existing Users
This script adds sample health records to existing patients in the database.
"""

import requests
import json
from datetime import datetime, timedelta
import random

BASE_URL = "http://localhost:8000"

# Sample health records that can be added to any patient
SAMPLE_RECORDS = [
    {
        "symptoms": "Fever, headache, body pain for 3 days",
        "diagnosis": "Viral fever",
        "prescriptions": "Paracetamol 500mg twice daily, rest, plenty of fluids",
        "notes": "Patient advised to monitor temperature and return if fever persists",
        "is_emergency": False
    },
    {
        "symptoms": "Cough, sore throat, mild fever",
        "diagnosis": "Upper respiratory tract infection",
        "prescriptions": "Azithromycin 500mg once daily for 3 days, cough syrup",
        "notes": "Advised to complete antibiotic course and avoid cold foods",
        "is_emergency": False
    },
    {
        "symptoms": "Chest pain, shortness of breath",
        "diagnosis": "Acute chest pain - cardiac evaluation needed",
        "prescriptions": "Aspirin 75mg, referred to cardiologist",
        "notes": "ECG done, patient stable, urgent cardiology follow-up arranged",
        "is_emergency": True
    },
    {
        "symptoms": "Stomach pain, nausea, loss of appetite",
        "diagnosis": "Gastritis",
        "prescriptions": "Pantoprazole 40mg twice daily, bland diet",
        "notes": "Avoid spicy foods and alcohol, small frequent meals",
        "is_emergency": False
    },
    {
        "symptoms": "High blood pressure, headache, dizziness",
        "diagnosis": "Hypertension",
        "prescriptions": "Amlodipine 5mg once daily, low salt diet",
        "notes": "Regular BP monitoring advised, lifestyle modifications discussed",
        "is_emergency": False
    },
    {
        "symptoms": "Joint pain, morning stiffness",
        "diagnosis": "Osteoarthritis",
        "prescriptions": "Diclofenac 50mg twice daily, physiotherapy",
        "notes": "Weight reduction advised, regular gentle exercise recommended",
        "is_emergency": False
    },
    {
        "symptoms": "Difficulty breathing, wheezing",
        "diagnosis": "Asthma exacerbation",
        "prescriptions": "Salbutamol inhaler, prednisolone 40mg for 5 days",
        "notes": "Proper inhaler technique demonstrated, avoid triggers",
        "is_emergency": False
    },
    {
        "symptoms": "Increased thirst, frequent urination, fatigue",
        "diagnosis": "Diabetes mellitus - newly diagnosed",
        "prescriptions": "Metformin 500mg twice daily, diabetic diet",
        "notes": "Diabetic education provided, regular blood sugar monitoring",
        "is_emergency": False
    },
    {
        "symptoms": "Severe headache, nausea, sensitivity to light",
        "diagnosis": "Migraine",
        "prescriptions": "Sumatriptan 50mg as needed, rest in dark room",
        "notes": "Trigger identification advised, maintain headache diary",
        "is_emergency": False
    },
    {
        "symptoms": "Annual health checkup - no complaints",
        "diagnosis": "General health assessment - normal",
        "prescriptions": "Multivitamin supplements, continue healthy lifestyle",
        "notes": "All vital signs normal, next checkup in 6 months",
        "is_emergency": False
    }
]

def add_records_to_patient(patient_email, patient_password, doctor_email, doctor_password, num_records=5):
    """Add sample records to a specific patient"""
    
    print(f"Adding {num_records} sample records for patient: {patient_email}")
    
    # Login patient to get patient ID
    patient_login = {
        "username": patient_email,
        "password": patient_password
    }
    
    try:
        patient_response = requests.post(f"{BASE_URL}/auth/login", data=patient_login)
        if patient_response.status_code != 200:
            print(f"❌ Failed to login patient: {patient_response.status_code}")
            return False
        
        patient_token = patient_response.json()["access_token"]
        
        # Get patient ID
        headers = {"Authorization": f"Bearer {patient_token}"}
        patients_response = requests.get(f"{BASE_URL}/patients/", headers=headers)
        
        if patients_response.status_code != 200:
            print(f"❌ Failed to get patient info: {patients_response.status_code}")
            return False
        
        patients = patients_response.json()
        patient_id = None
        for patient in patients:
            if patient.get("user", {}).get("email") == patient_email:
                patient_id = patient["id"]
                break
        
        if not patient_id:
            print("❌ Patient ID not found")
            return False
        
        print(f"✅ Found patient ID: {patient_id}")
        
    except Exception as e:
        print(f"❌ Error getting patient info: {str(e)}")
        return False
    
    # Login doctor
    doctor_login = {
        "username": doctor_email,
        "password": doctor_password
    }
    
    try:
        doctor_response = requests.post(f"{BASE_URL}/auth/login", data=doctor_login)
        if doctor_response.status_code != 200:
            print(f"❌ Failed to login doctor: {doctor_response.status_code}")
            return False
        
        doctor_token = doctor_response.json()["access_token"]
        
        # Get doctor ID
        headers = {"Authorization": f"Bearer {doctor_token}"}
        doctors_response = requests.get(f"{BASE_URL}/doctors/", headers=headers)
        
        if doctors_response.status_code != 200:
            print(f"❌ Failed to get doctor info: {doctors_response.status_code}")
            return False
        
        doctors = doctors_response.json()
        doctor_id = None
        for doctor in doctors:
            if doctor.get("user", {}).get("email") == doctor_email:
                doctor_id = doctor["id"]
                break
        
        if not doctor_id:
            print("❌ Doctor ID not found")
            return False
        
        print(f"✅ Found doctor ID: {doctor_id}")
        
    except Exception as e:
        print(f"❌ Error getting doctor info: {str(e)}")
        return False
    
    # Create records
    created_count = 0
    selected_records = random.sample(SAMPLE_RECORDS, min(num_records, len(SAMPLE_RECORDS)))
    
    for record_template in selected_records:
        record_data = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            **record_template
        }
        
        try:
            headers = {"Authorization": f"Bearer {doctor_token}"}
            response = requests.post(f"{BASE_URL}/records/", json=record_data, headers=headers)
            
            if response.status_code == 200:
                created_count += 1
                print(f"✅ Created record: {record_template['diagnosis']}")
            else:
                print(f"❌ Failed to create record: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Error creating record: {str(e)}")
    
    print(f"✅ Successfully created {created_count} records for {patient_email}")
    return created_count > 0

def quick_add_records():
    """Quick function to add records to common test accounts"""
    
    print("🚀 Quick Add Sample Records")
    print("=" * 40)
    
    # Common test account combinations
    test_combinations = [
        {
            "patient_email": "test_patient@example.com",
            "patient_password": "testpassword123",
            "doctor_email": "test_doctor@example.com", 
            "doctor_password": "testpassword123"
        },
        {
            "patient_email": "debug_patient@example.com",
            "patient_password": "debugpassword123",
            "doctor_email": "debug_doctor@example.com",
            "doctor_password": "debugpassword123"
        }
    ]
    
    success_count = 0
    
    for combo in test_combinations:
        print(f"\nTrying combination: {combo['patient_email']} + {combo['doctor_email']}")
        
        if add_records_to_patient(
            combo["patient_email"], 
            combo["patient_password"],
            combo["doctor_email"], 
            combo["doctor_password"],
            num_records=7
        ):
            success_count += 1
    
    if success_count > 0:
        print(f"\n✅ Successfully added records to {success_count} patient(s)")
        print("You can now login and view the health records!")
    else:
        print("\n❌ No records were added. Make sure you have created test accounts first.")
        print("Run create_mock_health_records.py to create complete test data.")

if __name__ == "__main__":
    print("Sample Health Records Adder")
    print("=" * 40)
    print("This script adds sample health records to existing patients.")
    print()
    
    # Check if user wants to use quick mode or custom mode
    mode = input("Choose mode:\n1. Quick mode (use common test accounts)\n2. Custom mode (specify accounts)\nEnter choice (1 or 2): ").strip()
    
    if mode == "1":
        quick_add_records()
    elif mode == "2":
        print("\nCustom mode:")
        patient_email = input("Patient email: ").strip()
        patient_password = input("Patient password: ").strip()
        doctor_email = input("Doctor email: ").strip()
        doctor_password = input("Doctor password: ").strip()
        num_records = int(input("Number of records to create (1-10): ").strip() or "5")
        
        if add_records_to_patient(patient_email, patient_password, doctor_email, doctor_password, num_records):
            print("\n✅ Records added successfully!")
        else:
            print("\n❌ Failed to add records.")
    else:
        print("Invalid choice. Exiting.")
