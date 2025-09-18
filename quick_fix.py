#!/usr/bin/env python3
"""
Quick Fix - Create working test data
"""

import requests

BASE_URL = "http://127.0.0.1:8000"

def quick_fix():
    print("🚀 Quick Fix - Creating Working Test Data")
    print("=" * 50)
    
    # Create a simple test patient
    patient_data = {
        "user": {
            "name": "Quick Test Patient",
            "email": "quick@test.com",
            "password": "quick123",
            "role": "patient",
            "phone": "1111111111"
        },
        "age": 25,
        "gender": "female",
        "village": "Quick Village",
        "medical_history": "None",
        "emergency_contact": "1111111112",
        "blood_group": "A+",
        "allergies": "None"
    }
    
    # Create a simple test doctor
    doctor_data = {
        "user": {
            "name": "Dr. Quick",
            "email": "quick@doctor.com",
            "password": "quick123",
            "role": "doctor",
            "phone": "1111111113"
        },
        "specialization": "General Medicine",
        "license_number": "QUICK123",
        "location": "Quick Hospital",
        "experience_years": 3
    }
    
    try:
        # Register patient
        print("Creating patient...")
        patient_resp = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_data)
        print(f"Patient: {patient_resp.status_code}")
        
        # Register doctor
        print("Creating doctor...")
        doctor_resp = requests.post(f"{BASE_URL}/auth/register/doctor", json=doctor_data)
        print(f"Doctor: {doctor_resp.status_code}")
        
        if patient_resp.status_code == 200 and doctor_resp.status_code == 200:
            print("✅ Both accounts created!")
            
            # Login as doctor
            doc_login = requests.post(f"{BASE_URL}/auth/login", data={
                "username": "quick@doctor.com",
                "password": "quick123"
            })
            
            if doc_login.status_code == 200:
                doc_token = doc_login.json()["access_token"]
                print("✅ Doctor logged in")
                
                # Get IDs
                headers = {"Authorization": f"Bearer {doc_token}"}
                patients = requests.get(f"{BASE_URL}/patients/", headers=headers).json()
                doctors = requests.get(f"{BASE_URL}/doctors/", headers=headers).json()
                
                patient_id = None
                doctor_id = None
                
                for p in patients:
                    if p.get("user", {}).get("email") == "quick@test.com":
                        patient_id = p["id"]
                        break
                
                for d in doctors:
                    if d.get("user", {}).get("email") == "quick@doctor.com":
                        doctor_id = d["id"]
                        break
                
                if patient_id and doctor_id:
                    print(f"✅ Patient ID: {patient_id}, Doctor ID: {doctor_id}")
                    
                    # Create health records
                    records = [
                        {
                            "patient_id": patient_id,
                            "doctor_id": doctor_id,
                            "symptoms": "High fever, headache, body aches",
                            "diagnosis": "Viral fever",
                            "prescriptions": "Paracetamol 500mg twice daily",
                            "notes": "Rest and plenty of fluids",
                            "is_emergency": False
                        },
                        {
                            "patient_id": patient_id,
                            "doctor_id": doctor_id,
                            "symptoms": "Cough, sore throat",
                            "diagnosis": "Upper respiratory infection",
                            "prescriptions": "Cough syrup, throat lozenges",
                            "notes": "Avoid cold foods",
                            "is_emergency": False
                        }
                    ]
                    
                    for i, record in enumerate(records):
                        resp = requests.post(f"{BASE_URL}/records/", json=record, headers=headers)
                        print(f"Record {i+1}: {resp.status_code}")
                    
                    # Test patient login and records
                    patient_login = requests.post(f"{BASE_URL}/auth/login", data={
                        "username": "quick@test.com",
                        "password": "quick123"
                    })
                    
                    if patient_login.status_code == 200:
                        patient_token = patient_login.json()["access_token"]
                        print("✅ Patient logged in")
                        
                        # Get records
                        patient_headers = {"Authorization": f"Bearer {patient_token}"}
                        records_resp = requests.get(f"{BASE_URL}/records/my-records", headers=patient_headers)
                        
                        if records_resp.status_code == 200:
                            data = records_resp.json()
                            print(f"🎉 SUCCESS! Found {len(data.get('records', []))} records!")
                            
                            print("\n✅ WORKING CREDENTIALS:")
                            print("Email: quick@test.com")
                            print("Password: quick123")
                            print("\nYou can now login to the frontend with these credentials!")
                            
                            # Show sample data
                            if data.get('records'):
                                record = data['records'][0]
                                print(f"\nSample record:")
                                print(f"  Doctor: {record.get('doctor_name')}")
                                print(f"  Diagnosis: {record.get('diagnosis')}")
                                print(f"  Symptoms: {record.get('symptoms')}")
                        else:
                            print(f"❌ Records failed: {records_resp.status_code}")
                    else:
                        print(f"❌ Patient login failed: {patient_login.status_code}")
                else:
                    print("❌ Could not find patient/doctor IDs")
            else:
                print(f"❌ Doctor login failed: {doc_login.status_code}")
        else:
            print("❌ Account creation failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    quick_fix()
