#!/usr/bin/env python3
"""
Final Fix - Create working health records with correct login format
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def final_fix():
    print("🎯 FINAL FIX - Creating Working Health Records")
    print("=" * 60)
    
    # Create test accounts
    patient_data = {
        "user": {
            "name": "Working Test Patient",
            "email": "working@patient.com",
            "password": "working123",
            "role": "patient",
            "phone": "2222222222"
        },
        "age": 28,
        "gender": "female",
        "village": "Working Village",
        "medical_history": "No significant history",
        "emergency_contact": "2222222223",
        "blood_group": "B+",
        "allergies": "None"
    }
    
    doctor_data = {
        "user": {
            "name": "Dr. Working",
            "email": "working@doctor.com",
            "password": "working123",
            "role": "doctor",
            "phone": "2222222224"
        },
        "specialization": "General Medicine",
        "license_number": "WORK123",
        "location": "Working Hospital",
        "experience_years": 5
    }
    
    try:
        # Step 1: Create accounts
        print("1️⃣ Creating accounts...")
        patient_resp = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_data)
        doctor_resp = requests.post(f"{BASE_URL}/auth/register/doctor", json=doctor_data)
        
        print(f"   Patient: {patient_resp.status_code}")
        print(f"   Doctor: {doctor_resp.status_code}")
        
        if patient_resp.status_code == 200 and doctor_resp.status_code == 200:
            print("   ✅ Accounts created successfully!")
            
            # Step 2: Login with correct JSON format
            print("\n2️⃣ Testing login with correct format...")
            
            # Login as doctor (JSON format, not form data)
            doctor_login_data = {
                "email": "working@doctor.com",
                "password": "working123"
            }
            
            doc_login = requests.post(
                f"{BASE_URL}/auth/login", 
                json=doctor_login_data,  # Use json= instead of data=
                headers={"Content-Type": "application/json"}
            )
            
            print(f"   Doctor login: {doc_login.status_code}")
            
            if doc_login.status_code == 200:
                doc_token = doc_login.json()["access_token"]
                print("   ✅ Doctor logged in successfully!")
                
                # Step 3: Get patient and doctor IDs
                print("\n3️⃣ Getting user IDs...")
                headers = {"Authorization": f"Bearer {doc_token}"}
                
                patients_resp = requests.get(f"{BASE_URL}/patients/", headers=headers)
                doctors_resp = requests.get(f"{BASE_URL}/doctors/", headers=headers)
                
                if patients_resp.status_code == 200 and doctors_resp.status_code == 200:
                    patients = patients_resp.json()
                    doctors = doctors_resp.json()
                    
                    # Find our test users
                    patient_id = None
                    doctor_id = None
                    
                    for p in patients:
                        if p.get("user", {}).get("email") == "working@patient.com":
                            patient_id = p["id"]
                            break
                    
                    for d in doctors:
                        if d.get("user", {}).get("email") == "working@doctor.com":
                            doctor_id = d["id"]
                            break
                    
                    if patient_id and doctor_id:
                        print(f"   ✅ Patient ID: {patient_id}")
                        print(f"   ✅ Doctor ID: {doctor_id}")
                        
                        # Step 4: Create realistic health records
                        print("\n4️⃣ Creating health records...")
                        
                        health_records = [
                            {
                                "patient_id": patient_id,
                                "doctor_id": doctor_id,
                                "symptoms": "High fever (102°F), severe headache, body aches, and fatigue for 3 days",
                                "diagnosis": "Viral fever with dehydration",
                                "prescriptions": "Paracetamol 500mg TID, ORS solution, complete bed rest for 5 days",
                                "notes": "Patient advised to increase fluid intake. Follow-up if fever persists beyond 5 days.",
                                "is_emergency": False
                            },
                            {
                                "patient_id": patient_id,
                                "doctor_id": doctor_id,
                                "symptoms": "Persistent dry cough for 2 weeks, mild fever, throat irritation",
                                "diagnosis": "Upper respiratory tract infection",
                                "prescriptions": "Azithromycin 500mg OD x 3 days, Dextromethorphan cough syrup",
                                "notes": "Chest X-ray normal. Advised to avoid cold foods and drinks.",
                                "is_emergency": False
                            },
                            {
                                "patient_id": patient_id,
                                "doctor_id": doctor_id,
                                "symptoms": "Sudden onset severe chest pain, shortness of breath, sweating",
                                "diagnosis": "Acute chest pain - cardiac evaluation required",
                                "prescriptions": "Aspirin 75mg, Atorvastatin 20mg, referred to cardiology",
                                "notes": "ECG shows minor abnormalities. Patient stable now. Urgent cardiology consultation arranged.",
                                "is_emergency": True
                            },
                            {
                                "patient_id": patient_id,
                                "doctor_id": doctor_id,
                                "symptoms": "Annual health checkup - no specific complaints",
                                "diagnosis": "General health assessment - all parameters normal",
                                "prescriptions": "Multivitamin tablets, Calcium + Vitamin D3",
                                "notes": "BP: 120/80, Weight: 65kg, Height: 165cm. All lab reports normal. Continue healthy lifestyle.",
                                "is_emergency": False
                            }
                        ]
                        
                        created_count = 0
                        for i, record in enumerate(health_records):
                            record_resp = requests.post(f"{BASE_URL}/records/", json=record, headers=headers)
                            if record_resp.status_code == 200:
                                created_count += 1
                                print(f"   ✅ Record {i+1}: {record['diagnosis']}")
                            else:
                                print(f"   ❌ Record {i+1} failed: {record_resp.status_code}")
                        
                        print(f"   📋 Created {created_count} health records")
                        
                        # Step 5: Test patient login and data retrieval
                        print("\n5️⃣ Testing patient login and data retrieval...")
                        
                        patient_login_data = {
                            "email": "working@patient.com",
                            "password": "working123"
                        }
                        
                        patient_login = requests.post(
                            f"{BASE_URL}/auth/login",
                            json=patient_login_data,
                            headers={"Content-Type": "application/json"}
                        )
                        
                        print(f"   Patient login: {patient_login.status_code}")
                        
                        if patient_login.status_code == 200:
                            patient_token = patient_login.json()["access_token"]
                            print("   ✅ Patient logged in successfully!")
                            
                            # Get health records
                            patient_headers = {"Authorization": f"Bearer {patient_token}"}
                            records_resp = requests.get(f"{BASE_URL}/records/my-records", headers=patient_headers)
                            
                            print(f"   Health records API: {records_resp.status_code}")
                            
                            if records_resp.status_code == 200:
                                data = records_resp.json()
                                records_found = len(data.get('records', []))
                                total_records = data.get('total', 0)
                                
                                print(f"   📊 Records found: {records_found}")
                                print(f"   📈 Total records: {total_records}")
                                
                                if records_found > 0:
                                    print("\n🎉 SUCCESS! Health records are working!")
                                    print("=" * 60)
                                    print("✅ WORKING CREDENTIALS FOR FRONTEND:")
                                    print("   Email: working@patient.com")
                                    print("   Password: working123")
                                    print("=" * 60)
                                    
                                    # Show sample records
                                    print("\n📋 Sample Health Records:")
                                    for i, record in enumerate(data['records'][:2]):
                                        print(f"\n   Record {i+1}:")
                                        print(f"     Type: {record.get('type')}")
                                        print(f"     Date: {record.get('date')}")
                                        print(f"     Doctor: Dr. {record.get('doctor_name')}")
                                        print(f"     Diagnosis: {record.get('diagnosis')}")
                                        print(f"     Symptoms: {record.get('symptoms')[:80]}...")
                                    
                                    print("\n🚀 NEXT STEPS:")
                                    print("1. Open your frontend application")
                                    print("2. Login with: working@patient.com / working123")
                                    print("3. Go to Health Records tab")
                                    print("4. You should see real medical data!")
                                    
                                    return True
                                else:
                                    print("   ❌ No records found in response")
                            else:
                                print(f"   ❌ Health records API failed: {records_resp.text[:200]}")
                        else:
                            print(f"   ❌ Patient login failed: {patient_login.text[:200]}")
                    else:
                        print("   ❌ Could not find patient or doctor IDs")
                else:
                    print(f"   ❌ Failed to get user lists: {patients_resp.status_code}, {doctors_resp.status_code}")
            else:
                print(f"   ❌ Doctor login failed: {doc_login.status_code}")
                print(f"   Error: {doc_login.text[:200]}")
        else:
            print("   ❌ Account creation failed")
            if patient_resp.status_code != 200:
                print(f"   Patient error: {patient_resp.text[:200]}")
            if doctor_resp.status_code != 200:
                print(f"   Doctor error: {doctor_resp.text[:200]}")
                
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    return False

if __name__ == "__main__":
    success = final_fix()
    if not success:
        print("\n❌ Fix failed. Check the error messages above.")
    else:
        print("\n✅ All systems working! You can now use the health records feature.")
